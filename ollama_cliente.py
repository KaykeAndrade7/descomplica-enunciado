import json
import os
import ssl
from urllib.request import Request, urlopen


def consultar_ollama(
    endereco: str,
    modelo: str,
    texto: str,
    token: str = "",
    tempo_limite: int = 120,
    temperatura: float | None = None,
    max_tokens: int | None = None,
) -> str:
    """Envia uma mensagem ao Ollama e devolve o texto da resposta."""
    pedido = {
        "model": modelo,
        "messages": [{"role": "user", "content": texto}],
        "think": False,
        "stream": False,
    }
    opcoes = {}
    if temperatura is not None:
        opcoes["temperature"] = temperatura
    if max_tokens is not None:
        opcoes["num_predict"] = max_tokens
    if opcoes:
        pedido["options"] = opcoes
    requisicao = Request(
        f"{endereco.rstrip('/')}/api/chat",
        data=json.dumps(pedido).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    nome_servidor = os.getenv("OLLAMA_NOME_SERVIDOR", "").strip()
    if nome_servidor:
        # Pelo túnel, o endereço é 127.0.0.1; o servidor escolhe o serviço pelo Host.
        requisicao.add_header("Host", nome_servidor)
    if token:
        # "unredirected": a credencial não segue para outro endereço em um redirecionamento.
        requisicao.add_unredirected_header("Authorization", f"Bearer {token}")

    contexto = ssl.create_default_context()
    if os.getenv("OLLAMA_TESTE_SEM_VERIFICACAO_TLS") == "1":
        contexto.check_hostname = False
        contexto.verify_mode = ssl.CERT_NONE

    with urlopen(requisicao, timeout=tempo_limite, context=contexto) as resposta:
        corpo = resposta.read()

    try:
        dados = json.loads(corpo)
    except ValueError as erro:
        raise ValueError(
            "O Ollama devolveu uma resposta que não é o JSON esperado "
            "(por exemplo, uma página de indisponibilidade)."
        ) from erro

    try:
        mensagem = dados["message"]
        conteudo = mensagem["content"]
    except (KeyError, TypeError) as erro:
        raise ValueError("O Ollama devolveu uma resposta em formato inesperado.") from erro

    if not isinstance(conteudo, str) or not conteudo.strip():
        motivo = dados.get("done_reason")
        if motivo not in ("stop", "length", "load"):
            motivo = "ausente ou não reconhecido"
        tokens = dados.get("eval_count")
        if type(tokens) is not int or tokens < 0:
            tokens = "não informado"
        outros_campos = sum(
            isinstance(valor, str) and bool(valor.strip())
            for chave, valor in mensagem.items()
            if chave not in ("role", "content")
        )
        raise ValueError(
            "O Ollama devolveu uma resposta sem texto.\n"
            f"Motivo de término (done_reason): {motivo}\n"
            f"Tokens gerados (eval_count): {tokens}\n"
            f"Outros campos de mensagem com texto: {outros_campos}"
        )

    return conteudo
