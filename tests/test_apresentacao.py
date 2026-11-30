import unittest

from analise import AVISO_SEM_TRECHOS, AVISO_TRECHO
from apresentacao import checklist_em_html, organizar

CHECKLIST = (
    "Objetivo\n"
    "Calcular a média.\n"
    'Trecho de apoio: "mostre a média."\n\n'
    "Entregáveis e requisitos:\n"
    '- Código-fonte. Trecho de apoio: "Entregue o código-fonte".\n'
    "- README.\n"
    "Trecho de apoio:\n"
    '"um README"\n\n'
    "Prazo: Prazo não identificado no texto.\n"
    f"Trecho de apoio: {AVISO_TRECHO}\n\n"
    "Pontos a esclarecer\n"
    "Qual é o fuso?"
)


class Organizar(unittest.TestCase):
    def test_separa_as_quatro_secoes_com_ou_sem_dois_pontos(self):
        titulos = [titulo for titulo, _ in organizar(CHECKLIST)]
        self.assertEqual(
            titulos, ["Objetivo", "Entregáveis e requisitos", "Prazo", "Pontos a esclarecer"]
        )

    def test_separa_item_e_trecho_na_mesma_linha_e_na_linha_de_baixo(self):
        blocos = dict(organizar(CHECKLIST))["Entregáveis e requisitos"]
        self.assertEqual(
            blocos,
            [
                ("item", "Código-fonte."),
                ("trecho", '"Entregue o código-fonte".'),
                ("item", "README."),
                ("trecho", '"um README"'),
            ],
        )

    def test_frase_que_comeca_com_prazo_nao_vira_titulo(self):
        blocos = dict(organizar("Prazo\nPrazo não identificado no texto."))["Prazo"]
        self.assertEqual(blocos, [("item", "Prazo não identificado no texto.")])

    def test_texto_antes_do_primeiro_titulo_nao_se_perde(self):
        secoes = organizar("Segue a lista.\nObjetivo\nCalcular.")
        self.assertEqual(secoes[0], ("", [("item", "Segue a lista.")]))


class Html(unittest.TestCase):
    def test_gera_secoes_citacoes_e_destaca_o_aviso(self):
        html = checklist_em_html(CHECKLIST)
        self.assertEqual(html.count("<section"), 4)
        self.assertIn("<h3>Prazo</h3>", html)
        self.assertIn("<blockquote", html)
        self.assertIn('class="trecho nao-verificado"', html)

    def test_escapa_html_vindo_do_modelo(self):
        html = checklist_em_html('Objetivo\n<script>alert(1)</script>\nTrecho de apoio: <b>')
        self.assertNotIn("<script>", html)
        self.assertNotIn("<b>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_sem_titulos_mostra_o_texto_inteiro(self):
        html = checklist_em_html("Resposta fora do formato.\nOutra linha.")
        self.assertIn("Resposta fora do formato.", html)
        self.assertIn("Outra linha.", html)

    def test_aviso_de_resposta_sem_trechos_aparece_em_destaque(self):
        html = checklist_em_html(AVISO_SEM_TRECHOS + "Objetivo\nCalcular.")
        self.assertTrue(html.startswith('<p class="alerta">Aviso:'))


if __name__ == "__main__":
    unittest.main()
