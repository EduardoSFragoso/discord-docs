"""Extrai a tabela oficial de robes (viewid -> constante -> pasta) de um data.grf.

Lê `spriterobeid.lub` (SPRITE_ROBE_IDs: constante -> id numérico) e
`spriterobename.lub` (constante -> pasta em data\\sprite\\로브\\), junta os dois
e salva um JSON por client. Serve de referência para escolher viewids válidos
sem depender de teste in-game (client 2025 corrompe o render do corpo com
viewid fora da tabela).

Uso:
    python tools/robe_ids.py <data.grf> <saida.json>

Os lubs ficam em `data\\luafiles514\\lua files\\datainfo\\` (clients até ~2022)
ou `14\\lua files\\datainfo\\` (client 2025-07-16); o script tenta os dois.
"""

import json
import struct
import sys

from grf_extract import Grf
from lub_reader import parse_lub

OPS_SETTABLE = 9
OPS_GETTABLE = 6


def _rk(c, consts):
    # mesmo esquema do _disasm do lub_reader: >= 256 constante, senão register
    return consts[c - 256] if c >= 256 else None


def extrai_tabela(pr):
    """Varre o bytecode e devolve os pares (chave, valor) de cada SETTABLE.

    Cobre os dois formatos usados pelos lubs de robe:
    - spriterobeid: SETTABLE K[str] K[num]  (constante -> id)
    - spriterobename: GETTABLE K[str] seguido de SETTABLE R K[str] (pasta)
    """
    pares = []
    pendente = None  # chave do último GETTABLE com constante string
    for ins in pr.code:
        op = ins & 0x3F
        b = (ins >> 23) & 0x1FF
        c = (ins >> 14) & 0x1FF
        if op == OPS_GETTABLE:
            k = _rk(c, pr.consts)
            if isinstance(k, bytes):
                pendente = k
        elif op == OPS_SETTABLE:
            bk = _rk(b, pr.consts)
            ck = _rk(c, pr.consts)
            if isinstance(ck, bytes):
                ck = ck.decode('cp949', 'backslashreplace')
            if bk is not None and ck is not None and isinstance(bk, bytes):
                pares.append((bk.decode('cp949', 'backslashreplace'), ck))
            elif bk is None and ck is not None and pendente is not None:
                pares.append((pendente.decode('cp949', 'backslashreplace'), ck))
                pendente = None
    return pares


def ler_lub(grf, nome):
    for prefixo in ('data\\luafiles514\\lua files\\datainfo\\',
                    '14\\lua files\\datainfo\\'):
        caminho = prefixo + nome
        try:
            return parse_lub(grf.read(caminho))
        except KeyError:
            continue
    raise FileNotFoundError(f'{nome} nao encontrado em {grf.path if hasattr(grf, "path") else grf.f.name}')


def extrair(grf):
    id_pr = ler_lub(grf, 'spriterobeid.lub')
    nome_pr = ler_lub(grf, 'spriterobename.lub')
    ids = {k: int(v) for k, v in extrai_tabela(id_pr)
           if isinstance(k, str) and isinstance(v, float)}
    pastas = dict(extrai_tabela(nome_pr))
    tabela = {}
    for k, vid in sorted(ids.items(), key=lambda kv: kv[1]):
        tabela[str(vid)] = {'const': k, 'pasta': pastas.get(k)}
    return tabela


def main():
    grf_path, saida = sys.argv[1], sys.argv[2]
    tabela = extrair(Grf(grf_path))
    with open(saida, 'w', encoding='utf-8') as f:
        json.dump(tabela, f, ensure_ascii=False, indent=1)
    print(f'{len(tabela)} robes -> {saida} (max id {max(map(int, tabela))})')


if __name__ == '__main__':
    main()
