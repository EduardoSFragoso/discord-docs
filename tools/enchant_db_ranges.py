"""Resume faixas de entries de db/re/item_enchant.yml do rAthena.

Uso:
    python tools/enchant_db_ranges.py <pasta_do_rathena>
"""

from __future__ import annotations

import argparse
from pathlib import Path

from enchant_db_common import iter_material_names, load_enchant_body


def summarize(body: list[dict]) -> list[str]:
    """Retorna uma linha por entry com alvos e quantidade de materiais."""
    lines = ['=== FAIXAS ===']
    for entry in body:
        targets = list(entry.get('TargetItems') or {})
        materials = set(iter_material_names(entry))
        lines.append(f"{entry['Id']} {len(targets)} {targets[:3]} mats: {len(materials)}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rathena_root', type=Path, help='Pasta raiz do repositório rAthena')
    args = parser.parse_args(argv)
    for line in summarize(load_enchant_body(args.rathena_root)):
        print(line)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
