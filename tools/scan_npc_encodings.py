"""Escaneia arquivos em busca de padrões em UTF-8, UTF-16-LE e UTF-16-BE.

Uso:
    python tools/scan_npc_encodings.py <pasta> --pattern booster --pattern valkyrie
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from collections.abc import Iterator


def encoding_hits(data: bytes, pattern: str) -> list[str]:
    """Retorna as codificações nas quais o pattern aparece no conteúdo."""
    lowered = data.lower()
    hits: list[str] = []
    for encoding in ('utf-8', 'utf-16-le', 'utf-16-be'):
        encoded = pattern.encode(encoding).lower()
        if encoded in lowered:
            hits.append(f'{pattern} ({encoding})')
    return hits


def scan_tree(root: Path, patterns: list[str]) -> Iterator[tuple[str, list[str]]]:
    """Percorre root ignorando .git e retorna caminho relativo e ocorrências."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name != '.git']
        for filename in filenames:
            path = Path(dirpath) / filename
            try:
                data = path.read_bytes()
            except OSError as error:
                print(f'Aviso: não foi possível ler {path}: {error}', file=sys.stderr)
                continue
            hits: list[str] = []
            for pattern in patterns:
                hits.extend(encoding_hits(data, pattern))
            if hits:
                yield path.relative_to(root).as_posix(), hits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='Pasta raiz a ser escaneada')
    parser.add_argument('--pattern', dest='patterns', action='append', required=True,
                        help='Padrão de texto; repita para buscar vários')
    args = parser.parse_args(argv)

    count = 0
    for relative, hits in scan_tree(args.root, args.patterns):
        count += 1
        print(f'{relative} -> {hits}')
    print(f'total arquivos com match: {count}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
