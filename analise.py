import logging
import re
import ssl
import time
from http.client import HTTPException
from urllib.error import HTTPError, URLError

from configuracao import MENSAGEM_SEM_CONFIGURACAO, carregar_configuracao
from ollama_cliente import consultar_ollama
from prompt import montar_mensagem

registro = logging.getLogger("descomplica")
registro.addHandler(logging.NullHandler())  # sem configurar_logs(), nada é impresso

MENSAGEM_TEMPO_ESGOTADO ="O Ollama não respondeu dentro do tempo de espera."
AVISO_TRECHO = "[Não foi possível verificar no enunciado]"
LEMBRETE = (
    "Item sem trecho de apoio não está confirmado. A conferência verifica se o trecho "
    "existe no enunciado, não se ele sustenta o item."
)
AVISO_SEM_TRECHOS = (
    "Aviso: o modelo não trouxe trechos de apoio. Nada abaixo foi verificado "
    "no enunciado; confira cada item no texto original.\n\n"
)

ROTULO = r"trechos?\s+de\s+apoio\s*:"
# O miolo de uma citação que continua em até três linhas seguintes, sem passar
# por linha em branco nem por outro rótulo.
_LINHA = rf'(?:(?!{ROTULO})[^"“”\n])*'
_MIOLO = rf"{_LINHA}(?:\n(?![ \t]*\n){_LINHA}){{0,3}}"
# O rótulo em qualquer posição, a citação entre aspas que o segue (se houver) e
# o restante até o próximo rótulo ou o fim da linha.
APOIO = re.compile(
    rf'({ROTULO})((?:\s*(?:"{_MIOLO}"|“{_MIOLO}”))?.*?)(?={ROTULO}|$)',
    re.IGNORECASE | re.MULTILINE,
)
CITACAO_RETA = re.compile(r'"([^"]+)(?:"|$)')  # a última pode estar sem fechar
# Linha formada só por uma citação, usada quando o modelo não repete o rótulo.
LINHA_SO_CITACAO = re.compile(r'^([ \t]*(?:[-*][ \t]*)?)"([^"\n]+)"([ \t.;,]*)$', re.MULTILINE)
CITACAO_CURVA = re.compile(r"“([^”]+)”")


def normalizar(texto: str) -> str:
    """Troca qualquer sequência de espaços ou quebras de linha por um espaço."""
    return " ".join(texto.split())


def verificar_trechos_de_apoio(enunciado: str, resposta: str) -> str:
    """Troca por um aviso cada citação que não aparece literalmente no enunciado.

    Conferem-se as citações em aspas curvas em qualquer parte da resposta, as
    linhas formadas só por uma citação e, depois do rótulo "Trecho de apoio:",
    também as aspas retas, as aspas sem par e o texto sem aspas. Um rótulo sem
    citação recebe o aviso.
    """
    base = normalizar(enunciado)

    def presente(trecho: str) -> bool:
        return normalizar(trecho) in base

    def conferir_apoio(apoio: re.Match[str]) -> str:
        rotulo, resto = apoio.groups()
        aviso = rotulo + " " + AVISO_TRECHO + resto[len(resto.rstrip()):]
        sem_aspas = re.sub('["“”]', "", resto).strip(" .;")

        if not sem_aspas:
            depois = apoio.string[apoio.end():].lstrip()
            if not resto.strip() and depois.startswith(('"', "“")):
                return apoio.group(0)  # a citação está na linha de baixo
            return aviso
        if sum(resto.count(aspa) for aspa in '"“”') == 1:  # aspas sem par
            return apoio.group(0) if presente(sem_aspas) else aviso
        if "“" in resto:
            return apoio.group(0)  # aspas curvas: conferidas na etapa seguinte
        if '"' in resto:
            return rotulo + CITACAO_RETA.sub(
                lambda c: c.group(0) if presente(c.group(1)) else AVISO_TRECHO, resto
            )
        return apoio.group(0) if presente(sem_aspas) else aviso

    def conferir_curva(citacao: re.Match[str]) -> str:
        return citacao.group(0) if presente(citacao.group(1)) else AVISO_TRECHO

    def conferir_linha_solta(linha: re.Match[str]) -> str:
        inicio, trecho, fim = linha.groups()
        return linha.group(0) if presente(trecho) else inicio + AVISO_TRECHO + fim

    resposta = APOIO.sub(conferir_apoio, resposta)
    resposta = LINHA_SO_CITACAO.sub(conferir_linha_solta, resposta)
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
        registro.info("Configuração ausente ou inválida; nada foi enviado.")
        return None, erro_de_configuracao

    # Os registros têm só metadados: nunca o enunciado, a resposta, a credencial nem o endereço.
    registro.info(
        "Consulta iniciada: %d caracteres, modelo %s, timeout %ds, temperatura %s, limite de tokens %s.",
        len(texto),
        configuracao.modelo,
        configuracao.tempo_limite,
        "padrão" if configuracao.temperatura is None else configuracao.temperatura,
        "padrão" if configuracao.max_tokens is None else configuracao.max_tokens,
    )
    inicio = time.monotonic()
    try:
        resposta = consultar_ollama(
            configuracao.endereco,
            configuracao.modelo,
            montar_mensagem(texto),
            configuracao.token,
            configuracao.tempo_limite,
            configuracao.temperatura,
            configuracao.max_tokens,
        )
    # A ordem importa: HTTPError é um URLError, que é um OSError.
    except HTTPError as erro:
        return _falha(descrever_erro_http(erro.code, bool(configuracao.token)))
    except URLError as erro:
        return _falha(descrever_falha_de_conexao(erro.reason))
    except TimeoutError:
        return _falha(MENSAGEM_TEMPO_ESGOTADO)
    except (OSError, HTTPException):
        return _falha("A conexão com o Ollama foi interrompida antes do fim da resposta. Tente novamente.")
    except ValueError as erro:
        return _falha(f"Falha ao ler a resposta do Ollama: {erro}")

    checklist = verificar_trechos_de_apoio(texto, resposta)
    if contar_trechos_de_apoio(resposta) == 0:
        checklist = AVISO_SEM_TRECHOS + checklist
    registro.info(
        "Consulta concluída em %.1fs: resposta de %d caracteres, %d trechos de apoio, %d não verificados.",
        time.monotonic() - inicio,
        len(resposta),
        contar_trechos_de_apoio(resposta),
        checklist.count(AVISO_TRECHO),
    )
    return checklist, None


def _falha(mensagem: str) -> tuple[None, str]:
    """Registra a falha (a mensagem já é segura para o usuário) e a devolve."""
    registro.info("Consulta falhou: %s", mensagem)
    return None, mensagem
