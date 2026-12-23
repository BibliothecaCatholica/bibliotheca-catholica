"""Site sweep of December 22, 2026: small reader-facing fixes that should not come back."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))


class Sweep(unittest.TestCase):
    def test_contents_line_does_not_repeat_the_number(self):
        src = (ROOT / 'tools' / 'build_static.py').read_text()
        start = src.index('def toc_label(')
        ns = {}
        exec('import re\n' + src[start:src.index('\ndef ', start + 1)], ns)
        f = ns['toc_label']
        self.assertEqual(f('July 1', 'July 1'), 'July 1')
        self.assertEqual(f('1', 'Chapter 1'), 'Chapter 1')
        self.assertEqual(f('Appendix', 'Appendix'), 'Appendix')
        self.assertEqual(f('Preface', "Editor's Preface"), "Editor's Preface")
        self.assertEqual(f('II', 'The Maniac'), 'II. The Maniac')
        self.assertEqual(f('I', 'Introduction in Defence of Everything Else'), 'I. Introduction in Defence of Everything Else')

    def test_no_placeholder_birth_years_or_shop_text_in_saints_data(self):
        saints = json.loads((ROOT / 'data' / 'saints.json').read_text())['saints']
        self.assertFalse([s['id'] for s in saints if s.get('born') and s['born']['year'] == 0])
        self.assertNotIn('Storefront', (ROOT / 'data' / 'saints-days.json').read_text())

    def test_bare_guides_route_is_not_left_loading(self):
        self.assertIn("function guidePage(k){if(!k){location.replace('#/reading');return}", (ROOT / 'app.js').read_text())
        self.assertIn('/guides/ /reading/ 301', (ROOT / '_redirects').read_text())


if __name__ == '__main__':
    unittest.main()
