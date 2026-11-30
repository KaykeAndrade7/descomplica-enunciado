"""Leitura e validação da configuração, feita antes de qualquer chamada."""

import os
from typing import NamedTuple
from urllib.parse import urlsplit

MENSAGEM_SEM_CONFIGURACAO = "Defina as variáveis OLLAMA_URL e OLLAMA_MODELO (veja o .env.example)."
MENSAGEM_URL_INVALIDA = "OLLAMA_URL inválida. Use um endereço como http://servidor:porta."
MENSAGEM_TOKEN_INVALIDO = (
    "OLLAMA_TOKEN inválida: o valor não pode ter espaços, quebras de linha ou acentos."
)


class Configuracao(NamedTuple):
    endereco: str
    modelo: str
    token: str  # vazio quando o servidor não exige credencial


def endereco_valido(endereco: str) -> bool:
    if any(caractere.isspace() for caractere in endereco):
        return False
    try:
        partes = urlsplit(endereco)
        partes.port  # levanta ValueError se a porta não for um número válido
    except ValueError:
        return False
    return partes.scheme in ("http", "https") and bool(partes.hostname) and not partes.username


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

    return Configuracao(endereco, modelo, token), None
