import re
import ssl
from http.client import HTTPException
from urllib.error import HTTPError, URLError

from configuracao import MENSAGEM_SEM_CONFIGURACAO, carregar_configuracao
from ollama_cliente import consultar_ollama
from prompt import montar_mensagem

MENSAGEM_TEMPO_ESGOTADO = "O Ollama não respondeu dentro do tempo de espera."
AVISO_TRECHO = "[Não foi possível verificar no enunciado]"
AVISO_SEM_TRECHOS = (
    "Aviso: o modelo não trouxe trechos de apoio. Nada abaixo foi verificado "
    "no enunciado; confira cada item no texto original.\n\n"
)

# O rótulo "Trecho de apoio:" em qualquer posição da linha, com o texto que o
# segue até o próximo rótulo ou o fim da linha.
APOIO = re.compile(
    r"(trechos?\s+de\s+apoio\s*:)(.*?)(?=trechos?\s+de\s+apoio\s*:|$)",
    re.IGNORECASE | re.MULTILINE,
)
CITACAO_RETA = re.compile(r'"([^"]+)"')
CITACAO_CURVA = re.compile(r"“([^”]+)”")


def normalizar(texto: str) -> str:
    """Troca qualquer sequência de espaços ou quebras de linha por um espaço."""
    return " ".join(texto.split())


def verificar_trechos_de_apoio(enunciado: str, resposta: str) -> str:
    """Troca por um aviso cada citação que não aparece literalmente no enunciado.

    Conferem-se as citações em aspas curvas em qualquer parte da resposta e,
    depois do rótulo "Trecho de apoio:", também as aspas retas e o texto sem aspas.
    """
    base = normalizar(enunciado)

    def presente(trecho: str) -> bool:
        return normalizar(trecho) in base

    def conferir_apoio(apoio: re.Match[str]) -> str:
        rotulo, resto = apoio.groups()
        if "“" in resto or not resto.strip():
            return apoio.group(0)  # aspas curvas: conferidas na etapa seguinte
        if '"' in resto:
            resto = CITACAO_RETA.sub(
                lambda c: c.group(0) if presente(c.group(1)) else AVISO_TRECHO, resto
            )
        elif not presente(resto):
            final = resto[len(resto.rstrip()):]  # separa do próximo rótulo
            resto = " " + AVISO_TRECHO + final
        return rotulo + resto

    def conferir_curva(citacao: re.Match[str]) -> str:
        return citacao.group(0) if presente(citacao.group(1)) else AVISO_TRECHO

    resposta = APOIO.sub(conferir_apoio, resposta)
    return CITACAO_CURVA.sub(conferir_curva, resposta)


def contar_trechos_de_apoio(resposta: str) -> int:
    """Quantas vezes a resposta usa o rótulo "Trecho de apoio:"."""
    return len(APOIO.findall(resposta))


def descrever_erro_http(codigo: int, tem_token: bool) -> str:
    if codigo in (401, 403):
        if tem_token:
            return f"O servidor recusou a credencial (HTTP {codigo}). Confira OLLAMA_TOKEN."
        return f"O servidor exige uma credencial (HTTP {codigo}). Defina a variável OLLAMA_TOKEN."
    if codigo == 404:
        return (
            "O endereço ou o modelo não foi encontrado (HTTP 404). "
            "Confira OLLAMA_URL e OLLAMA_MODELO."
        )
    if codigo in (502, 503, 504):
        return f"O serviço do Ollama está indisponível (HTTP {codigo}). Tente novamente mais tarde."
    return f"O Ollama devolveu o erro HTTP {codigo}."


def descrever_falha_de_conexao(motivo: object) -> str:
    if isinstance(motivo, TimeoutError):
        return MENSAGEM_TEMPO_ESGOTADO
    if isinstance(motivo, ssl.SSLCertVerificationError):
        return "Falha na conexão: o certificado do servidor não foi aceito."
    return f"Falha na conexão com o Ollama: {motivo}"


def analisar_enunciado(texto: str) -> tuple[str | None, str | None]:
    """Consulta o modelo e devolve (checklist verificado, None) ou (None, mensagem de erro)."""
    configuracao, erro_de_configuracao = carregar_configuracao()
    if configuracao is None:
        return None, erro_de_configuracao

    try:
        resposta = consultar_ollama(
            configuracao.endereco,
            configuracao.modelo,
            montar_mensagem(texto),
            configuracao.token,
        )
    # A ordem importa: HTTPError é um URLError, que é um OSError.
    except HTTPError as erro:
        return None, descrever_erro_http(erro.code, bool(configuracao.token))
    except URLError as erro:
        return None, descrever_falha_de_conexao(erro.reason)
    except TimeoutError:
        return None, MENSAGEM_TEMPO_ESGOTADO
    except (OSError, HTTPException):
        return None, "A conexão com o Ollama foi interrompida antes do fim da resposta. Tente novamente."
    except ValueError as erro:
        return None, f"Falha ao ler a resposta do Ollama: {erro}"

    checklist = verificar_trechos_de_apoio(texto, resposta)
    if contar_trechos_de_apoio(resposta) == 0:
        checklist = AVISO_SEM_TRECHOS + checklist
    return checklist, None
