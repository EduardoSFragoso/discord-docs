"""Utilitários compartilhados para consultar o banco de encantamentos do rAthena."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from pathlib import Path

import yaml


def load_enchant_body(rathena_root: Path) -> list[dict]:
    """Carrega a lista Body de db/re/item_enchant.yml."""
    path = rathena_root / 'db' / 're' / 'item_enchant.yml'
    with path.open(encoding='utf-8') as handle:
        data = yaml.safe_load(handle) or {}
    return data.get('Body') or []


def load_item_names(rathena_root: Path) -> tuple[dict[str, int], dict[str, str]]:
    """Retorna mapas AegisName -> ID e AegisName -> nome legível."""
    name2id: dict[str, int] = {}
    name2name: dict[str, str] = {}
    for relative in ('db/re/item_db_etc.yml', 'db/re/item_db_equip.yml'):
        path = rathena_root / relative
        with path.open(encoding='utf-8') as handle:
            data = yaml.safe_load(handle) or {}
        for item in data.get('Body') or []:
            aegis = item.get('AegisName')
            if aegis and aegis not in name2id:
                name2id[aegis] = item['Id']
                name2name[aegis] = item.get('Name', aegis)
    return name2id, name2name


def _materials(items: Iterable[dict] | None) -> Iterator[tuple[str, int]]:
    for item in items or []:
        yield item['Material'], item.get('Amount', 1)


def iter_entry_items(entry: dict, include_targets: bool = True) -> Iterator[tuple[str, int]]:
    """Itera alvos e materiais necessários de um entry de enchant.

    A lista Enchants de cada slot contém resultados possíveis, não materiais;
    por isso não é percorrida, como nos geradores originais.
    """
    if include_targets:
        for target in entry.get('TargetItems') or {}:
            yield target, 1

    reset = entry.get('Reset') or {}
    yield from _materials(reset.get('Materials'))

    for slot in entry.get('Slots') or []:
        yield from _materials(slot.get('Materials'))
        for perfect in slot.get('PerfectEnchants') or []:
            yield from _materials(perfect.get('Materials'))
        for upgrade in slot.get('Upgrades') or []:
            yield from _materials(upgrade.get('Materials'))


def iter_material_names(entry: dict) -> Iterator[str]:
    """Itera somente os nomes dos materiais, sem os alvos do entry."""
    for name, _ in iter_entry_items(entry, include_targets=False):
        yield name


def parse_id_spec(spec: str) -> list[int]:
    """Converte IDs e faixas como '1-5,26-30,31' em uma lista única."""
    ids: list[int] = []
    for part in spec.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            start_text, end_text = part.split('-', 1)
            start, end = int(start_text), int(end_text)
            if end < start:
                raise ValueError(f'Faixa inválida: {part}')
            ids.extend(range(start, end + 1))
        else:
            ids.append(int(part))
    if not ids:
        raise ValueError('Nenhum ID informado')
    return list(dict.fromkeys(ids))


def select_entries(body: list[dict], ids: list[int] | None) -> list[dict]:
    """Seleciona entries por ID; None seleciona todos, preservando a ordem."""
    if ids is None:
        return body
    by_id = {entry['Id']: entry for entry in body}
    missing = [item_id for item_id in ids if item_id not in by_id]
    if missing:
        raise ValueError(f'IDs ausentes no item_enchant.yml: {missing}')
    return [by_id[item_id] for item_id in ids]


def format_item_command(name: str, quantity: int, name2id: dict[str, int],
                        name2name: dict[str, str]) -> str:
    """Formata uma linha @item ou marca um nome sem ID no banco."""
    item_id = name2id.get(name)
    if item_id is None:
        return f'?? SEM ID: {name} (qty {quantity})'
    return f'@item {item_id} {quantity}   # {name2name.get(name, name)}'
