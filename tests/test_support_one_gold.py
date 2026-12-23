"""The support page has exactly one gold (filled) action: PayPal. Buy Me a Coffee is an outlined ghost button."""
import re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SupportOneGold(unittest.TestCase):
    def test_one_gold(self):
        js = (ROOT / 'app.js').read_text(encoding='utf-8')
        block = js[js.index('function support()'):js.index('render(h,\'support\')')]
        btns = re.findall(r'<a class="(btn[^"]*)" data-support="(paypal|bmc)"', block)
        self.assertEqual(dict((k, c) for c, k in btns).keys(), {'paypal', 'bmc'})
        gold = [k for c, k in btns if 'ghost' not in c]
        self.assertEqual(gold, ['paypal'])
        css = (ROOT / 'styles.css').read_text(encoding='utf-8')
        self.assertIn('.sup-btn.ghost', css)


if __name__ == '__main__':
    unittest.main()
