import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scan_npc_encodings import encoding_hits, scan_tree


class ScanNpcEncodingsTests(unittest.TestCase):
    def test_encoding_hits(self):
        data = (
            b'BOOSTER'
            + 'valkyrie'.encode('utf-16-le')
            + 'mega booster'.encode('utf-16-be')
        )
        self.assertIn('booster (utf-8)', encoding_hits(data, 'booster'))
        self.assertIn('booster (utf-16-be)', encoding_hits(data, 'booster'))
        self.assertIn('valkyrie (utf-16-le)', encoding_hits(data, 'valkyrie'))

    def test_scan_tree_skips_git(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'a.txt').write_bytes(b'booster')
            (root / 'b.bin').write_bytes('valkyrie'.encode('utf-16-le'))
            (root / '.git').mkdir()
            (root / '.git' / 'ignored.txt').write_bytes(b'booster')

            results = list(scan_tree(root, ['booster', 'valkyrie']))

        self.assertEqual([path for path, _ in results], ['a.txt', 'b.bin'])
        self.assertTrue(all('.git' not in path for path, _ in results))


if __name__ == '__main__':
    unittest.main()
