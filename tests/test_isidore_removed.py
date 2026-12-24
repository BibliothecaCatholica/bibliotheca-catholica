"""The Isidore Index was removed from the site (December 2026): no served page links it, its paths 301 to /library/ with no chains,
and the catalog bundles are no longer shipped or loaded. Hash routes are covered by tests/isidore_redirect.test.js."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r'href="(?:/#)?(?:/isidore(?:/[^"]*)?|#/isidore[^"]*|/#/isidore[^"]*)"')


def redirects():
    out = {}
    for line in (ROOT / '_redirects').read_text().splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            a, b, c = line.split()
            out[a] = (b, c)
    return out


class IsidoreRemoved(unittest.TestCase):
    def test_no_built_page_links_the_index(self):
        pages = [ROOT / 'index.html', ROOT / 'study/index.html'] + [ROOT / r.strip() for r in (ROOT / 'docs/static-pages.txt').read_text().split() if r.strip()]
        bad = []
        for p in pages:
            if p.is_file():
                m = LINK.search(p.read_text(encoding='utf-8', errors='ignore'))
                if m:
                    bad.append((p.relative_to(ROOT).as_posix(), m.group(0)))
        self.assertEqual(bad[:5], [])
        self.assertGreater(len(pages), 1000)
        self.assertFalse((ROOT / 'isidore').exists())
        self.assertNotIn('/isidore/', (ROOT / 'sitemap.xml').read_text().replace('/author/isidore', '').replace('/saints/isidore', ''))

    def test_sources_do_not_emit_index_links(self):
        for f in ['tools/templates/index.html', 'tools/templates/study/index.html', 'tools/site_copy.py', 'tools/guide_pages.py', 'tools/rights_pages.py',
                  'tools/build_static.py', 'tools/author_pages.py', 'tools/study_partner.py', 'llms.txt', 'README.md']:
            self.assertIsNone(LINK.search((ROOT / f).read_text(encoding='utf-8')), f)
            self.assertNotIn('Isidore Index](', (ROOT / f).read_text(encoding='utf-8'), f)
        for f in ['app.js'] + [p.relative_to(ROOT).as_posix() for p in (ROOT / 'scripts').glob('*.js')]:
            t = (ROOT / f).read_text(encoding='utf-8')
            self.assertNotIn('href="#/isidore', t, f)
            self.assertNotIn("href=\"/isidore/", t, f)

    def test_redirects_go_straight_to_the_reading_room(self):
        R = redirects()
        for src in ['/isidore', '/isidore/', '/isidore/book', '/isidore/book/', '/isidore/folders', '/isidore/folders/']:
            self.assertEqual(R[src], ('/library/', '301'), src)
        for src, (dst, _) in R.items():
            self.assertNotIn(dst, R, 'redirect chain: %s -> %s' % (src, dst))
            self.assertFalse(dst.startswith('/isidore'), src)

    def test_catalog_bundles_are_not_shipped_or_loaded(self):
        for f in ['data/books.js', 'data/isidore-authors.js', 'data/rights.js', 'scripts/isidore-subjects.js',
                  'data/open/isidore-index.json', 'data/open/isidore-index.csv', 'data/open/isidore-folders.json', 'data/open/isidore-folders.csv']:
            self.assertFalse((ROOT / f).exists(), f)
        tpl = (ROOT / 'tools/templates/index.html').read_text(encoding='utf-8')
        for f in ['data/isidore-matches.js', 'isidore-subjects', 'BOOKS_COUNT', 'data/books.js', 'data/rights.js']:
            self.assertNotIn(f, tpl, f)
        man = json.loads((ROOT / 'data/open/manifest.json').read_text())
        self.assertEqual(sorted(d['name'] for d in man['datasets']), ['authors', 'doctors-free-texts', 'editions', 'projects', 'rare-works'])
        self.assertIn('isidore-matches.js', (ROOT / 'tools/build_static.py').read_text())  # lazy file with a content token
        self.assertNotIn('isidore-authors', (ROOT / 'tools/build_static.py').read_text())

    def test_no_new_credit_line_was_added(self):
        # the provenance check found no edition made from an isidore.co file, so no "made from Isidore" credit exists
        for f in ['tools/credits_page.py', 'tools/site_copy.py', 'LICENSING.md']:
            self.assertNotRegex((ROOT / f).read_text(encoding='utf-8'), r'(?i)made from (the )?(St\. )?Isidore|prepared from the St\. Isidore')


if __name__ == '__main__':
    unittest.main()
