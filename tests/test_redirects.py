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
        all_rules = rules()
        self.assertLessEqual(len(all_rules), 1800, f'_redirects has {len(all_rules)} active rules (cap guard: 1800 / CF Pages 2000)')
        seen = set()
        for parts in all_rules:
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

    def test_epub_redirects_json(self):
        import json
        p = ROOT / 'data' / 'epub-redirects.json'
        self.assertTrue(p.is_file(), 'data/epub-redirects.json missing')
        data = json.loads(p.read_text(encoding='utf-8'))
        self.assertIsInstance(data, dict)
        self.assertGreater(len(data), 1000)
        for src_name, dst in data.items():
            self.assertTrue(src_name.endswith('.epub'), src_name)
            self.assertTrue(dst.startswith('/downloads/epub/') and dst.endswith('.epub'), (src_name, dst))
            dst_name = dst[len('/downloads/epub/'):]
            self.assertNotIn(dst_name, data, f'multi-hop EPUB redirect: {src_name} -> {dst}')
            self.assertTrue(exists(dst), f'{dst} has no built EPUB')


if __name__ == '__main__':
    unittest.main()
