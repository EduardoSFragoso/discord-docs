"""Extrai as tabelas oficiais de ids visuais de um data.grf do kRO.

Gera um JSON por client com as tabelas que o client usa pra escolher sprites:
jobs (jobidentity + jobname), headgears (accessoryid + accname), armas
(weapontable), robes (spriterobeid + spriterobename), shadow gear
(shadowtable) e NPCs/mobs (npcidentity). Referência pra escolher viewids
válidos sem depender de teste in-game.

Uso:
    python tools/client_ids.py <data.grf> <pasta_saida> [--prefixo wg2025]

Os lubs ficam em `data\\luafiles514\\lua files\\datainfo\\` (clients até ~2022)
ou `14\\lua files\\datainfo\\` (client 2025-07-16); o script tenta os dois.
"""

import argparse
import json
import os
import struct
import sys

from grf_extract import Grf
from lub_reader import parse_lub

# opcode 5 = GETGLOBAL neste bytecode (o _disasm do lub_reader trata 5/7 como
# GET/SETGLOBAL sem distinguir; os contadores de op provam 5=get, 7=set)
OP_LOADK, OP_GETGLOBAL, OP_GETTABLE, OP_SETTABLE, OP_SETGLOBAL = 1, 5, 6, 9, 7


def _k(ins, consts, shift):
    raw = (ins >> shift) & 0x1FF
    return consts[raw - 256] if raw >= 256 else None


class Sym:
    """Referência simbólica: valor de <global>.<const> (ex.: jobtbl.JT_NOVICE)."""

    __slots__ = ('nome',)

    def __init__(self, nome):
        self.nome = nome

    def __repr__(self):
        return f'Sym({self.nome})'


def extrai_pares(pr):
    """Varre o bytecode resolvendo registradores e devolve buckets de pares.

    Um lub pode construir várias tabelas (uma por SETGLOBAL final —
    spriterobename.lub tem RobeNameTable, RobeTopLayer etc.). Retorna
    dict nome_do_global -> lista de (chave, valor); pares antes do primeiro
    SETGLOBAL ficam em ''.
    """
    regs = {}
    buffer_ = []
    buckets = {}
    for ins in pr.code:
        op = ins & 0x3F
        a = (ins >> 6) & 0xFF
        if op == OP_LOADK:
            bx = (ins >> 14) & 0x3FFFF
            regs[a] = pr.consts[bx] if bx < len(pr.consts) else None
        elif op == OP_GETGLOBAL:
            bx = (ins >> 14) & 0x3FFFF
            regs[a] = Sym(pr.consts[bx].decode('cp949', 'backslashreplace')
                          if isinstance(pr.consts[bx], bytes) else pr.consts[bx])
        elif op == OP_GETTABLE:
            bk = _k(ins, pr.consts, 23)
            ck = _k(ins, pr.consts, 14)
            if bk is not None:
                chave = bk
            elif ck is not None:
                chave = ck
            else:
                chave = regs.get((ins >> 14) & 0x1FF)
            regs[a] = Sym(_dec(chave))
        elif op == OP_SETTABLE:
            bk = _k(ins, pr.consts, 23)
            ck = _k(ins, pr.consts, 14)
            chave = _dec(bk) if bk is not None else _dec(regs.get((ins >> 23) & 0x1FF))
            valor = _dec(ck) if ck is not None else _dec(regs.get((ins >> 14) & 0x1FF))
            if chave is not None and valor is not None:
                buffer_.append((chave, valor))
        elif op == OP_SETGLOBAL:
            bx = (ins >> 14) & 0x3FFFF
            nome = (pr.consts[bx].decode('cp949', 'backslashreplace')
                    if isinstance(pr.consts[bx], bytes) else pr.consts[bx])
            buckets[nome] = buffer_
            buffer_ = []
    if buffer_:
        buckets[''] = buffer_
    return buckets


def _dec(c):
    if isinstance(c, bytes):
        return c.decode('cp949', 'backslashreplace')
    if isinstance(c, float) and c == int(c):
        return int(c)
    if isinstance(c, Sym):
        return c.nome
    return c


def ler_lub(grf, nome):
    for prefixo in ('data\\luafiles514\\lua files\\datainfo\\',
                    '14\\lua files\\datainfo\\'):
        try:
            return parse_lub(grf.read(prefixo + nome))
        except KeyError:
            continue
    raise FileNotFoundError(f'{nome} nao encontrado no GRF')


def junta(grf, lub_ids, bucket_ids, lub_nomes, bucket_nomes):
    """Junta (const -> id) e (const -> pasta) de dois buckets num dict id -> pasta."""
    def bucket(arquivo, nome):
        if nome not in arquivo:
            raise KeyError(f'bucket {nome!r} nao encontrado '
                           f'(tem: {sorted(arquivo)})')
        return arquivo[nome]

    ids = {k: v for k, v in bucket(extrai_pares(ler_lub(grf, lub_ids)), bucket_ids)
           if isinstance(k, str) and isinstance(v, int)}
    pastas = {k: v for k, v in bucket(extrai_pares(ler_lub(grf, lub_nomes)), bucket_nomes)
              if isinstance(k, str) and isinstance(v, str)}
    out = {}
    for const, vid in sorted(ids.items(), key=lambda kv: kv[1]):
        out[str(vid)] = {'const': const, 'pasta': pastas.get(const)}
    return out


def extrair_tudo(grf):
    return {
        'jobs': junta(grf, 'jobidentity.lub', 'JTtbl',
                      'jobname.lub', 'JobNameTable'),
        'headgears': junta(grf, 'accessoryid.lub', 'ACCESSORY_IDs',
                           'accname.lub', 'AccNameTable'),
        'armas': junta(grf, 'weapontable.lub', 'Weapon_IDs',
                       'weapontable.lub', 'WeaponNameTable'),
        'robes': junta(grf, 'spriterobeid.lub', 'SPRITE_ROBE_IDs',
                       'spriterobename.lub', 'RobeNameTable'),
        'npcs_mobs': junta(grf, 'npcidentity.lub', 'jobtbl',
                           'jobname.lub', 'JobNameTable'),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('grf')
    ap.add_argument('pasta_saida')
    args = ap.parse_args()
    os.makedirs(args.pasta_saida, exist_ok=True)
    grf = Grf(args.grf)
    tag = 'client2025' if 'WarpGate' in args.grf or 'warp' in args.grf.lower() else 'client'
    tabelas = extrair_tudo(grf)
    for nome, dados in tabelas.items():
        saida = os.path.join(args.pasta_saida, f'ids_{nome}_{tag}.json')
        with open(saida, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
        print(f'{nome}: {len(dados)} entradas -> {saida}')


if __name__ == '__main__':
    main()
