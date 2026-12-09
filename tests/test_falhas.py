"""Falhas SIMULADAS: um servidor falso local faz o papel do Ollama.

Nenhum teste deste arquivo chama um LLM real.
"""

import json
import os
import socket
import ssl
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import URLError

from analise import analisar_enunciado

ENUNCIADO = "Entregue o código-fonte."
TOKEN = "token-ficticio-de-teste"
RESPOSTA_OK = json.dumps(
    {"message": {"content": 'Código. Trecho de apoio: "Entregue o código-fonte."'}}
).encode("utf-8")


class OllamaFalso(BaseHTTPRequestHandler):
    status = 200
    corpo = RESPOSTA_OK
    derrubar = False
    pedidos: list = []

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        type(self).pedidos.append(dict(self.headers))
        if self.derrubar:
            return  # fecha a conexão sem enviar resposta
        self.send_response(self.status)
        self.end_headers()
        self.wfile.write(self.corpo)

    def log_message(self, formato, *argumentos):
        pass


class ComServidorFalso(unittest.TestCase):
    def setUp(self):
        OllamaFalso.status, OllamaFalso.corpo = 200, RESPOSTA_OK
        OllamaFalso.derrubar, OllamaFalso.pedidos = False, []
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), OllamaFalso)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        self.endereco = f"http://127.0.0.1:{servidor.server_port}"

    def analisar(self, **variaveis):
        ambiente = {"OLLAMA_URL": self.endereco, "OLLAMA_MODELO": "falso", **variaveis}
        with patch.dict(os.environ, ambiente, clear=True):
            return analisar_enunciado(ENUNCIADO)

    def erro_de(self, **variaveis):
        checklist, erro = self.analisar(**variaveis)
        self.assertIsNone(checklist)
        return erro


class Sucesso(ComServidorFalso):
    def test_devolve_checklist_sem_enviar_credencial(self):
        checklist, erro = self.analisar()
        self.assertIsNone(erro)
        self.assertIn("Entregue o código-fonte.", checklist)
        self.assertNotIn("Authorization", OllamaFalso.pedidos[0])

    def test_envia_a_credencial_configurada(self):
        self.analisar(OLLAMA_TOKEN=TOKEN)
        self.assertEqual(OllamaFalso.pedidos[0]["Authorization"], f"Bearer {TOKEN}")

    def test_sem_nome_do_servidor_usa_o_host_do_endereco(self):
        self.analisar()
        self.assertEqual(OllamaFalso.pedidos[0]["Host"], self.endereco.removeprefix("http://"))

    def test_envia_o_nome_do_servidor_configurado_no_host(self):
        # Pelo túnel, o endereço é 127.0.0.1, mas o nginx da Devel escolhe o serviço pelo Host.
        self.analisar(OLLAMA_NOME_SERVIDOR="llm-internal.softex")
        self.assertEqual(OllamaFalso.pedidos[0]["Host"], "llm-internal.softex")


class Configuracao(ComServidorFalso):
    def test_ausente(self):
        erro = self.erro_de(OLLAMA_URL="", OLLAMA_MODELO="")
        self.assertIn("OLLAMA_URL", erro)

    def test_modelo_so_com_espacos(self):
        erro = self.erro_de(OLLAMA_MODELO="   ")
        self.assertIn("OLLAMA_MODELO", erro)
        self.assertEqual(OllamaFalso.pedidos, [])

    def test_endereco_invalido(self):
        for endereco in ("localhost:11434", "ftp://servidor", "http://", "http://host:porta"):
            with self.subTest(endereco=endereco):
                self.assertIn("OLLAMA_URL inválida", self.erro_de(OLLAMA_URL=endereco))


class Credencial(ComServidorFalso):
    def test_ausente(self):
        OllamaFalso.status = 401
        erro = self.erro_de()
        self.assertIn("exige uma credencial", erro)
        self.assertIn("OLLAMA_TOKEN", erro)

    def test_invalida_sem_expor_o_valor(self):
        for status in (401, 403):
            with self.subTest(status=status):
                OllamaFalso.status = status
                erro = self.erro_de(OLLAMA_TOKEN=TOKEN)
                self.assertIn("recusou a credencial", erro)
                self.assertNotIn(TOKEN, erro)

    def test_com_quebra_de_linha_e_recusada_sem_expor_o_valor(self):
        erro = self.erro_de(OLLAMA_TOKEN=f"{TOKEN}\noutra-linha")
        self.assertIn("OLLAMA_TOKEN inválida", erro)
        self.assertNotIn(TOKEN, erro)


class Servico(ComServidorFalso):
    def test_endereco_ou_modelo_nao_encontrado(self):
        OllamaFalso.status = 404
        self.assertIn("não foi encontrado", self.erro_de())

    def test_indisponivel(self):
        for status in (502, 503, 504):
            with self.subTest(status=status):
                OllamaFalso.status = status
                erro = self.erro_de()
                self.assertIn("indisponível", erro)
                self.assertIn(str(status), erro)

    def test_outro_erro_http(self):
        OllamaFalso.status = 500
        self.assertIn("HTTP 500", self.erro_de())


class Comunicacao(ComServidorFalso):
    def test_conexao_recusada(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            porta = s.getsockname()[1]
        erro = self.erro_de(OLLAMA_URL=f"http://127.0.0.1:{porta}")
        self.assertIn("Falha na conexão", erro)

    def test_conexao_interrompida(self):
        OllamaFalso.derrubar = True
        self.assertIn("interrompida", self.erro_de())

    def test_tempo_esgotado(self):
        with patch("analise.consultar_ollama", side_effect=TimeoutError):
            self.assertIn("tempo de espera", self.erro_de())

    def test_tempo_esgotado_ao_conectar(self):
        with patch("analise.consultar_ollama", side_effect=URLError(TimeoutError())):
            self.assertIn("tempo de espera", self.erro_de())

    def test_certificado_nao_aceito(self):
        falha = URLError(ssl.SSLCertVerificationError("self-signed certificate"))
        with patch("analise.consultar_ollama", side_effect=falha):
            self.assertIn("certificado do servidor não foi aceito", self.erro_de())


class Resposta(ComServidorFalso):
    def test_pagina_html_no_lugar_do_json(self):
        OllamaFalso.corpo = b"<html>Servico indisponivel</html>"
        erro = self.erro_de()
        self.assertIn("não é o JSON esperado", erro)
        self.assertNotIn("<html>", erro)

    def test_formato_inesperado(self):
        for corpo in (b"[]", b"{}", b'{"message": "texto"}'):
            with self.subTest(corpo=corpo):
                OllamaFalso.corpo = corpo
                self.assertIn("formato inesperado", self.erro_de())

    def test_resposta_sem_texto(self):
        OllamaFalso.corpo = b'{"message": {"content": "  "}, "done_reason": "length"}'
        self.assertIn("sem texto", self.erro_de())


if __name__ == "__main__":
    unittest.main()
