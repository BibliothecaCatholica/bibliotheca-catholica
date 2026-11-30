"""_redirects (Cloudflare Pages): every rule sends a path with no page of its own to a page that exists (November 29, 2026)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITEMAP = (ROOT / 'sitemap.xml').read_text()


def exists(path):
    p = path.lstrip('/')
    return (ROOT / p).is_file() or (ROOT / p.rstrip('/') / 'index.html').is_file()


def rules():
    out = []
    for line in (ROOT / '_redirects').read_text().splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            out.append(line.split())
    return out


class Redirects(unittest.TestCase):
    def test_rules(self):
        seen = set()
        for parts in rules():
            self.assertEqual(len(parts), 3, parts)
            src, dst, code = parts
            self.assertEqual(code, '301', parts)
            self.assertTrue(src.startswith('/') and dst.startswith('/'), parts)
            self.assertNotIn('*', src + dst, 'exact paths only')
            self.assertNotIn(src, seen, 'duplicate source')
            seen.add(src)
            self.assertNotEqual(dst, '/', 'never redirect a missing page to the home page')
            self.assertFalse(exists(src), f'{src} is a real page; a redirect would hide it')
            self.assertTrue(exists(dst), f'{dst} has no built page')
            self.assertNotIn(f'<loc>https://bibliothecacatholica.com{src}</loc>', SITEMAP)


if __name__ == '__main__':
    unittest.main()
