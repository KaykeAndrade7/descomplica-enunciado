"""Organiza o texto do checklist em seções, itens e trechos para a página.

O modelo não segue sempre o mesmo formato. Por isso nada é descartado: o que não
for reconhecido como título ou trecho aparece como item.
"""

import re
from html import escape

from analise import AVISO_SEM_TRECHOS, AVISO_TRECHO, ROTULO

# Título sozinho na linha ou seguido de dois-pontos, com ou sem marcas de Markdown.
TITULO = re.compile(
    r"^[ \t]*(?:#{1,6}[ \t]*)?(?:\*\*)?"
    r"(Objetivo|Entregáveis e requisitos|Prazo|Pontos a esclarecer)"
    r"(?:\*\*)?[ \t]*(?::(?:\*\*)?[ \t]*(.*)|[ \t]*$)",
    re.IGNORECASE,
)
SEPARA_ROTULO = re.compile(ROTULO, re.IGNORECASE)
MARCADOR = re.compile(r"^[-*•]\s+")

Bloco = tuple[str, str]  # ("item" ou "trecho", texto)


def organizar(checklist: str) -> list[tuple[str, list[Bloco]]]:
    """Devolve [(título, blocos)]. O texto antes do primeiro título usa título vazio."""
    secoes: list[tuple[str, list[Bloco]]] = [("", [])]
    espera_trecho = False  # um rótulo veio sem a citação na mesma linha
    aberta = False  # a última citação ainda não fechou as aspas

    for linha in checklist.splitlines():
        titulo = TITULO.match(linha)
        if titulo:
            secoes.append((titulo.group(1), []))
            linha = titulo.group(2) or ""
            espera_trecho = aberta = False

        linha = linha.strip()
        if not linha:
            aberta = False
            continue

        blocos = secoes[-1][1]
        antes, *trechos = SEPARA_ROTULO.split(linha)
        antes = MARCADOR.sub("", antes.strip())

        if antes:
            if aberta and not trechos:
                blocos[-1] = ("trecho", f"{blocos[-1][1]} {antes}")
                aberta = blocos[-1][1].count('"') % 2 == 1
                continue
            e_citacao = antes.startswith(('"', "“", AVISO_TRECHO))
            blocos.append(("trecho" if e_citacao or espera_trecho else "item", antes))
            espera_trecho = False
            aberta = e_citacao and antes.count('"') % 2 == 1

        for trecho in trechos:
            trecho = trecho.strip()
            espera_trecho = not trecho
            if trecho:
                blocos.append(("trecho", trecho))
            aberta = trecho.count('"') % 2 == 1

    return [(titulo, blocos) for titulo, blocos in secoes if titulo or blocos]


def _bloco_em_html(tipo: str, texto: str) -> str:
    if tipo == "item":
        return f'<p class="item">{escape(texto)}</p>'
    classe = "trecho nao-verificado" if AVISO_TRECHO in texto else "trecho"
    return f'<blockquote class="{classe}"><span>Trecho de apoio</span>{escape(texto)}</blockquote>'


def checklist_em_html(checklist: str) -> str:
    """Monta o HTML do checklist. Todo o texto vindo do modelo é escapado."""
    partes = []
    aviso = AVISO_SEM_TRECHOS.strip()
    if checklist.startswith(aviso):
        partes.append(f'<p class="alerta">{escape(aviso)}</p>')
        checklist = checklist[len(aviso):]

    for titulo, blocos in organizar(checklist):
        conteudo = "".join(_bloco_em_html(*bloco) for bloco in blocos)
        if titulo:
            partes.append(f"<section><h3>{escape(titulo)}</h3>{conteudo}</section>")
        else:
            partes.append(conteudo)
    return "".join(partes)
