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
OP_MOVE, OP_NEWTABLE, OP_SETLIST = 0, 10, 34


def _rk(ins, consts, regs, shift):
    """Operando RK do Lua 5.1: bit 256 setado = constante, senao registrador."""
    raw = (ins >> shift) & 0x1FF
    if raw >= 256:
        return consts[raw - 256] if raw - 256 < len(consts) else None
    return regs.get(raw)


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


def constroi_tabelas(pr):
    """Executa o bytecode dos lubs de tabela grande (iteminfo, shadowtable).

    Diferente do extrai_pares (linear, só pares), aqui as tabelas aninhadas
    importam: `ItemInfo[501] = {identifiedDisplayName = "...", ...}` compila
    para NEWTABLE + SETTABLEs e o SETTABLE final guarda a tabela no root.
    Retorna dict nome_do_global -> tabela construída (dicts aninhados reais).
    Arrays via SETLIST viram listas; blocos com B=0 (fim de array longo via
    stack top) não são recuperáveis — sobra incompleto, ok p/ metadados.
    """
    regs = {}
    globais = {}
    for ins in pr.code:
        op = ins & 0x3F
        a = (ins >> 6) & 0xFF
        if op == OP_LOADK:
            bx = (ins >> 14) & 0x3FFFF
            regs[a] = pr.consts[bx] if bx < len(pr.consts) else None
        elif op == OP_MOVE:
            regs[a] = regs.get((ins >> 23) & 0x1FF)
        elif op == OP_GETGLOBAL:
            bx = (ins >> 14) & 0x3FFFF
            c = pr.consts[bx] if bx < len(pr.consts) else None
            regs[a] = Sym(_dec(c))
        elif op == OP_GETTABLE:
            bk = _rk(ins, pr.consts, regs, 23)
            ck = _rk(ins, pr.consts, regs, 14)
            regs[a] = Sym(_dec(bk if bk is not None else ck))
        elif op == OP_NEWTABLE:
            regs[a] = {}
        elif op == OP_SETLIST:
            b = (ins >> 23) & 0x1FF
            if b > 0:
                alvo = regs.get(a)
                if isinstance(alvo, list):
                    alvo.extend(_dec(regs.get(a + i)) for i in range(1, b + 1))
        elif op == OP_SETTABLE:
            bk = _rk(ins, pr.consts, regs, 23)
            ck = _rk(ins, pr.consts, regs, 14)
            alvo = regs.get(a)
            if bk is None or not isinstance(alvo, (dict, list)):
                continue
            chave, valor = _dec(bk), _dec(ck)
            if isinstance(alvo, list):
                if isinstance(chave, int):
                    while len(alvo) < chave:
                        alvo.append(None)
                    alvo[chave - 1] = valor
            else:
                alvo[chave] = valor
        elif op == OP_SETGLOBAL:
            bx = (ins >> 14) & 0x3FFFF
            c = pr.consts[bx] if bx < len(pr.consts) else None
            nome = _dec(c)
            if isinstance(nome, str):
                globais[nome] = regs.get(a)
    return globais


def _limpa(v, prof=0):
    """Converte floats integrais em int e poda campos de descrição (longos)."""
    if isinstance(v, float) and v == int(v):
        return int(v)
    if isinstance(v, Sym):
        return v.nome
    if isinstance(v, dict) and prof < 3:
        return {k: _limpa(x, prof + 1) for k, x in v.items()
                if 'escriptionName' not in str(k)}
    if isinstance(v, list) and prof < 3:
        return [_limpa(x, prof + 1) for x in v]
    if isinstance(v, dict):
        return '<prof>'
    return v


