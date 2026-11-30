import unittest
from unittest.mock import patch

from entrada import LIMITE_ENUNCIADO, ler_enunciado, validar_enunciado


class ValidarEnunciado(unittest.TestCase):
    def test_vazio_ou_so_espacos_e_recusado(self):
        for texto in ("", "   ", "\n\n"):
            with self.subTest(texto=texto):
                self.assertEqual(validar_enunciado(texto), "O enunciado está vazio.")

    def test_limite_e_aceito(self):
        self.assertIsNone(validar_enunciado("a" * LIMITE_ENUNCIADO))

    def test_acima_do_limite_informa_o_tamanho(self):
        erro = validar_enunciado("a" * (LIMITE_ENUNCIADO + 1))
        self.assertIn("10.001", erro)


class LerEnunciado(unittest.TestCase):
    def test_le_ate_o_marcador_preservando_linhas(self):
        with patch("builtins.input", side_effect=["Linha 1", "", "Ação", " FIM "]):
            self.assertEqual(ler_enunciado(), "Linha 1\n\nAção")

    def test_fim_da_entrada_sem_marcador_devolve_o_recebido(self):
        with patch("builtins.input", side_effect=["Só isto", EOFError]):
            self.assertEqual(ler_enunciado(), "Só isto")


if __name__ == "__main__":
    unittest.main()
