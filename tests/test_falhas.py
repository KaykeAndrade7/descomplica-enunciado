"""Falhas SIMULADAS: um servidor falso local faz o papel do Ollama.

Nenhum teste deste arquivo chama um LLM real.
"""

import io
import json
import logging
import os
import socket
import ssl
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import URLError

from analise import analisar_enunciado
from configuracao import configurar_logs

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
    corpos: list = []

    def do_POST(self):
        corpo = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        type(self).corpos.append(json.loads(corpo))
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
        OllamaFalso.derrubar, OllamaFalso.pedidos, OllamaFalso.corpos = False, [], []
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


class Parametros(ComServidorFalso):
    """Parâmetros opcionais: valem sem mexer no código e sem expor o que foi digitado."""

    def test_sem_parametros_nao_envia_options(self):
        self.analisar()
        self.assertNotIn("options", OllamaFalso.corpos[0])

    def test_envia_temperatura_e_limite_de_tokens(self):
        self.analisar(OLLAMA_TEMPERATURA="0.2", OLLAMA_MAX_TOKENS="300")
        self.assertEqual(OllamaFalso.corpos[0]["options"], {"temperature": 0.2, "num_predict": 300})

    def test_envia_so_o_parametro_definido(self):
        self.analisar(OLLAMA_TEMPERATURA="0")
        self.assertEqual(OllamaFalso.corpos[0]["options"], {"temperature": 0.0})

    def test_valores_invalidos_sao_recusados_antes_de_enviar(self):
        invalidos = [
            ("OLLAMA_TEMPERATURA", "abc"),
            ("OLLAMA_TEMPERATURA", "-0.1"),
            ("OLLAMA_TEMPERATURA", "2.5"),
            ("OLLAMA_MAX_TOKENS", "0"),
            ("OLLAMA_MAX_TOKENS", "1.5"),
            ("OLLAMA_MAX_TOKENS", "dez"),
            ("OLLAMA_TIMEOUT", "0"),
            ("OLLAMA_TIMEOUT", "abc"),
            ("OLLAMA_TIMEOUT", "601"),
        ]
        for variavel, valor in invalidos:
            with self.subTest(variavel=variavel, valor=valor):
                erro = self.erro_de(**{variavel: valor})
                self.assertIn(variavel, erro)
                self.assertNotIn(f"'{valor}'", erro)
                self.assertEqual(OllamaFalso.pedidos, [])

    def test_tempo_limite_padrao_e_120_segundos(self):
        with patch("ollama_cliente.urlopen", side_effect=TimeoutError) as urlopen:
            self.analisar()
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 120)

    def test_tempo_limite_configurado(self):
        with patch("ollama_cliente.urlopen", side_effect=TimeoutError) as urlopen:
            self.analisar(OLLAMA_TIMEOUT="45")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 45)


class Registros(ComServidorFalso):
    """Logs só com metadados: nunca o enunciado, a resposta, a credencial nem o endereço."""

    def registros(self, **variaveis):
        with self.assertLogs("descomplica", level="INFO") as capturado:
            self.analisar(**variaveis)
        return "\n".join(capturado.output)

    def test_registra_metadados_do_sucesso(self):
        texto = self.registros(OLLAMA_TEMPERATURA="0.5")
        self.assertIn(f"{len(ENUNCIADO)} caracteres", texto)
        self.assertIn("modelo falso", texto)
        self.assertIn("temperatura 0.5", texto)
        self.assertIn("Consulta concluída", texto)

    def test_nao_registra_conteudo_nem_segredos(self):
        texto = self.registros(OLLAMA_TOKEN=TOKEN)
        self.assertNotIn("Entregue o código-fonte", texto)
        self.assertNotIn(TOKEN, texto)
        self.assertNotIn(self.endereco, texto)

    def test_registra_a_falha_sem_expor_a_credencial(self):
        OllamaFalso.status = 401
        texto = self.registros(OLLAMA_TOKEN=TOKEN)
        self.assertIn("Consulta falhou", texto)
        self.assertIn("HTTP 401", texto)
        self.assertNotIn(TOKEN, texto)


class NivelDoRegistro(unittest.TestCase):
    def setUp(self):
        registro = logging.getLogger("descomplica")
        manipuladores, nivel = list(registro.handlers), registro.level

        def restaurar():
            registro.handlers[:] = manipuladores
            registro.setLevel(nivel)

        self.addCleanup(restaurar)

    def nivel(self, valor):
        ambiente = {} if valor is None else {"LOG_NIVEL": valor}
        with patch.dict(os.environ, ambiente, clear=True):
            configurar_logs()
        return logging.getLogger("descomplica").level

    def test_padrao_e_so_avisos(self):
        self.assertEqual(self.nivel(None), logging.WARNING)

    def test_aceita_info_em_qualquer_caixa(self):
        self.assertEqual(self.nivel("info"), logging.INFO)

    def test_valor_desconhecido_volta_ao_padrao(self):
        self.assertEqual(self.nivel("barulhento"), logging.WARNING)

    def test_aceita_critical(self):
        self.assertEqual(self.nivel("critical"), logging.CRITICAL)

    def saidas_de_erro(self):
        registro = logging.getLogger("descomplica")
        return [m for m in registro.handlers if getattr(m, "stream", None) is sys.stderr]

    def test_liga_a_saida_de_erro_mesmo_com_outro_manipulador_no_logger(self):
        registro = logging.getLogger("descomplica")
        arquivo = logging.FileHandler(os.devnull)
        self.addCleanup(arquivo.close)
        registro.addHandler(logging.StreamHandler(io.StringIO()))
        registro.addHandler(arquivo)
        self.nivel("info")
        self.assertEqual(len(self.saidas_de_erro()), 1)

    def test_chamar_duas_vezes_nao_duplica_a_saida_de_erro(self):
        self.nivel("info")
        self.nivel("info")
        self.assertEqual(len(self.saidas_de_erro()), 1)

    def test_nao_duplica_se_ja_ha_um_manipulador_na_saida_de_erro(self):
        logging.getLogger("descomplica").addHandler(logging.StreamHandler(sys.stderr))
        self.nivel("info")
        self.assertEqual(len(self.saidas_de_erro()), 1)

    def test_acompanha_a_troca_da_saida_de_erro_entre_chamadas(self):
        primeira, segunda = io.StringIO(), io.StringIO()
        with patch("sys.stderr", primeira):
            self.nivel("info")
        with patch("sys.stderr", segunda):
            self.nivel("info")
            logging.getLogger("descomplica").info("mensagem de teste")
            self.assertEqual(len(self.saidas_de_erro()), 1)
        self.assertIn("mensagem de teste", segunda.getvalue())
        self.assertEqual(primeira.getvalue(), "")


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
