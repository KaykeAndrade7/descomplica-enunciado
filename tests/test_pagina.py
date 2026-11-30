import io
import unittest

from teste_devel import Pagina


class PaginaSemServidor(Pagina):
    """Monta a página em memória, sem abrir conexão de rede."""

    def __init__(self):
        self.wfile = io.BytesIO()
        self.path = "/"

    def send_response(self, *argumentos):
        pass

    def send_header(self, *argumentos):
        pass

    def end_headers(self):
        pass

    def html(self):
        return self.wfile.getvalue().decode("utf-8")


class MensagensDaPagina(unittest.TestCase):
    def test_instrucao_inicial_nao_aparece_como_alerta(self):
        pagina = PaginaSemServidor()
        pagina.do_GET()
        self.assertIn('<p class="lembrete">Cole um enunciado', pagina.html())
        self.assertNotIn('class="alerta"', pagina.html())

    def test_erro_aparece_como_alerta(self):
        pagina = PaginaSemServidor()
        pagina.mostrar_pagina("", "O enunciado está vazio.")
        self.assertIn('<p class="alerta">O enunciado está vazio.</p>', pagina.html())


if __name__ == "__main__":
    unittest.main()
