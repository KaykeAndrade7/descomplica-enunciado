import json
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from analise import LEMBRETE, analisar_enunciado
from apresentacao import checklist_em_html
from configuracao import configurar_logs
from entrada import validar_enunciado

LIMITE_CORPO = 60_000  # bytes aceitos no envio do formulário
INSTRUCAO_INICIAL = "Cole um enunciado e envie para gerar o checklist."

ESTILO = """
:root { color-scheme: light dark; --fundo: #f6f7f9; --cartao: #fff; --texto: #1d2430;
  --suave: #5b6575; --borda: #d9dee6; --destaque: #1f5fbf; --alerta: #fff4d6; --alerta-borda: #b7791f; }
@media (prefers-color-scheme: dark) {
  :root { --fundo: #14171c; --cartao: #1d2229; --texto: #e6e9ef; --suave: #a3adbd;
    --borda: #333b47; --destaque: #8ab4f8; --alerta: #3a2f10; --alerta-borda: #d69e2e; }
}
body { background: var(--fundo); color: var(--texto); font-family: system-ui, sans-serif;
  line-height: 1.55; max-width: 46rem; margin: 2rem auto; padding: 0 1rem; }
textarea { box-sizing: border-box; width: 100%; padding: .75rem; font: inherit; color: inherit;
  background: var(--cartao); border: 1px solid var(--borda); border-radius: 8px; }
button { font: inherit; padding: .55rem 1.1rem; margin-right: 1rem; border: 0; border-radius: 8px;
  background: var(--destaque); color: var(--cartao); cursor: pointer; }
a { color: var(--destaque); }
section { background: var(--cartao); border: 1px solid var(--borda); border-radius: 10px;
  padding: .25rem 1.25rem 1rem; margin: 1rem 0; }
h3 { color: var(--destaque); font-size: 1.05rem; border-bottom: 1px solid var(--borda); padding-bottom: .4rem; }
.item { margin: 1rem 0 .35rem; overflow-wrap: anywhere; }
.trecho { margin: .25rem 0; padding: .4rem .75rem; border-left: 3px solid var(--borda);
  color: var(--suave); font-size: .92rem; overflow-wrap: anywhere; }
.trecho span { display: block; font-size: .72rem; font-weight: 600; text-transform: uppercase; }
.nao-verificado, .alerta { background: var(--alerta); border-left: 4px solid var(--alerta-borda); color: var(--texto); }
.alerta { padding: .75rem 1rem; }
.lembrete { color: var(--suave); font-size: .9rem; }
"""


def carregar_c01() -> str:
    arquivo = Path(__file__).parent / "examples" / "casos_avaliacao.json"
    casos = json.loads(arquivo.read_text(encoding="utf-8"))["casos"]
    return next(caso["entrada"] for caso in casos if caso["id"] == "C01")


def registrar(mensagem: str) -> None:
    """Escreve no log do container. Nunca inclui o texto do enunciado."""
    print(mensagem, flush=True)


class Pagina(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        consulta = parse_qs(urlparse(self.path).query)
        enunciado = carregar_c01() if consulta.get("exemplo") == ["c01"] else ""
        self.mostrar_pagina(enunciado, INSTRUCAO_INICIAL)

    def do_POST(self) -> None:
        tamanho = int(self.headers.get("Content-Length") or 0)
        if tamanho > LIMITE_CORPO:
            registrar("Envio recusado: corpo acima do limite.")
            self.mostrar_pagina("", "O envio é grande demais. Reduza o enunciado.")
            return

        campos = parse_qs(self.rfile.read(tamanho).decode("utf-8", errors="replace"))
        enunciado = campos.get("enunciado", [""])[0].replace("\r\n", "\n")

        erro = validar_enunciado(enunciado)
        if erro is not None:
            registrar("Envio recusado: enunciado vazio ou acima do limite.")
            self.mostrar_pagina(enunciado, erro)
            return

        registrar(f"Consulta recebida: {len(enunciado)} caracteres.")
        checklist, erro = analisar_enunciado(enunciado)
        if erro is not None:
            registrar("Consulta falhou.")
            self.mostrar_pagina(enunciado, erro)
            return

        registrar("Consulta concluída.")
        self.mostrar_pagina(enunciado, checklist, e_checklist=True)

    def mostrar_pagina(self, enunciado: str, resultado: str, e_checklist: bool = False) -> None:
        if e_checklist:
            corpo = f'<p class="lembrete">{escape(LEMBRETE)}</p>{checklist_em_html(resultado)}'
        else:
            classe = "lembrete" if resultado == INSTRUCAO_INICIAL else "alerta"
            corpo = f'<p class="{classe}">{escape(resultado)}</p>'
        pagina = f"""<!doctype html>
<html lang="pt-BR">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Descomplica Enunciado</title>
<style>{ESTILO}</style>
<body>
<h1>Descomplica Enunciado</h1>
<p>Cole o enunciado e receba uma lista de conferência com trechos de apoio.
Confira cada item no texto original: o modelo pode errar.</p>
<form method="post">
<textarea name="enunciado" rows="12" style="width: 100%" required>{escape(enunciado)}</textarea>
<p><button type="submit">Gerar checklist</button>
<a href="/?exemplo=c01">Usar o exemplo fictício C01</a></p>
</form>
<h2>Resultado</h2>
{corpo}
</body>
</html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(pagina.encode("utf-8"))

    def log_message(self, formato: str, *argumentos) -> None:
        registrar("Requisição HTTP atendida.")


if __name__ == "__main__":
    configurar_logs()
    with ThreadingHTTPServer(("0.0.0.0", 8080), Pagina) as servidor:
        servidor.serve_forever()
