"""Search Console fix (December 20, 2026): every local script and stylesheet the page template loads gets a ?v= token
from its own bytes (content_tokens() in tools/build_static.py), so Google's renderer never runs a work page on an old
cached catalog. A hand token such as data/library.js?v=20261115-... is the failure this guards against."""
import hashlib, json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_static as BS  # noqa: E402

TEMPLATE = ROOT / 'tools/templates/index.html'


def token(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:10]


class ContentTokens(unittest.TestCase):
    def test_hand_token_becomes_content_token(self):
        s = '<script defer src="data/library.js?v=20261115-not-yet-available"></script>'
        self.assertEqual(BS.content_tokens(s), '<script defer src="data/library.js?v=%s"></script>' % token('data/library.js'))

    def test_stylesheets_root_files_and_missing_tokens(self):
        s = ('<link rel="stylesheet" href="styles.css?v=x"><script defer src="/app.js?v=y"></script>'
             '<script defer src="data/reading-options.js"></script>')
        out = BS.content_tokens(s)
        self.assertIn('href="styles.css?v=%s"' % token('styles.css'), out)
        self.assertIn('src="/app.js?v=%s"' % token('app.js'), out)
        self.assertIn('src="data/reading-options.js?v=%s"' % token('data/reading-options.js'), out)

    def test_other_urls_untouched(self):
        s = ('<script async src="https://www.googletagmanager.com/gtag/js?id=G-HFG445Y1LT"></script>'
             '<script defer src="data/no-such-file.js?v=1"></script><a href="/work/orthodoxy/">x</a>')
        self.assertEqual(BS.content_tokens(s), s)

    def test_every_template_asset_gets_its_own_token(self):
        out = BS.content_tokens(TEMPLATE.read_text())
        seen = 0
        for m in BS.ASSET_RE.finditer(out):
            if (ROOT / m.group(3)).is_file():
                seen += 1
                self.assertRegex(m.group(0), r'\?v=[0-9a-f]{10}"$')
                self.assertIn('?v=' + token(m.group(3)) + '"', m.group(0))
        self.assertGreater(seen, 20)
        self.assertNotRegex(out, r'data/library\.js\?v=2026')


class LazyDataTokens(unittest.TestCase):
    def test_every_lazy_file_has_a_content_token(self):
        app = (ROOT / 'app.js').read_text()
        files = set(re.findall(r"lazy\('([a-z-]+\.js)'", app))
        self.assertGreater(len(files), 6)
        lib = (ROOT / 'scripts/library.js').read_text()
        for f in ('text-pages.js', 'epubs.js'):  # loaded by needBook() in scripts/library.js, not by lazy() (January 2, 2027)
            self.assertIn("'" + f + "'", lib)
            files.add(f)
        self.assertEqual(files, set(BS.LAZY_DATA), 'LAZY_DATA in build_static.py must list every file app.js lazy-loads')
        tokens = BS.lazy_data_tokens()
        for f in files:
            self.assertEqual(tokens[f], token('data/' + f))

    def test_lazy_prefers_site_copy_token(self):
        app = (ROOT / 'app.js').read_text()
        self.assertIn("(((window.SITE_COPY||{}).dataV||{})[file]||ver", app)

    def test_site_copy_carries_data_tokens(self):
        js = (ROOT / 'data/site-copy.js').read_text()
        m = re.search(r'"dataV":(\{[^}]*\})', js)
        self.assertIsNotNone(m, 'run python3 tools/build_static.py')
        self.assertEqual(json.loads(m.group(1)), BS.lazy_data_tokens())


if __name__ == '__main__':
    unittest.main()
