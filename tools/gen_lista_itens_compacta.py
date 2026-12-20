"""Gera comandos @item consolidados para entries de enchant do rAthena.

Uso:
    python tools/gen_lista_itens_compacta.py <pasta_do_rathena> \
        --groups 1-5,26-30,31 --output itens_teste.txt
Sem --groups, todos os entries são processados. Sem --output, imprime na tela.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from enchant_db_common import (
    format_item_command,
    iter_entry_items,
    load_enchant_body,
    load_item_names,
    parse_id_spec,
    select_entries,
)


def build_lines(entries: list[dict], name2id: dict[str, int],
                name2name: dict[str, str]) -> list[str]:
    """Consolida quantidades por item e agrupa pelo primeiro entry usado."""
    totals: dict[str, int] = defaultdict(int)
    first_group: dict[str, int] = {}
    for entry in entries:
        for name, quantity in iter_entry_items(entry):
            totals[name] += quantity
            first_group.setdefault(name, entry['Id'])

    grouped: dict[int, list[str]] = defaultdict(list)
    for name in totals:
        grouped[first_group[name]].append(name)

    lines = [
        '# QUANTIDADES = total para enchantar TUDO dos entries selecionados.',
        '# Para teste rápido, use quantidades menores (um alvo + materiais de um slot).',
    ]
    for group in sorted(grouped):
        lines.append(f'\n# Grupo {group}')
        names = sorted(grouped[group], key=lambda name: (name2id.get(name, 0), name))
        for name in names:
            lines.append(format_item_command(name, totals[name], name2id, name2name))
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rathena_root', type=Path, help='Pasta raiz do repositório rAthena')
    parser.add_argument('--groups', help='IDs ou faixas, ex.: 1-5,26-30,31; padrão: todos')
    parser.add_argument('--output', type=Path, help='Arquivo de saída; padrão: stdout')
    args = parser.parse_args(argv)

    body = load_enchant_body(args.rathena_root)
    ids = parse_id_spec(args.groups) if args.groups else None
    entries = select_entries(body, ids)
    name2id, name2name = load_item_names(args.rathena_root)
    lines = build_lines(entries, name2id, name2name)

    if args.output:
        args.output.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        print(f'OK: {args.output}')
    else:
        print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
