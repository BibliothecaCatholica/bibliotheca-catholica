"""Build the data and the page for the 3D shelf at /shelf/.

Reads data/library.json: every work that has a hosted English text file and a painted cover gets a book on the shelf.
Writes data/shelf-books.json (one small record per book) and shelf/index.html (the shelf page, made from
assets/shelf/shelf.html with a real title, description, canonical link, and a plain list of links for readers
without script). Run by tools/build_static.py; safe to run alone: python3 tools/build_shelf.py
"""
from __future__ import annotations

import colorsys
import hashlib
import html
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://bibliothecacatholica.com/'
E = html.escape
TITLE = 'The Shelf: read hosted books as real volumes · Bibliotheca Catholica'
DESC = 'Choose a book from the shelf and read it open on the page, with painted covers, turning leaves and our own hosted texts. A plain list is one tap away.'


def spine_label(title: str) -> str:
    s = re.sub(r'^(The|A|An)\s+', '', title.strip())
    s = re.sub(r'^(Book|Books|Prophecy|Epistle|Gospel)\s+(of|to|according to)\s+(St\.?\s+|Saint\s+)?', '', s, flags=re.I) if len(s) > 22 else s
    s = re.split(r'[:;(]| and other | with ', s)[0].strip()
    return s if len(s) <= 24 else s[:23].rstrip() + '\u2026'


def cloth_colour(webp: Path) -> int:
    """An old cloth or leather colour taken from the painted cover: its average hue, kept quiet and dark."""
    from PIL import Image
    im = Image.open(webp).convert('RGB').resize((24, 36))
    px = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    r, g, b = (sum(p[i] for p in px) / len(px) / 255 for i in range(3))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    s = min(max(s * .8, .14), .34)
    l = min(max(l * .5, .15), .27)
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return (round(r * 255) << 16) | (round(g * 255) << 8) | round(b * 255)


CLOTH = (0x5e2a2c, 0x34452f, 0x4a3626, 0x3a4654, 0x5b3a34, 0x6b5a3e, 0x2f3f38, 0x4f3038, 0x6e4a2e, 0x2b2420, 0x3c4a4c, 0x41485a,
         0x4a2a30, 0x3d4a36, 0x5a4630, 0x333b4a, 0x52382c, 0x2e4040)  # quiet old cloth and leather, as on the first shelf


def books() -> list[dict]:
    lib = json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))
    out, seen = [], set()
    for w in lib['works']:
        for e in w['editions']:
            text = e.get('text') or ''
            cover = ROOT / 'assets/covers' / (e['id'] + '.webp')
            if e.get('access') != 'full-text' or not text or not (ROOT / text).is_file() or not cover.is_file():
                continue
            if w['id'] in seen or (e.get('language') or 'English') != 'English':
                continue
            seen.add(w['id'])
            size = (ROOT / text).stat().st_size
            hsh = int(hashlib.sha1(w['id'].encode()).hexdigest()[:6], 16)
            out.append({
                'id': w['id'], 'ed': e['id'], 'title': w['title'], 'spine': spine_label(w['title']), 'who': w['author'],
                'cat': w.get('category', ''),
                't': round(.14 + .14 * min(1, max(0, math.log10(max(size, 1) / 20000) / 2.2)), 3),
                'h': round(1.42 + (hsh % 13) / 100, 2),
                'lc': cloth_colour(cover),
            })
            break
    share = {}
    for b in out:
        share[b['lc']] = share.get(b['lc'], 0) + 1
    for b in out:  # the generated covers share one oxblood; give those books their own cloth so the row has variety
        if share[b['lc']] > 8:
            b['lc'] = CLOTH[int(hashlib.sha1(('c' + b['id']).encode()).hexdigest()[:6], 16) % len(CLOTH)]
    return out


def main() -> None:
    bk = books()
    (ROOT / 'data/shelf-books.json').write_text(json.dumps({'books': bk}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    tpl = (ROOT / 'assets/shelf/shelf.html').read_text(encoding='utf-8')
    sub = lambda pat, rep, s: re.sub(pat, lambda m: rep, s, count=1, flags=re.S)
    s = sub(r'<title>.*?</title>', '<title>' + E(TITLE) + '</title>', tpl)
    s = sub(r'<meta name="robots" content="noindex">', '<meta name="robots" content="index,follow"><link rel="canonical" href="' + SITE + 'shelf/">', s)
    s = sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + E(DESC) + '">', s)
    items = ''.join('<li><a href="/work/%s/">%s</a>, %s</li>' % (E(b['id']), E(b['title']), E(b['who'])) for b in bk)
    s = s.replace('</main>', '<noscript><ul class="static-list">' + items + '</ul></noscript></main>', 1)
    f = ROOT / 'shelf/index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(s, encoding='utf-8')
    print(len(bk), 'books on the shelf')


if __name__ == '__main__':
    main()
