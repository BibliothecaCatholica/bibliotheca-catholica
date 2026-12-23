"""No saint shows a placeholder year of 0 (there is no year 0): unknown years are left out of the data and print as nothing."""
import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BARE_ZERO = re.compile(r'(?<![\d.,/-])0\s*(?:to|–|-)\s*\d|\b(?:born|b\.|d\.|died)\s+(?:c\.\s*)?0(?![\d.,])', re.I)


class SaintYears(unittest.TestCase):
    def test_data_has_no_zero_year(self):
        for s in json.loads((ROOT / 'data/saints.json').read_text())['saints']:
            for k in ('born', 'died'):
                if k in s and s[k] is not None:
                    self.assertTrue(s[k].get('year'), s['id'] + ': ' + k + ' year is 0 or empty')
        self.assertNotIn('"year":0,', (ROOT / 'data/saints.js').read_text())

    def test_rendered_saint_and_author_pages_show_no_bare_zero(self):
        pages = list((ROOT / 'saints').glob('*/index.html')) + list((ROOT / 'author').glob('*/index.html'))
        self.assertGreater(len(pages), 100)
        bad = []
        for p in pages:
            text = re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', p.read_text(encoding='utf-8'), flags=re.S)
            if BARE_ZERO.search(text):
                bad.append(p.parent.name)
        self.assertEqual(bad, [])

    def test_year_helpers_treat_zero_as_unknown(self):
        js = (ROOT / 'scripts/saints.js').read_text()
        self.assertIn('s.born&&s.born.year||null', js)
        self.assertIn('y>=0&&y<2', js)  # years 0 and 1 are placeholders, not dates


if __name__ == '__main__':
    unittest.main()
