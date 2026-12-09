# -*- coding: utf-8 -*-
"""Leitura transparente de JSON simples ou gzipado (.json / .json.gz).

Os indices de tools/data/grf_index/ sao grandes e versionados gzipados;
esta e a unica porta de entrada que as tools devem usar para le-los.
"""
import gzip
import io
import json
import os


def abrir(caminho, encoding="utf-8"):
    """Abre <caminho> para leitura de texto, aceitando .json ou .json.gz.

    Se <caminho> nao existir mas <caminho>.gz existir (ou vice-versa,
    quando pedem o .gz e sobrou o solto), abre o que houver. Retorna
    handle de texto (fechar por conta do chamador).
    """
    if os.path.exists(caminho):
        if caminho.endswith(".gz"):
            return gzip.open(caminho, "rt", encoding=encoding)
        return open(caminho, "r", encoding=encoding)
    if caminho.endswith(".gz") and os.path.exists(caminho[:-3]):
        return open(caminho[:-3], "r", encoding=encoding)
    if not caminho.endswith(".gz") and os.path.exists(caminho + ".gz"):
        return gzip.open(caminho + ".gz", "rt", encoding=encoding)
    raise FileNotFoundError(caminho)


def carregar(caminho):
    """json.load de .json ou .json.gz (com os fallbacks de abrir)."""
    with abrir(caminho) as f:
        return json.load(f)
