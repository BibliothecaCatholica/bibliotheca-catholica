"""The Advent novena block on the home page (owner, December 10, 2026): one quiet block, Manualist Press named, the signup
note kept, one link to their page, and a date gate so it comes down after December 24."""
import re, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

import sys
sys.path.insert(0, str(ROOT / 'tools'))
import site_copy

LIVE = site_copy.season_today() <= site_copy.HOME_NOVENA_UNTIL  # the static build drops the block after December 24 (December 21, 2026)

class HomeNovena(unittest.TestCase):
    def test_gone_after_its_date(self):
        page = (ROOT / 'index.html').read_text()
        if not LIVE:
            self.assertNotIn('home-novena', page)
            self.assertNotIn('manualistpress.com', page)

    @unittest.skipUnless(LIVE, 'retired after December 24, 2026')
    def test_home_carries_the_block_once_with_one_link(self):
        page = (ROOT / 'index.html').read_text()
        self.assertEqual(page.count('id="home-novena"'), 1)
        m = re.search(r'<section class="home-novena".*?</section>', page, re.S)
        self.assertTrue(m)
        c = m.group(0)
        self.assertIn('Manualist Press', c)
        self.assertIn('your email goes to Manualist Press, not to us', c)
        self.assertEqual(re.findall(r'href="([^"]+)"', c), ['https://manualistpress.com/novenas/novena-christmas/'])
        self.assertIn('data-until="2026-12-24"', c)
        self.assertIn('data-show-until="2026-12-24"', c)

    @unittest.skipUnless(LIVE, 'retired after December 24, 2026')
    def test_block_comes_before_the_today_line_and_hides_after_its_date(self):
        page = (ROOT / 'index.html').read_text()
        self.assertLess(page.index('id="home-novena"'), page.index('id="home-today"'))
        self.assertIn('function homeNovena', (ROOT / 'app.js').read_text())

if __name__ == '__main__':
    unittest.main()
