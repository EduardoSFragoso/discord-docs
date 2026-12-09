# -*- coding: utf-8 -*-
"""Catalogo unificado de todos os GRFs indexados, sem caminho fixo.

Le os *.full.json de tools/data/grf_index/ e gera catalog.json:
  - grfs: {nome_do_arquivo.grf: {size, count, snapshots}}  (so nomes)
  - prioridade: ordem de busca quando varios GRFs tem o mesmo arquivo
  - files: {arquivo: [grf1, grf2, ...]}  (grfs em ordem de prioridade)

O caminho real dos GRFs e passado em tempo de uso (resolucao por pasta):
  python tools/grf_catalog.py <pasta_com_os_grfs> <arquivo> [...]
    -> extrai os arquivos pedidos usando o GRF certo que estiver na pasta

Para recriar o catalogo: python tools/grf_catalog.py --rebuild
"""
import gzip
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from json_idx import abrir, carregar  # noqa: E402  (le .json ou .json.gz)

IDX_DIR = os.path.join(AQUI, "data", "grf_index")
CATALOG = os.path.join(IDX_DIR, "catalog.json")      # legado (leitura)
CATALOG_GZ = os.path.join(IDX_DIR, "catalog.json.gz")  # formato atual

# ordem de prioridade para resolucao (primeiro GRF da lista vence):
# game e o cliente vivo; custom/v2 tem conteudo novo; classic tem legados;
# official e o mais antigo
PRIORIDADE = ["game.grf", "custom_decoded_v2.grf", "custom_decoded.grf",
              "classic_decoded.grf", "official_decoded.grf"]


def rebuild():
    grfs = {}
    files = {}
    for fn in sorted(os.listdir(IDX_DIR)):
        if not (fn.endswith(".full.json") or fn.endswith(".full.json.gz")):
            continue
        d = carregar(os.path.join(IDX_DIR, fn))
        nome = d["grf"]  # basename (indices novos); fallback p/ antigos
        if os.sep in nome or "/" in nome:
            nome = os.path.basename(nome)
        grfs[nome] = {"size": d["grf_size"], "count": d["count"],
                      "snapshots": d["snapshots"]}
        for f in d["files"]:
            files.setdefault(f, []).append(nome)
    # ordena cada lista pela prioridade; grfs fora da lista ficam no fim
    def chave(nome):
        return PRIORIDADE.index(nome) if nome in PRIORIDADE else len(PRIORIDADE)
    for f in files:
        files[f].sort(key=chave)
    cat = {"grfs": grfs, "prioridade": PRIORIDADE, "files": files}
    with gzip.open(CATALOG_GZ, "wt", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False)
    print(f"catalogo: {len(grfs)} grfs, {len(files)} arquivos -> {CATALOG_GZ}")


def resolver(nome_grf, pasta):
    """Procura nome_grf em pasta e subpastas uteis; devolve caminho ou None."""
    cand = os.path.join(pasta, nome_grf)
    if os.path.exists(cand):
        return cand
    return None


def extrair(pasta, alvos, saida=None):
    """Extrai alvos (caminhos dentro do GRF) usando os GRFs de pasta,
    escolhendo automaticamente o GRF de maior prioridade que tiver o
    arquivo. Devolve dict {arquivo: (grf, caminho_local)}."""
    from grf_extract import Grf
    cat = json.load(open(CATALOG, encoding="utf-8"))
    abertos = {}
    onde = {}
    for nome_grf in cat["grfs"]:
        caminho = resolver(nome_grf, pasta)
        if caminho:
            onde[nome_grf] = caminho
    resultado = {}
    for alvo in alvos:
        for nome_grf in cat["files"].get(alvo, []):
            if nome_grf not in onde:
                continue  # esse GRF nao esta na pasta informada
            if nome_grf not in abertos:
                abertos[nome_grf] = Grf(onde[nome_grf])
            try:
                dados = abertos[nome_grf].read(alvo)
            except Exception:
                continue  # corrompido nesse GRF; tenta o proximo
            destino = None
            if saida:
                destino = os.path.join(saida, *alvo.split("\\"))
                os.makedirs(os.path.dirname(destino), exist_ok=True)
                with open(destino, "wb") as fh:
                    fh.write(dados)
            resultado[alvo] = (nome_grf, destino)
            break
    return resultado


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:]]
    if not args or args[0] == "--rebuild":
        rebuild()
        sys.exit(0)
    pasta = args[0]
    alvos = args[1:]
    res = extrair(pasta, alvos, saida=None)
    if not res:
        print("nada encontrado (verifique a pasta dos GRFs)")
        sys.exit(1)
    for alvo, (grf, _) in res.items():
        print(f"{grf}: {alvo}")
