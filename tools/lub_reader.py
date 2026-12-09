# -*- coding: utf-8 -*-
"""Leitor de bytecode Lua 5.1 (.lub compilado do client kRO).

Pega o lub de dentro de um GRF (ou de um arquivo solto) e:
  - lista as constantes da função principal e das funções internas,
    decodificadas de cp949 (padrão dos nomes kRO);
  - faz disassembly das instruções (--disasm);
  - busca um termo nas constantes (--procurar);
  - imprime a tabela como pares chave/valor adjacentes no stream de
    constantes (--pares) — é o formato de spriterobeid.lub
    ("NOME" = id) e spriterobename.lub ([id] = "pasta").

Assume build 32-bit do client (size_t de 4 bytes) e header Lua 5.1
padrão de 12 bytes antes do chunk principal — o caso de todos os
luafiles514 do kRO testados.

Uso:
  python tools/lub_reader.py data\\luafiles514\\lua files\\datainfo\\spriterobename.lub --grf <data.grf do client kRO>
  python tools/lub_reader.py caminho.lub --procurar wings_of_raguel
  python tools/lub_reader.py caminho.lub --pares --procurar raguel
  python tools/lub_reader.py caminho.lub --disasm
"""
import argparse
import io
import struct
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8',
                              errors='backslashreplace')

OPS = {0: 'MOVE', 1: 'LOADK', 2: 'LOADBOOL', 3: 'LOADNIL', 4: 'GETUPVAL',
       5: 'GETGLOBAL', 6: 'GETTABLE', 7: 'SETGLOBAL', 8: 'SETUPVAL',
       9: 'SETTABLE', 10: 'NEWTABLE', 11: 'SELF', 12: 'ADD', 13: 'SUB',
       14: 'MUL', 15: 'DIV', 16: 'MOD', 17: 'POW', 18: 'UNM', 19: 'NOT',
       20: 'LEN', 21: 'CONCAT', 22: 'JMP', 23: 'EQ', 24: 'LT', 25: 'LE',
       26: 'TEST', 27: 'TESTSET', 28: 'CALL', 29: 'TAILCALL', 30: 'RETURN',
       31: 'FORLOOP', 32: 'FORPREP', 33: 'TFORLOOP', 34: 'SETLIST',
       35: 'CLOSE', 36: 'CLOSURE', 37: 'VARARG'}


class Proto:
    def __init__(self):
        self.source = ''
        self.linedef = 0
        self.lastline = 0
        self.nups = 0
        self.nparams = 0
        self.vararg = False
        self.maxstack = 0
        self.code = []       # instruções cruas (u32)
        self.consts = []     # None | bool | float | bytes
        self.protos = []     # Protos aninhados


def _const(d, p):
    t = d[p]
    p += 1
    if t == 0:
        return None, p
    if t == 1:
        return bool(d[p]), p + 1
    if t == 3:
        return struct.unpack_from('<d', d, p)[0], p + 8
    if t == 4:
        n = struct.unpack_from('<I', d, p)[0]
        p += 4
        # a string inclui o \0 final no tamanho
        return d[p:p + n - 1], p + n
    raise ValueError(f'tipo de constante desconhecido: {t} @ {p - 1}')


def _string(d, p):
    """String do dump Lua: size_t (4) + bytes incluindo o \\0.
    Size 0 = string NULL (source omitido em protos aninhados)."""
    n = struct.unpack_from('<I', d, p)[0]
    p += 4
    if n == 0:
        return '', p
    s = d[p:p + n - 1].decode('cp949', 'replace')
    return s, p + n


def _proto(d, p, top=False):
    pr = Proto()
    pr.source, p = _string(d, p)
    pr.linedef, pr.lastline = struct.unpack_from('<II', d, p)
    p += 8
    pr.nups, pr.nparams, vararg, pr.maxstack = d[p], d[p + 1], d[p + 2], d[p + 3]
    pr.vararg = bool(vararg)
    p += 4
    ncode = struct.unpack_from('<I', d, p)[0]
    p += 4
    pr.code = list(struct.unpack_from(f'<{ncode}I', d, p))
    p += 4 * ncode
    nk = struct.unpack_from('<I', d, p)[0]
    p += 4
    for _ in range(nk):
        c, p = _const(d, p)
        pr.consts.append(c)
    nprotos = struct.unpack_from('<I', d, p)[0]
    p += 4
    for _ in range(nprotos):
        sub, p = _proto(d, p)
        pr.protos.append(sub)
    # debug info (lineinfo, locvars, upvalues) — precisa ser pulada para
    # achar o próximo proto irmão no stream
    nline = struct.unpack_from('<I', d, p)[0]
    p += 4 + 4 * nline
    nloc = struct.unpack_from('<I', d, p)[0]
    p += 4
    for _ in range(nloc):
        _, p = _string(d, p)
        p += 8  # startpc, endpc
    nup = struct.unpack_from('<I', d, p)[0]
    p += 4
    for _ in range(nup):
        _, p = _string(d, p)
    return pr, p


