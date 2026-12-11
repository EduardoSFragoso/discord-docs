# -*- coding: utf-8 -*-
"""Pega arquivos do(s) GRF(s) via catalogo, sem saber de qual GRF veio.

Le tools/data/grf_index/catalog.json, acha em qual GRF o arquivo existe
(na ordem de prioridade, com fallback automatico quando um GRF tem o
arquivo corrompido), extrai e valida o magic. Nomes cp949 funcionam.

Uso (do root do repo):
  python tools/pega.py data\\sprite\\몬스터\\baphomet.spr
  python tools/pega.py <arquivo> [...] --pasta <caminhoabs> --para tools/data/pega
  python tools/pega.py --listar data\\texture\\프론테라
"""
import os
import sys

# console Windows em cp1252 nao imprime coreano; degrada em vez de quebrar
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

CATALOGO = os.path.join(AQUI, "data", "grf_index", "catalog.json")
# pastas onde os GRFs costumam estar nesta maquina (nenhum caminho e fixo:
# --pasta vence; se nada for achado, tenta o cwd)
# padrao: pasta atual; passe --pasta com a pasta dos seus GRFs
PASTAS_PADRAO = ["."]

# magic conhecido por extensao (None = sem magic verificavel)
MAGICS = {"spr": b"SP", "act": b"AC", "bmp": b"BM", "wav": b"RIFF",
          "gif": b"GIF", "gnd": b"GRGN", "gat": b"GRGA", "rsw": b"GRSW"}


def _args(argv):
    arquivos, opts = [], {"--pasta": None, "--para": ".", "--listar": None}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in opts:
            opts[a] = argv[i + 1]
            i += 2
        elif a in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        else:
            arquivos.append(a)
            i += 1
    return arquivos, opts


def _prioridade(catalogo):
    """Ordem de busca dos GRFs (normaliza o alias game.grf -> data.grf)."""
    rank, ordem = {}, []
    for i, nome in enumerate(catalogo["prioridade"]):
        nome = "data.grf" if nome == "game.grf" else nome
        if nome in catalogo["grfs"]:
            rank[nome] = i
            ordem.append(nome)
    for nome in catalogo["grfs"]:
        if nome not in rank:
            ordem.append(nome)
    return ordem


def _candidatos(catalogo, caminho, ordem):
    """GRFs que tem o arquivo, em ordem de prioridade."""
    alvo = caminho.replace("/", "\\").lstrip("\\")
    tem = catalogo["files"].get(alvo, [])
    return sorted(tem, key=lambda g: ordem.index(g) if g in ordem else 999)


def _localiza_grfs(pasta):
    """Resolve o diretorio dos GRFs: --pasta vence; senao tenta as padrao."""
    cand = [pasta] if pasta else PASTAS_PADRAO
    for p in cand:
        if p and os.path.isdir(p):
            return p
    return None


def main():
    arquivos, opts = _args(sys.argv[1:])
    if not (os.path.exists(CATALOGO) or os.path.exists(CATALOGO + ".gz")):
        sys.exit(f"catalogo nao encontrado ({CATALOGO}); rode: "
                 "python tools/grf_catalog.py --rebuild")
    from json_idx import carregar
    catalogo = carregar(CATALOGO)
    ordem = _prioridade(catalogo)

    if opts["--listar"]:
        pref = opts["--listar"].replace("/", "\\").lstrip("\\")
        achados = [f for f in catalogo["files"] if f.startswith(pref)]
        for f in achados[:100]:
            print(f, "<-", ", ".join(catalogo["files"][f]))
        print(f"[{len(achados)} arquivos; mostrando ate 100]")
        return

    if not arquivos:
        print(__doc__)
        sys.exit(1)

    from grf_extract import Grf

    pasta = _localiza_grfs(opts["--pasta"])
    if not pasta:
        sys.exit("nenhuma pasta com GRFs encontrada; use --pasta <dir>")

    falhas = []
    for caminho in arquivos:
        alvo = caminho.replace("/", "\\").lstrip("\\")
        cands = _candidatos(catalogo, alvo, ordem)
        if not cands:
            falhas.append((alvo, "nao existe em nenhum GRF indexado"))
            continue
        ext = alvo.rsplit(".", 1)[-1].lower()
        magic = MAGICS.get(ext)
        ok = False
        for grf in cands:
            gpath = os.path.join(pasta, grf)
            if not os.path.exists(gpath):
                continue
            try:
                dados = Grf(gpath).read(alvo)
                if magic and not dados.startswith(magic):
                    print(f"  magic invalido em {grf}; tentando proximo...")
                    continue
            except Exception as e:
                print(f"  erro lendo de {grf}: {e}; tentando proximo...")
                continue
            rel = alvo.split("\\", 1)[1] if alvo.lower().startswith("data\\") else alvo
            destino = os.path.join(opts["--para"], *rel.split("\\"))
            os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
            with open(destino, "wb") as f:
                f.write(dados)
            print(f"OK {destino}  <-  {grf} ({len(dados):,} bytes)")
            ok = True
            break
        if not ok:
            falhas.append((alvo, f"GRFs candidatos na pasta {pasta}: "
                                 f"{', '.join(cands)} (nenhum leu com magic valido)"))

    if falhas:
        print("\nFALHARAM:")
        for alvo, motivo in falhas:
            print(f"  {alvo}: {motivo}")
        sys.exit(1)


if __name__ == "__main__":
    main()
