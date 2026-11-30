import unittest

from analise import AVISO_TRECHO, contar_trechos_de_apoio, verificar_trechos_de_apoio

ENUNCIADO = (
    "Crie um programa Python que leia uma lista de números e mostre a média.\n"
    "Entregue o código-fonte e um README com instruções de execução."
)


class VerificarTrechos(unittest.TestCase):
    def verificar(self, resposta):
        return verificar_trechos_de_apoio(ENUNCIADO, resposta)

    def test_citacao_presente_e_mantida_em_qualquer_formato(self):
        for resposta in (
            'Trecho de apoio: "Entregue o código-fonte"',
            "Trecho de apoio: “Entregue o código-fonte”",
            "Trecho de apoio: Entregue o código-fonte",
            'README. Trecho de apoio: "Entregue o código-fonte"',
        ):
            with self.subTest(resposta=resposta):
                self.assertEqual(self.verificar(resposta), resposta)

    def test_citacao_inventada_recebe_aviso(self):
        for resposta in (
            'Trecho de apoio: "Use a biblioteca numpy."',
            "Trecho de apoio: “Use a biblioteca numpy.”",
            "Trecho de apoio: Use a biblioteca numpy.",
            'README. Trecho de apoio: "Use a biblioteca numpy."',
        ):
            with self.subTest(resposta=resposta):
                saida = self.verificar(resposta)
                self.assertIn(AVISO_TRECHO, saida)
                self.assertNotIn("numpy", saida)

    def test_citacao_que_atravessa_quebra_de_linha_e_aceita(self):
        resposta = 'Trecho de apoio: "mostre a média. Entregue o código-fonte"'
        self.assertEqual(self.verificar(resposta), resposta)

    def test_trecho_existente_nao_garante_interpretacao_correta(self):
        # Limitação conhecida: a frase existe, mas não sustenta a afirmação.
        resposta = 'Entregue um vídeo. Trecho de apoio: "Entregue o código-fonte"'
        self.assertEqual(self.verificar(resposta), resposta)

    def test_conta_os_rotulos(self):
        self.assertEqual(contar_trechos_de_apoio("Objetivo\nSem trechos."), 0)
        self.assertEqual(contar_trechos_de_apoio("Trecho de apoio: a\nTrecho de apoio: b"), 2)


if __name__ == "__main__":
    unittest.main()