def parse_lub(d):
    """Parseia bytecode Lua 5.1 (após os 12 bytes de header) recursivamente."""
    return _proto(d, 12, top=True)[0]


def _dec(c):
    return c.decode('cp949', 'backslashreplace') if isinstance(c, bytes) else c


def _dump_consts(pr, caminho, procurar):
    pad = '  ' * caminho.count('.')
    rot = caminho or 'main'
    linhas = []
    for i, c in enumerate(pr.consts):
        linha = f'{pad}K[{i}] = {_dec(c)!r}'
        if not procurar or procurar.lower() in linha.lower():
            linhas.append(linha)
    if linhas:
        print(f'{pad}--- {rot} (params={pr.nparams} ncode={len(pr.code)} '
              f'nconst={len(pr.consts)} nprotos={len(pr.protos)})')
        for l in linhas:
            print('  ' + l)
    for j, sub in enumerate(pr.protos):
        _dump_consts(sub, f'{caminho}.{j}' if caminho else str(j), procurar)


def _rk(c, consts):
    if c & 0x100:
        i = c & 0xFF
        v = consts[i] if i < len(consts) else '?'
        return f'K[{i}]={_dec(v)!r}'
    return f'R{c}'


def _disasm(pr, caminho):
    pad = '  ' * caminho.count('.')
    print(f'{pad}--- {caminho or "main"}: params={pr.nparams} '
          f'vararg={pr.vararg} stack={pr.maxstack}')
    for i, ins in enumerate(pr.code):
        op = ins & 0x3F
        a = (ins >> 6) & 0xFF
        c = (ins >> 14) & 0x1FF
        b = (ins >> 23) & 0x1FF
        bx = (ins >> 14) & 0x3FFFF
        nome = OPS.get(op, f'OP{op}')
        if op == 1:      # LOADK
            detalhe = f'Bx={bx}  ; {pr.consts[bx]!r}' if bx < len(pr.consts) else f'Bx={bx}'
        elif op in (5, 7):  # GET/SETGLOBAL — Bx é índice de constante
            detalhe = f'A={a} Bx={bx}  ; {_dec(pr.consts[bx])!r}' if bx < len(pr.consts) else f'A={a} Bx={bx}'
        elif op in (6, 9, 11):
            detalhe = f'A={a} B={_rk(b, pr.consts)} C={_rk(c, pr.consts)}'
        else:
            detalhe = f'A={a} B={b} C={c}'
        print(f'{pad}  {i:4d} {nome:10s} {detalhe}')
    for j, sub in enumerate(pr.protos):
        _disasm(sub, f'{caminho}.{j}' if caminho else str(j))


def _pares(pr, procurar):
    """Interpreta o stream de constantes como pares adjacentes
    (bytes, número) = "nome" -> id, e (número, bytes) = [id] -> "pasta"."""
    consts = pr.consts
    i = 0
    while i + 1 < len(consts):
        a, b = consts[i], consts[i + 1]
        if isinstance(a, bytes) and isinstance(b, float):
            nome = a.decode('cp949', 'backslashreplace')
            if not procurar or procurar.lower() in nome.lower():
                print(f'  {nome!r} = {int(b)}')
            i += 2
        elif isinstance(a, float) and isinstance(b, bytes):
            pasta = b.decode('cp949', 'backslashreplace')
            if not procurar or procurar.lower() in pasta.lower():
                print(f'  [{int(a)}] = {pasta!r}')
            i += 2
        else:
            i += 1


def _carregar(args):
    if args.grf:
        sys.path.insert(0, str(args.grf_parent))
        import grf_extract
        g = grf_extract.Grf(str(args.grf))
        return g.read(args.entrada)
    with open(args.entrada, 'rb') as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('entrada', help='caminho do lub no GRF (com --grf) ou arquivo local')
    ap.add_argument('--grf', help='GRF de onde ler (ex.: o data.grf do client kRO)')
    ap.add_argument('--procurar', help='filtra a saída por termo (case-insensitive)')
    ap.add_argument('--pares', action='store_true',
                    help='imprime a tabela como pares nome->id / id->pasta')
    ap.add_argument('--disasm', action='store_true',
                    help='disassembly completo das instruções')
    args = ap.parse_args()

    if args.grf:
        import pathlib
        args.grf_parent = pathlib.Path(__file__).resolve().parent
        # grf_extract fica junto das tools
    d = _carregar(args)
    pr = parse_lub(d)

    if args.pares:
        _pares(pr, args.procurar or '')
    elif args.disasm:
        _disasm(pr, '')
    else:
        _dump_consts(pr, '', args.procurar)


if __name__ == '__main__':
    main()
