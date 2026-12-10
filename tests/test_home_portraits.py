"""The home page's arched portraits (four fixed, six in the rotation pool) (December 9, 2026): large public-domain renderings of the same artwork as the list
thumbnails, with a checksum and credit per file in data/home-portraits.json (tools/fetch_home_portraits.py)."""
import hashlib, json, pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import site_copy
try:
    from PIL import Image  # optional: CI has no Pillow; the SHA-256 already pins each file
except ImportError:
    Image = None


class HomePortraits(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((ROOT / 'data/home-portraits.json').read_text())['portraits']
        self.small = json.loads((ROOT / 'data/portraits.json').read_text())['portraits']

    def test_one_file_per_home_person_matching_its_manifest(self):
        self.assertEqual(sorted(self.m), sorted(site_copy.HOME_POOL))
        self.assertEqual(sorted(p.name for p in (ROOT / 'assets/home-portraits').iterdir()), sorted(i + '.webp' for i in self.m))
        for i, r in self.m.items():
            data = (ROOT / r['file']).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), r['sha256'], i)
            if Image:
                self.assertEqual(Image.open(ROOT / r['file']).size, (r['width'], r['height']), i)
            self.assertGreaterEqual(r['width'], 600, i)  # 3x the 200 CSS px frame; never an upscaled thumbnail
            self.assertGreaterEqual(r['original']['width'], r['width'], i)

    def test_same_artwork_and_public_domain_credit_as_the_list_portraits(self):
        for i, r in self.m.items():
            for k in ('page', 'license', 'artist'):
                self.assertEqual(r[k], self.small[i][k], i + ' ' + k)
            self.assertEqual(r['license'], 'Public domain', i)
            self.assertRegex(r['commonsLicense'], r'(?i)public domain|pd|cc0', i)

    def test_home_uses_the_large_files(self):
        home = (ROOT / 'index.html').read_text()
        for i in site_copy.HOME_PEOPLE:  # the fixed four every no-JavaScript visitor and crawler sees
            self.assertIn('/assets/home-portraits/%s.webp" width="600" height="840"' % i, home)

    def test_daily_rotation_pool(self):
        # December 9, 2026: with JavaScript four of the pool show, one step a day (homeSaints in app.js); the pool is in site-copy.js
        self.assertEqual(site_copy.HOME_POOL[:4], site_copy.HOME_PEOPLE)
        self.assertGreaterEqual(len(site_copy.HOME_POOL), 5)
        self.assertEqual(sorted(site_copy.HOME_BEGIN), sorted(site_copy.HOME_POOL))
        js = (ROOT / 'data/site-copy.js').read_text()
        pool = json.loads(js[len('window.SITE_COPY='):].rstrip(';\n'))['homePool']
        self.assertEqual(len(pool), len(site_copy.HOME_POOL))
        for i in site_copy.HOME_POOL:
            self.assertTrue(any('/assets/home-portraits/%s.webp' % i in li for li in pool), i)
        app = (ROOT / 'app.js').read_text()
        self.assertIn('function homeSaints()', app)
        self.assertIn('homeSaints();', app[app.index('function home()'):])


if __name__ == '__main__':
    unittest.main()
