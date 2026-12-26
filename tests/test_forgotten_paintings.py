"""Paintings brought to light (tools/forgotten_paintings.py): every image exists, every painting has a credit, no dashes,
and a CC BY-SA photograph names its photographer."""
import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import forgotten_paintings as fp


class Paintings(unittest.TestCase):
    def test_data_is_valid(self):
        self.assertEqual(fp.validate(), [])

    def test_every_painting_is_credited_on_the_page(self):
        page = fp.index_page()
        for p in fp.load():
            if p['layout'] != 'hero':
                self.assertIn('id="' + p['id'] + '"', page)
            self.assertIn(p['artist'], page)

    def test_cc_by_sa_photo_names_the_photographer(self):
        for p in fp.load():
            if 'BY-SA' in p['license'] or p.get('photo'):
                self.assertTrue(p['photo']['by'] and p['photo']['url'])

    def test_unconfirmed_museum_is_left_out(self):
        for p in fp.load():
            if p['id'] in ('moretto-jerome', 'seghers-josefa-nativity'):
                self.assertEqual(p['holder'], '')
        self.assertNotIn('not confirmed', fp.index_page().lower())

    def test_saint_links_point_at_real_saints(self):
        import json
        ids = {s['id'] for s in json.loads((ROOT / 'data/saints.json').read_text())['saints']}
        for p in fp.load():
            for s in p.get('saints', []):
                self.assertIn(s['id'], ids)


if __name__ == '__main__':
    unittest.main()
