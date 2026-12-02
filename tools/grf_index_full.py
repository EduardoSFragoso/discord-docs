# -*- coding: utf-8 -*-
"""Index completo de um GRF, inclusive repacks com tabela partida.

Para cada arquivo salva: posicao, tamanho compactado/real, tipo de
codificacao e em quais snapshots da tabela ele aparece (base para
comparar GRFs e diagnosticar corrupcao).

Uso: python tools/grf_index_full.py <caminho.do.grf> <saida.json>
"""
import datetime
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grf_extract import Grf  # noqa: E402


def indexar(caminho_grf, saida):
    g = Grf(caminho_grf)
    snaps = g.snapshots or [g.entries]
    files = {}
    for i, snap in enumerate(snaps):
        for nome, (srclen, saligned, declen, srcpos, ftype) in snap.items():
            reg = files.setdefault(nome, [srcpos, srclen, saligned, declen,
                                          ftype, []])
            reg[5].append(i)
    stats_ext = {}
    stats_pasta = {}
    for nome, reg in files.items():
        ext = nome.rsplit(".", 1)[-1].lower() if "." in nome else "(sem)"
        stats_ext[ext] = stats_ext.get(ext, 0) + 1
        pasta = nome.split("\\", 2)[1] if "\\" in nome else "(raiz)"
        stats_pasta[pasta] = stats_pasta.get(pasta, 0) + 1
    idx = {
        "grf": os.path.basename(caminho_grf),  # so o nome: index portavel
        "grf_size": os.path.getsize(caminho_grf),
        "grf_version": f"0x{g.version:x}",
        "generated": datetime.datetime.now().isoformat(timespec="seconds"),
        "snapshots": [len(s) for s in snaps],
        "count": len(files),
        "stats_ext": dict(sorted(stats_ext.items(),
                                 key=lambda x: -x[1])),
        "stats_pasta": dict(sorted(stats_pasta.items(),
                                   key=lambda x: -x[1])),
        "files": dict(sorted(files.items())),
    }
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False)
    print(f"{len(files)} arquivos, {len(snaps)} snapshot(s) -> {saida}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    indexar(sys.argv[1], sys.argv[2])
