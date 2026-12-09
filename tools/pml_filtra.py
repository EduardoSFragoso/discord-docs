# -*- coding: utf-8 -*-
"""Filtra um trace do Procmon (.pml) por processo e palavras-chave no caminho.

Foi assim que se descobriu, por exemplo, que o client usa o .spr de
nível de pasta + .act de subpasta para robes in-game: cada tentativa de
abertura aparece no trace com operação/resultado/caminho.

Dependência: pip install procmon-parser
(log.process.process_name é atributo; log.date() é método.)

Uso:
  python tools/pml_filtra.py trace.PML --processo ragexe --contem wings_of_raguel
  python tools/pml_filtra.py trace.PML --panorama
  python tools/pml_filtra.py trace.PML --processo ragexe --contem sprite elemetal --dedup
"""
import argparse
import collections
import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8',
                              errors='backslashreplace')


def _eventos(caminho_trace):
    from procmon_parser import ProcmonLogsReader
    with open(caminho_trace, 'rb') as f:
        for log in ProcmonLogsReader(f):
            try:
                processo = log.process.process_name
            except Exception:
                continue
            yield processo, str(log.operation), str(log.result), str(log.path)


def panorama(trace, chaves):
    """Contagem de processos + amostras de eventos de arquivo com as chaves."""
    procs = collections.Counter()
    samples = collections.defaultdict(list)
    for processo, op, res, path in _eventos(trace):
        procs[processo] += 1
        pl = path.lower()
        if any(k in pl for k in chaves) and len(samples[processo]) < 15:
            samples[processo].append(f'{op:26s} {res:18s} {path}')
    print('== processos no trace ==')
    for p, n in procs.most_common():
        print(f'  {n:>9}  {p}')
    for p, evs in samples.items():
        print(f'\n== amostras de {p} ==')
        for e in evs:
            print('  ' + e)


def filtra(trace, processo, chaves, dedup):
    vistos = set()
    n = 0
    for pname, op, res, path in _eventos(trace):
        if processo and processo not in pname.lower():
            continue
        pl = path.lower()
        if chaves and not any(k in pl for k in chaves):
            continue
        if dedup:
            chave = (op, res, path)
            if chave in vistos:
                continue
            vistos.add(chave)
        n += 1
        print(f'{op:22s} {res:26s} {path}')
    print(f'\n{n} evento(s)', file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('trace', help='arquivo .pml do Procmon')
    ap.add_argument('--processo', help='filtra por substring do nome do processo (ex.: ragexe)')
    ap.add_argument('--contem', nargs='*', default=[],
                    help='só eventos com uma destas substrings no caminho (case-insensitive)')
    ap.add_argument('--dedup', action='store_true',
                    help='deduplica por (operação, resultado, caminho)')
    ap.add_argument('--panorama', action='store_true',
                    help='resumo: processos presentes + amostras por processo')
    args = ap.parse_args()

    chaves = [k.lower() for k in args.contem]
    if args.panorama:
        panorama(args.trace, chaves or ['.grf', 'data.ini', 'sprite', 'ragexe', 'ragnarok'])
    else:
        filtra(args.trace, args.processo, chaves, args.dedup)


if __name__ == '__main__':
    main()
