"""Leitura e validação da configuração, feita antes de qualquer chamada."""

import logging
import os
import sys
from typing import NamedTuple
from urllib.parse import urlsplit

MENSAGEM_SEM_CONFIGURACAO = "Defina as variáveis OLLAMA_URL e OLLAMA_MODELO (veja o .env.example)."
MENSAGEM_URL_INVALIDA = "OLLAMA_URL inválida. Use um endereço como http://servidor:porta."
MENSAGEM_TOKEN_INVALIDO = (
    "OLLAMA_TOKEN inválida: o valor não pode ter espaços, quebras de linha ou acentos."
)


TEMPO_LIMITE_PADRAO = 120  # segundos
TEMPO_LIMITE_MAXIMO = 600
TEMPERATURA_MAXIMA = 2.0


class Configuracao(NamedTuple):
    endereco: str
    modelo: str
    token: str  # vazio quando o servidor não exige credencial
    tempo_limite: int = TEMPO_LIMITE_PADRAO
    temperatura: float | None = None  # None: vale o padrão do modelo
    max_tokens: int | None = None  # None: vale o padrão do modelo


def _numero_inteiro(texto: str, minimo: int, maximo: int | None = None) -> int | None:
    try:
        valor = int(texto)
    except ValueError:
        return None
    return valor if valor >= minimo and (maximo is None or valor <= maximo) else None


def _numero_decimal(texto: str, minimo: float, maximo: float) -> float | None:
    try:
        valor = float(texto)
    except ValueError:
        return None
    return valor if minimo <= valor <= maximo else None  # recusa também nan e infinito


def endereco_valido(endereco: str) -> bool:
    if any(caractere.isspace() for caractere in endereco):
        return False
    try:
        partes = urlsplit(endereco)
        partes.port  # levanta ValueError se a porta não for um número válido
    except ValueError:
        return False
    return partes.scheme in ("http", "https") and bool(partes.hostname) and not partes.username


NIVEIS_DE_LOG = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


class _SaidaDeErro(logging.StreamHandler):
    """Manipulador próprio do programa: permite reconhecê-lo sem confundir com outros."""


def configurar_logs() -> None:
    """Liga os registros do programa na saída de erro. LOG_NIVEL escolhe o nível (padrão: WARNING).

    A função garante a saída de erro, e só ela. O manipulador próprio do programa é refeito a cada
    chamada, ligado ao stderr atual. Se outro manipulador, de terceiros, já escreve nesse stderr,
    nada é acrescentado. Manipuladores de arquivo ou de stdout ficam como estão e recebem os
    registros além do stderr.
    """
    nivel = os.getenv("LOG_NIVEL", "").strip().upper()
    if nivel not in NIVEIS_DE_LOG:
        nivel = "WARNING"
    registro = logging.getLogger("descomplica")
    registro.setLevel(nivel)
    for antigo in [m for m in registro.handlers if isinstance(m, _SaidaDeErro)]:
        registro.removeHandler(antigo)
    if not any(getattr(m, "stream", None) is sys.stderr for m in registro.handlers):
        manipulador = _SaidaDeErro(sys.stderr)
        manipulador.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        registro.addHandler(manipulador)


def carregar_configuracao() -> tuple[Configuracao | None, str | None]:
    """Devolve (configuração, None) ou (None, mensagem de erro). Nunca expõe o token."""
    endereco = os.getenv("OLLAMA_URL", "").strip()
    modelo = os.getenv("OLLAMA_MODELO", "").strip()
    token = os.getenv("OLLAMA_TOKEN", "").strip()

    if not endereco or not modelo:
        return None, MENSAGEM_SEM_CONFIGURACAO
    if not endereco_valido(endereco):
        return None, MENSAGEM_URL_INVALIDA
    if token and not (token.isascii() and token.isprintable() and " " not in token):
        return None, MENSAGEM_TOKEN_INVALIDO

    tempo_limite, temperatura, max_tokens = TEMPO_LIMITE_PADRAO, None, None
    # As mensagens citam só o nome da variável, nunca o valor digitado.
    texto = os.getenv("OLLAMA_TIMEOUT", "").strip()
    if texto:
        tempo_limite = _numero_inteiro(texto, 1, TEMPO_LIMITE_MAXIMO)
        if tempo_limite is None:
            return None, f"OLLAMA_TIMEOUT inválida. Use segundos, de 1 a {TEMPO_LIMITE_MAXIMO}."
    texto = os.getenv("OLLAMA_TEMPERATURA", "").strip()
    if texto:
        temperatura = _numero_decimal(texto, 0.0, TEMPERATURA_MAXIMA)
        if temperatura is None:
            return None, f"OLLAMA_TEMPERATURA inválida. Use um número de 0 a {TEMPERATURA_MAXIMA:g}."
    texto = os.getenv("OLLAMA_MAX_TOKENS", "").strip()
    if texto:
        max_tokens = _numero_inteiro(texto, 1)
        if max_tokens is None:
            return None, "OLLAMA_MAX_TOKENS inválida. Use um número inteiro maior que zero."

    return Configuracao(endereco, modelo, token, tempo_limite, temperatura, max_tokens), None
