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
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://bibliothecacatholica.com/'
E = html.escape
TITLE = 'The Shelf: read hosted books as real volumes · Bibliotheca Catholica'
DESC = 'Choose a book from the shelf and read it open on the page, with painted covers, turning leaves and our own hosted texts. A plain list is one tap away.'


# Books whose front matter no rule recognises: where the shelf should begin, set by hand (checked against the first blocks of each text).
# match: text of the block to start at (exact: the whole block says it); nth: which occurrence; back: how many heading blocks just above it to keep.
START = {
    'betrothed': {'match': 'That branch of the Lake of Como', 'back': 2},
    'manalive': {'match': 'Chapter I How the Great Wind', 'back': 2},
    'meynell-collected-poems-1914': {'match': 'THE SHEPHERDESS', 'exact': True, 'back': 0},
    'footsteps-at-the-lock': {'match': 'CHAPTER I', 'exact': True, 'back': 0},
    'thomas-carlyle-bookman': {'match': 'THOMAS CARLYLE', 'exact': True, 'nth': 1, 'back': 0},
}
# Texts that wait off the shelf until a better text is hosted (bad scans); reported to the proofreading thread.
HOLD = {'mirror-of-perfection', 'of-the-love-of-god'}


def clean_title(title: str) -> str:
    """The title as the shelf shows it: without '(Douay-Rheims)', which the author line already says."""
    t = re.sub(r'\s*\((?:the )?Douay[- ]Rheims[^)]*\)', '', title).strip()
    return re.sub(r'\s+', ' ', t)


def short_title(title: str) -> str:
    """A short form for running heads: the part before a subtitle, at most about 30 characters."""
    t = clean_title(title)
    m = re.match(r'(?:The )?(?:Gospel According to|Gospel of) (?:St\. |Saint )?(\w+)$', t)
    if m:
        return 'Gospel of St. ' + m.group(1)
    m = re.match(r'(?:The )?((?:First|Second|Third) )?Epistle (?:of (?:St\. |Saint )?\w+ )?to (?:the )?(\w+)$', t)
    if m:
        return (m.group(1) or '') + m.group(2)
    t = re.split(r'\s*[:;\u2014]\s*|\s+(?:as seen in|as shown in|being|with|translated|together with|and other|or,)\s+', t, maxsplit=1)[0].strip()
    if len(t) > 32:
        cut = t[:32].rsplit(' ', 1)[0].rstrip(',;:')
        t = cut + '\u2026'
    return t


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
    cf = ROOT / 'data/shelf-colours.json'
    colours = json.loads(cf.read_text(encoding='utf-8')) if cf.is_file() else {}
    lib = json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))
    out, seen = [], set()
    for w in lib['works']:
        for e in w['editions']:
            text = e.get('text') or ''
            cover = ROOT / 'assets/covers' / (e['id'] + '.webp')
            if e.get('access') != 'full-text' or not text or not (ROOT / text).is_file() or not cover.is_file():
                continue
            if w['id'] in HOLD or w['id'] in seen or (e.get('language') or 'English') != 'English':
                continue
            seen.add(w['id'])
            size = (ROOT / text).stat().st_size
            hsh = int(hashlib.sha1(w['id'].encode()).hexdigest()[:6], 16)
            out.append({
                'id': w['id'], 'ed': e['id'], 'title': clean_title(w['title']), 'short': short_title(w['title']), 'spine': spine_label(clean_title(w['title'])), 'who': w['author'],
                'cat': w.get('category', ''),
                't': round(.14 + .14 * min(1, max(0, math.log10(max(size, 1) / 20000) / 2.2)), 3),
                'h': round(1.42 + (hsh % 13) / 100, 2),
                'lc': colours.get(e['id'], 0x5e2a2c),
                **({'startAt': START[w['id']]} if w['id'] in START else {}),
            })
            break
    museum = {m['workId'] for m in json.loads((ROOT / 'data/museum-editions.json').read_text(encoding='utf-8'))['editions']}
    owner = set(json.loads((ROOT / 'data/owner-cover-art.json').read_text(encoding='utf-8'))['editions'])
    for b in out:
        b['tier'] = 'museum' if b['id'] in museum and (ROOT / 'assets/shelf/covers' / (b['id'] + '.webp')).is_file() else 'painted' if b['ed'] in owner else 'plain'
    rank = {'museum': 0, 'painted': 1, 'plain': 2}
    out.sort(key=lambda b: rank[b['tier']])  # painted books first, so the shelf opens among them
    pi = next(i for i, b in enumerate(out) if b['id'] == 'peter-1-douay-rheims')
    out.insert(8, out.pop(pi))  # First Peter sits in the middle of the museum books, painted neighbours on both sides
    share = {}
    for b in out:
        share[b['lc']] = share.get(b['lc'], 0) + 1
    for b in out:  # the generated covers share one oxblood; give those books their own cloth so the row has variety
        if share[b['lc']] > 8:
            b['lc'] = CLOTH[int(hashlib.sha1(('c' + b['id']).encode()).hexdigest()[:6], 16) % len(CLOTH)]
    return out


def museum_covers() -> None:
    """Write assets/shelf/covers/<work>.webp (640x960) for each Museum Edition that has none: a 2:3 crop of its plate,
    centred where its tall cover-art crop sits. Run once with --covers and commit the files."""
    import numpy as np
    from PIL import Image
    for m in json.loads((ROOT / 'data/museum-editions.json').read_text(encoding='utf-8'))['editions']:
        wid = m['workId']
        out = ROOT / 'assets/shelf/covers' / (wid + '.webp')
        plate, tall = ROOT / 'assets/museum' / (wid + '-plate.webp'), ROOT / 'assets/museum' / (wid + '-cover-art.webp')
        if out.is_file() or not plate.is_file():
            continue
        P = Image.open(plate).convert('RGB')
        W, H = P.size
        cx = W / 2
        if tall.is_file():  # find the tall crop inside the plate to learn where the painter's focus is
            T = Image.open(tall).convert('L')
            tw = round(H * T.width / T.height)
            if tw < W:
                Tn = np.asarray(T.resize((tw // 4, H // 4)), dtype=float)
                Pn = np.asarray(P.convert('L').resize((W // 4, H // 4)), dtype=float)
                best = min(range(0, Pn.shape[1] - Tn.shape[1] + 1), key=lambda x: np.abs(Pn[:, x:x + Tn.shape[1]] - Tn).mean())
                cx = best * 4 + tw / 2
        cw = min(W, round(H / 1.5))
        ch = round(cw * 1.5)
        x0 = int(min(max(cx - cw / 2, 0), W - cw))
        P.crop((x0, 0, x0 + cw, min(ch, H))).resize((640, 960), Image.LANCZOS).save(out, 'WEBP', quality=84)
        print('cover', wid)


def colours_file() -> None:
    """Cloth colours taken from the covers (needs Pillow, so it is run by hand with --covers and the file is committed)."""
    lib = json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))
    out = {}
    for w in lib['works']:
        for e in w['editions']:
            cover = ROOT / 'assets/covers' / (e['id'] + '.webp')
            if cover.is_file():
                out[e['id']] = cloth_colour(cover)
    (ROOT / 'data/shelf-colours.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')


def main() -> None:
    if '--covers' in sys.argv:
        museum_covers()
        colours_file()
    bk = books()
    (ROOT / 'data/shelf-books.json').write_text(json.dumps({'books': bk}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (ROOT / 'data/shelf-ids.json').write_text(json.dumps([b['id'] for b in bk], separators=(',', ':')), encoding='utf-8')  # the book pages read this to offer 'Read as a book'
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
