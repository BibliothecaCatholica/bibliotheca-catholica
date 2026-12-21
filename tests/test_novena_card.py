"""The Manualist Press Christmas Novena link on /reading/advent-2026/ (owner's plan, December 8 to 10, 2026): an outside link only."""
import pathlib, re, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent


import sys
sys.path.insert(0, str(ROOT / 'tools'))
import site_copy

LIVE = site_copy.season_today() <= site_copy.HOME_NOVENA_UNTIL  # retired from the static page after December 24 (December 21, 2026)


class NovenaCard(unittest.TestCase):
    def test_gone_after_its_date(self):
        page = (ROOT / 'reading/advent-2026/index.html').read_text()
        if not LIVE:
            self.assertNotIn('novena-card', page)

    def card(self):
        if not LIVE:
            self.skipTest('retired after December 24, 2026')
        page = (ROOT / 'reading/advent-2026/index.html').read_text()
        m = re.search(r'<aside class="novena-card".*?</aside>', page, re.S)
        self.assertTrue(m, 'the Advent page carries the novena card')
        self.assertLess(page.index('class="plan-foot"') if 'class="plan-foot"' in page else page.index('plan-foot'), m.start())
        self.assertLess(page.index('newsletter-box'), m.start(), 'our own newsletter sign-up comes first (owner, December 21, 2026)')
        self.assertIn('data-show-until="2026-12-24"', m.group(0))
        return m.group(0)

    def test_credit_source_and_one_plain_link(self):
        c = self.card()
        self.assertIn('Manualist Press', c)
        self.assertIn('1878', c); self.assertIn('Raccolta', c)
        self.assertIn('free daily email reminders', c)
        self.assertIn('your email goes to Manualist Press, not to us', c)
        self.assertEqual(re.findall(r'href="([^"]+)"', c), ['https://manualistpress.com/novenas/novena-christmas/'])  # no UTM, no other pages
        self.assertNotRegex(c.lower(), r'amazon|etsy|ko-fi|tax-deductible|\?utm_')
        self.assertNotRegex(c, '[–—]')

    def test_app_twin_gets_the_card(self):
        self.assertIn('novena-card', (ROOT / 'data/site-copy.js').read_text())
        self.assertIn('SITE_COPY.novena', (ROOT / 'scripts/plans.js').read_text())


if __name__ == '__main__':
    unittest.main()
