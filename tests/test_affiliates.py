"""Affiliate config: Bookshop.org and TAN Books disabled per owner (2027-01-01); Magisterium AI stays active; shop guards stay intact."""
import pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


class AffiliateTests(unittest.TestCase):
    def setUp(self):
        self.aff = (ROOT / 'data/affiliates.js').read_text(encoding='utf-8')
        self.app = (ROOT / 'app.js').read_text(encoding='utf-8')

    def test_bookshop_and_tan_disabled(self):
        self.assertRegex(self.aff, r"bookshopId:\s*''")
        self.assertRegex(self.aff, r"bookshopShop:\s*''")
        self.assertNotIn('lddy.no', self.aff)
        self.assertNotIn('tan:', self.aff)

    def test_shop_url_used_only_for_shop_button_and_support_line(self):
        # app.js reads it in two places: the guarded "Our Bookshop.org shop" button on the author Buy tab and the support line
        self.assertEqual(len(re.findall(r'AFF\.bookshopShop', self.app)), 5)  # auBuy more + button guard + href + discl guard, and support()'s var
        self.assertEqual(self.app.count('>Our Bookshop.org shop'), 1)
        self.assertEqual(self.app.count("esc(shop)"), 1)
        # the URL itself is never hard-coded in code, tools, or pages
        files = [ROOT / 'app.js', ROOT / 'index.html'] + list((ROOT / 'scripts').glob('*.js')) + list((ROOT / 'tools').glob('*.py'))
        for f in files:
            self.assertNotIn('bookshop.org/shop/', f.read_text(encoding='utf-8'), f.name)
        # the button sits next to the affiliate disclosure on the Buy tab
        i = self.app.index('>Our Bookshop.org shop')
        self.assertIn('discl()', self.app[i:i + 200])

    def test_shop_link_is_guarded(self):
        uses = [m.start() for m in re.finditer(r'AFF\.bookshopShop', self.app)]
        self.assertTrue(uses)
        self.assertIn("(AFF.bookshopShop?'<a class=\"btn ghost\" href=\"'+esc(AFF.bookshopShop)", self.app)
        self.assertIn("var shop=AFF.bookshopShop||''", self.app)
        self.assertIn("(shop?'<li><b>Buy books through our", self.app)
        self.assertIn("+(shop?discl():'')", self.app)

    def test_no_amazon(self):
        self.assertNotRegex(self.aff.lower(), r'amazon\.|amzn\.')


if __name__ == '__main__':
    unittest.main()