def extrai_tabela(grf, lub):
    """Roda constroi_tabelas num lub e devolve {global: tabela} saneado."""
    return {nome: _limpa(tab) for nome, tab in
            constroi_tabelas(ler_lub(grf, lub)).items() if tab is not None}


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
    tabelas = {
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
    # lub de tabela aninhada grande: iteminfo (todos os itens do client,
    # com ClassNum = viewid de equip e slotCount). O nome do global varia
    # por client ('ItemInfo' nos antigos, 'tbl'/'main' no 2025-07-16).
    globais = extrai_tabela(grf, 'iteminfo.lub')
    raiz = max(globais.values(), key=len, default={})
    tabelas['itens'] = {str(k): v for k, v in sorted(raiz.items(),
                                                       key=_chave_num)
                        if isinstance(k, (int, float))}
    return tabelas


def _chave_num(kv):
    k = kv[0]
    return (0, float(k)) if isinstance(k, (int, float)) else (1, str(k))


# ---------------------------------------------------------------------------
# Fontes soltas (overrides em fonte Lua — é o que o client usa de verdade,
# por cima dos lubs do GRF): SystemEN\LuaFiles514\itemInfo.lua (ROenglishRE,
# `tbl = { [id] = {...} }`), itemInfo_C.lua (tbl_custom/tbl_override),
# petinfo.lub (PetNameTable) e pcjobname.lub (PCJobNameTable).

import re

RE_ID = re.compile(r'^\s*\[(\d+)\]\s*=\s*\{')
RE_FIM = re.compile(r'^\s*\},?\s*$')
RE_CAMPO = re.compile(r'^\s*([A-Za-z_]+)\s*=\s*("((?:[^"\\]|\\.)*)"|(-?\d+(?:\.\d+)?))\s*,?\s*$')
RE_TABELA = re.compile(r'^\s*([A-Za-z_]\w*)\s*=\s*\{\s*$')
RE_PAR = re.compile(r'^\s*\[([A-Za-z_0-9\.]+)\]\s*=\s*"((?:[^"\\]|\\.)*)"\s*,?\s*$')

CAMPOS_ITENS = ('identifiedDisplayName', 'identifiedResourceName',
                'unidentifiedDisplayName', 'unidentifiedResourceName',
                'ClassNum', 'slotCount')


def extrai_itens_fonte(caminho):
    """Extrai [id] = { campos } de um itemInfo.lua/itemInfo_C.lua em fonte.

    Retorna dict nome_da_tabela -> {id_int: {campos escalares}}. Só guarda
    os campos de CAMPOS_ITENS (nomes/sprites/view); descrições ficam de fora
    porque são longas e o índice é de ids.
    """
    tabelas = {}
    tabela = None
    id_atual = None
    campos = None
    # ROenglishRE vem em cp949 (nomes de sprite coreanos) com bytes soltos
    # de outras encodes; 'replace' so degrada descricao (que descartamos)
    with open(caminho, encoding='cp949', errors='replace') as f:
        for linha in f:
            if tabela is None:
                m = RE_TABELA.match(linha)
                if m:
                    tabela = m.group(1)
                    tabelas.setdefault(tabela, {})
                continue
            m = RE_ID.match(linha)
            if m:
                id_atual = int(m.group(1))
                campos = {}
                continue
            if id_atual is not None:
                mf = RE_CAMPO.match(linha)
                if mf and mf.group(1) in CAMPOS_ITENS:
                    if mf.group(3) is not None:
                        campos[mf.group(1)] = mf.group(3)
                    elif mf.group(4) is not None:
                        v = float(mf.group(4))
                        campos[mf.group(1)] = int(v) if v == int(v) else v
                    continue
                if RE_FIM.match(linha):
                    tabelas[tabela][id_atual] = campos
                    id_atual, campos = None, None
                    continue
                if linha.strip().startswith('}'):
                    if campos:
                        tabelas[tabela][id_atual] = campos
                    id_atual, campos = None, None
                    tabela = None
    return tabelas


def extrai_pares_fonte(caminho, nome_tabela):
    """Extrai `[chave] = "valor"` de uma tabela de um lub/lua em fonte.

    Chaves viram strings cruas (ex.: 'jobtbl.JT_PORING'); quem resolve
    constantes é o chamador.
    """
    pares = {}
    dentro = False
    with open(caminho, encoding='cp949', errors='replace') as f:
        for linha in f:
            if not dentro:
                dentro = bool(RE_TABELA.match(linha) and
                              linha.split('=')[0].strip() == nome_tabela)
                continue
            if linha.strip().startswith('}'):
                break
            m = RE_PAR.match(linha)
            if m:
                pares[m.group(1)] = m.group(2)
    return pares


def _const_para_id(indice):
    """De um índice id->{const,pasta} tira const->id."""
    return {v.get('const'): int(k) for k, v in indice.items() if v.get('const')}


def aplica_overrides_soltos(grf, pasta_jogo, tabelas):
    """Sobrepõe os índices com as fontes soltas que o client usa de verdade.

    - itens: SystemEN\\LuaFiles514\\itemInfo.lua (+ itemInfo_C.lua:
      tbl_override sobrescreve, tbl_custom só acrescenta) — se existirem;
      senão mantém o iteminfo.lub do GRF.
    - pets: petinfo.lub solto (PetNameTable via consts jobtbl do índice
      de npcs_mobs).
    - jobs: pcjobname.lub solto (PCJobNameTable via consts JOBID) vira o
      campo 'nome' de cada job.
    """
    itens_fonte = os.path.join(pasta_jogo, 'SystemEN', 'LuaFiles514', 'itemInfo.lua')
    if os.path.isfile(itens_fonte):
        tabs = extrai_itens_fonte(itens_fonte)
        itens = dict(tabs.get('tbl', {}))
        c_info = os.path.join(os.path.dirname(itens_fonte), '..', 'itemInfo_C.lua')
        c_info = os.path.normpath(c_info)
        if os.path.isfile(c_info):
            tabs_c = extrai_itens_fonte(c_info)
            for id_item, campos in tabs_c.get('tbl_override', {}).items():
                itens[id_item] = {**(itens.get(id_item, {})), **campos}
            for id_item, campos in tabs_c.get('tbl_custom', {}).items():
                itens.setdefault(id_item, campos)
        tabelas['itens'] = {str(k): v for k, v in sorted(itens.items(),
                                                          key=_chave_num)
                            if isinstance(v, dict) and v}

    datainfo_solto = os.path.join(pasta_jogo, 'data', 'luafiles514',
                                  'lua files', 'datainfo')
    pet_lub = os.path.join(datainfo_solto, 'petinfo.lub')
    if os.path.isfile(pet_lub):
        pares = extrai_pares_fonte(pet_lub, 'PetNameTable')
        consts = _const_para_id(tabelas.get('npcs_mobs', {}))
        pets = {}
        for chave, valor in pares.items():
            parte = chave.split('.')[-1]
            if parte in consts:
                pets[str(consts[parte])] = {'sprite': valor}
        tabelas['pets'] = {str(k): v for k, v in sorted(pets.items(),
                                                         key=_chave_num)}

    job_lub = os.path.join(datainfo_solto, 'pcjobname.lub')
    if os.path.isfile(job_lub):
        pares = extrai_pares_fonte(job_lub, 'PCJobNameTable')
        consts = _const_para_id(tabelas.get('jobs', {}))
        for chave, valor in pares.items():
            parte = chave.split('.')[-1]
            if parte in consts:
                registro = tabelas['jobs'].get(str(consts[parte]))
                if isinstance(registro, dict):
                    registro['nome'] = valor
    return tabelas


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('grf')
    ap.add_argument('pasta_saida')
    ap.add_argument('--pasta-jogo', default=None,
                    help='pasta do client (com SystemEN/ e data/); aplica os '
                         'overrides soltos que o client usa de verdade '
                         '(SystemEN itemInfo, petinfo, pcjobname)')
    args = ap.parse_args()
    os.makedirs(args.pasta_saida, exist_ok=True)
    grf = Grf(args.grf)
    tag = 'client2025' if 'WarpGate' in args.grf or 'warp' in args.grf.lower() else 'client'
    tabelas = extrair_tudo(grf)
    if args.pasta_jogo:
        tabelas = aplica_overrides_soltos(grf, args.pasta_jogo, tabelas)
    for nome, dados in tabelas.items():
        saida = os.path.join(args.pasta_saida, f'ids_{nome}_{tag}.json')
        with open(saida, 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=1)
        print(f'{nome}: {len(dados)} entradas -> {saida}')


if __name__ == '__main__':
    main()
