import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from enchant_db_common import (
    format_item_command,
    iter_entry_items,
    iter_material_names,
    parse_id_spec,
    select_entries,
)
from enchant_db_ranges import summarize
from gen_lista_itens_compacta import build_lines
from gen_lista_itens_teste import build_markdown


ENTRY = {
    'Id': 31,
    'TargetItems': {'Target_A': True},
    'Reset': {'Materials': [{'Material': 'Mat_Reset', 'Amount': 2}]},
    'Slots': [{
        'Materials': [{'Material': 'Mat_Slot', 'Amount': 3}],
        'PerfectEnchants': [{'Materials': [{'Material': 'Mat_Perfect', 'Amount': 4}]}],
        'Upgrades': [{'Materials': [{'Material': 'Mat_Upgrade', 'Amount': 5}]}],
        'Enchants': [{'Items': [{'Item': 'Result_X'}]}],
    }],
}

NAME2ID = {
    'Target_A': 100,
    'Mat_Reset': 200,
    'Mat_Slot': 201,
    'Mat_Perfect': 202,
    'Mat_Upgrade': 203,
}
NAME2NAME = {name: name for name in NAME2ID}


class EnchantDbToolsTests(unittest.TestCase):
    def test_iter_entry_items_and_material_names(self):
        self.assertEqual(
            list(iter_entry_items(ENTRY)),
            [
                ('Target_A', 1),
                ('Mat_Reset', 2),
                ('Mat_Slot', 3),
                ('Mat_Perfect', 4),
                ('Mat_Upgrade', 5),
            ],
        )
        self.assertEqual(
            list(iter_material_names(ENTRY)),
            ['Mat_Reset', 'Mat_Slot', 'Mat_Perfect', 'Mat_Upgrade'],
        )
        self.assertNotIn('Result_X', list(iter_entry_items(ENTRY)))

    def test_parse_id_spec_and_select_entries(self):
        self.assertEqual(parse_id_spec('1-3,5,5'), [1, 2, 3, 5])
        self.assertEqual(select_entries([ENTRY], [31]), [ENTRY])
        with self.assertRaises(ValueError):
            select_entries([ENTRY], [99])

    def test_format_item_command(self):
        self.assertEqual(
            format_item_command('Target_A', 1, NAME2ID, NAME2NAME),
            '@item 100 1   # Target_A',
        )
        self.assertEqual(
            format_item_command('Unknown', 2, NAME2ID, NAME2NAME),
            '?? SEM ID: Unknown (qty 2)',
        )

    def test_generators_and_summary(self):
        compact = build_lines([ENTRY], NAME2ID, NAME2NAME)
        markdown = build_markdown([ENTRY], NAME2ID, NAME2NAME)
        summary = summarize([ENTRY])

        self.assertIn('@item 100 1   # Target_A', compact)
        self.assertIn('@item 200 2   # Mat_Reset', compact)
        self.assertIn('## Entry Id 31', markdown)
        self.assertIn('**Totais selecionados (para enchantar tudo):**', markdown)
        self.assertIn('@item 203 5   # Mat_Upgrade', markdown)
        self.assertTrue(any('mats: 4' in line for line in summary))


if __name__ == '__main__':
    unittest.main()
