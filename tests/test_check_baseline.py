"""tools/check_baseline.py on small fixture sites (each rule passes clean and fails on its own breach)."""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_baseline', ROOT / 'tools/check_baseline.py')
CB = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CB)

TAG = '<script async src="https://www.googletagmanager.com/gtag/js?id=G-HFG445Y1LT"></script>'


def page(url, extra='', canonical=True, tag=TAG):
    can = f'<link rel="canonical" href="{url}">' if canonical else ''
    return f'<!doctype html><html><head>{tag}{can}</head><body>{extra}</body></html>'


class Fixture:
    def __init__(self, files):
        self.td = tempfile.TemporaryDirectory()
        self.root = Path(self.td.name)
        for rel, text in files.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding='utf-8')
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        subprocess.run(['git', 'add', '-A'], cwd=self.root, check=True)

    def problems(self):
        return CB.run(self.root)

    def close(self):
        self.td.cleanup()


def base():
    s = 'https://bibliothecacatholica.com'
    return {
        'sitemap.xml': f'<urlset><url><loc>{s}/</loc></url><url><loc>{s}/author/a/</loc></url></urlset>',
        'index.html': page(s + '/'),
        'author/a/index.html': page(s + '/author/a/'),
        'google3b007babfa8923a4.html': 'google-site-verification: google3b007babfa8923a4.html',
        'guides/epub-on-your-device/index.html': page(s + '/guides/epub-on-your-device/',
            '<a href="https://www.amazon.com/sendtokindle">Send to Kindle</a>'),
        'data/texts/pg-1.txt': 'Contributions to the Foundation are tax deductible.',
        'data/books.js': 'window.B=[{"pub":"Amazon.com"}]',
    }


class CheckBaseline(unittest.TestCase):
    def check(self, files, expect):
        f = Fixture(files)
        try:
            got = f.problems()
        finally:
            f.close()
        if expect is None:
            self.assertEqual(got, [])
        else:
            self.assertTrue(any(expect in p for p in got), got)

    def test_clean(self):
        self.check(base(), None)

    def test_sitemap_url_without_page(self):
        files = base()
        files['sitemap.xml'] = files['sitemap.xml'].replace('</urlset>', '<url><loc>https://bibliothecacatholica.com/gone/</loc></url></urlset>')
        self.check(files, 'no built page')

    def test_missing_or_wrong_canonical(self):
        files = base()
        files['author/a/index.html'] = page('https://bibliothecacatholica.com/author/a/', canonical=False)
        self.check(files, '0 canonical tags')
        files['author/a/index.html'] = page('https://bibliothecacatholica.com/author/a')
        self.check(files, 'canonical is https://bibliothecacatholica.com/author/a')

    def test_ga4_count(self):
        files = base()
        files['author/a/index.html'] = page('https://bibliothecacatholica.com/author/a/', tag=TAG + TAG)
        self.check(files, '2 G-HFG445Y1LT tags')
        files['author/a/index.html'] = page('https://bibliothecacatholica.com/author/a/', tag='')
        self.check(files, '0 G-HFG445Y1LT tags')
        files['author/a/index.html'] = page('https://bibliothecacatholica.com/author/a/', extra="gtag('config','G-ABCDEF1234')")
        self.check(files, 'other GA IDs G-ABCDEF1234')

    def test_amazon(self):
        files = base()
        files['author/a/index.html'] = page('https://bibliothecacatholica.com/author/a/', '<a href="https://www.amazon.com/dp/0000000000">buy</a>')
        self.check(files, 'amazon: author/a/index.html')
        files = base()
        files['guides/epub-on-your-device/index.html'] += '<a href="https://amzn.to/xyz">x</a>'
        self.check(files, 'amazon: guides/epub-on-your-device/index.html: https://amzn.to/xyz')

    def test_tax_deductible(self):
        files = base()
        files['support/index.html'] = page('https://bibliothecacatholica.com/support/', 'Gifts are tax-deductible.')
        self.check(files, 'tax-deductible: support/index.html')

    def test_bookshop_on_author_page(self):
        files = base()
        files['author/a/index.html'] = page('https://bibliothecacatholica.com/author/a/', '<a href="https://bookshop.org/a/130222/x">x</a>')
        self.check(files, 'bookshop: author/a/index.html')


if __name__ == '__main__':
    unittest.main()
