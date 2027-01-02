#!/usr/bin/env python3
"""The Saints page wall (December 30, 2026): paintings only, no captions. Builds small tiles in assets/saint-wall/
from the painted hero of each saint (data/saints-art.json), the More paintings rows, the home portraits, and the
three prayer-card paintings (Patrick, Michael, Basil: assets/prayer-cards/, PR 664).
Writes data/saints-wall.json (ordered list of {id, img, w, h}); run tools/build_saints.py afterwards.
The credits for every painting live on the credits page, not on the wall."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/saint-wall'
TILE_W = 520
# (saint id, source file relative to repo root, focus y 0..1 or None to use the hero's own position)
ORDER = [
 ('francis-of-assisi','assets/saint-art/francis-rubens.webp'),
 ('augustine-of-hippo','assets/saint-art/augustine-pianca.webp'),
 ('teresa-of-avila','assets/saint-wall/sources/gerard-teresa.webp'),
 ('joan-of-arc','assets/saint-wall/src/bastien-lepage-joan.webp'),
 ('michael-the-archangel','assets/prayer-cards/michael-reni.webp'),
 ('mary-magdalene','assets/saint-art/mary-magdalene-la-tour.webp'),
 ('peter-the-apostle','assets/saint-art/peter-ribera.webp'),
 ('catherine-of-siena','assets/saint-art/catherine-of-siena-batoni.webp'),
 ('jerome','assets/saint-art/jerome-ribera.webp'),
 ('patrick','assets/prayer-cards/patrick-tiepolo.webp'),
 ('sebastian','assets/saint-art/sebastian-tanzio.webp'),
 ('thomas-aquinas','assets/home-portraits/thomas-aquinas.webp'),
 ('monica','assets/saint-art/monica-tristan.webp'),
 ('ignatius-of-loyola','assets/saint-art/ignatius-rubens.webp'),
 ('paul-the-apostle','assets/saint-art/paul-the-apostle-rembrandt.webp'),
 ('basil-the-great','assets/prayer-cards/basil-herrera.webp'),
 ('anthony-of-padua','assets/saint-art/anthony-guercino.webp'),
 ('veronica','assets/saint-art/veronica-preti.webp'),
 ('john-the-baptist','assets/saint-art/john-the-baptist-stom.webp'),
 ('dominic-de-guzman','assets/saint-art/dominic-de-guzman-venetian.webp'),
 ('lucy-of-syracuse','assets/saint-art/lucy-of-syracuse-zurbaran.webp'),
 ('gregory-the-great','assets/saint-art/gregory-goya.webp'),
 ('catherine-of-alexandria','assets/saint-art/catherine-of-alexandria-cavallino.webp'),
 ('christopher','assets/saint-art/more/borgianni-christopher.webp'),
 ('joseph','assets/saint-art/joseph-reni.webp'),
 ('philip-neri','assets/saint-art/philip-neri-piazzetta.webp'),
 ('ambrose-of-milan','assets/saint-art/ambrose-of-milan-goya.webp'),
 ('cecilia','assets/saint-art/cecilia-gentileschi.webp'),
 ('genevieve','assets/saint-art/genevieve-puvis.webp'),
 ('andrew-the-apostle','assets/saint-art/andrew-the-apostle-batoni.webp'),
 ('jerome','assets/saint-art/more/collantes-jerome.webp'),
 ('john-the-baptist','assets/saint-art/more/leonardo-john-baptist.webp'),
]

# the Batoni oval sits on a flat oxblood field; the wall tile is the picture inside the oval
BOX = {'catherine-of-siena': (470, 215, 1035, 930)}

# Focal points for the 5:7 arch crop: (x, y) as fractions of the picture, where the face or centre of interest sits.
# Defaults: x 0.5, y from the saint's page position. No head, hand or halo should be cut by the curve.
FOCUS = {'michael-the-archangel': (0.40, None)}

def build():
    from PIL import Image  # only the tile builder needs Pillow; CI imports this module for html()
    art = json.load(open(ROOT / 'data/saints-art.json'))
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob('*.webp'): old.unlink()
    rows = []
    for n, (sid, rel) in enumerate(ORDER):
        src = ROOT / rel
        if not src.exists() and 'prayer-cards' in rel: src = ROOT / rel.replace('assets/prayer-cards/', 'assets/saint-wall/src/')  # before PR 664 is on main
        if not src.exists():
            sys.exit('missing ' + rel)
        im = Image.open(src).convert('RGB')
        if sid in BOX: im = im.crop(BOX[sid])
        w, h = im.size
        fx, fy = FOCUS.get(rel, FOCUS.get(sid, (0.5, None)))
        if fy is None:
            fy = 0.3
            if sid in art and art[sid]['img'] in rel and sid not in BOX:
                try: fy = float(art[sid]['pos'].split()[1].rstrip('%')) / 100
                except Exception: pass
        # crop to 5:7 (the arch), keeping the focal point inside the window
        tw = h * 5 / 7
        if tw <= w:   # wider than the arch: crop the sides around fx
            cw, ch = int(round(tw)), h
            left = int(round(min(max(fx * w - cw / 2, 0), w - cw))); top = 0
        else:         # taller than the arch: crop top and bottom around fy
            cw, ch = w, int(round(w * 7 / 5))
            left = 0; top = int(round(min(max(fy * h - ch * 0.38, 0), h - ch)))
        im = im.crop((left, top, left + cw, top + ch)).resize((TILE_W, int(round(TILE_W * 7 / 5))), Image.LANCZOS)
        name = '%02d-%s.webp' % (n + 1, sid)
        im.save(OUT / name, 'WEBP', quality=76, method=6)
        rows.append({'id': sid, 'img': name, 'w': im.size[0], 'h': im.size[1]})
    rows += standins(rows)
    (ROOT / 'data/saints-wall.json').write_text(json.dumps({'tiles': rows}, ensure_ascii=False, indent=1) + '\n')
    print(len(rows), 'tiles', sum((OUT / r['img']).stat().st_size for r in rows) // 1024, 'KB')

# Stand-in arches (AG's three designs, Micah: "go with all 3", Dec 30): saints with no painting get the site's gilt arch, always the same one.
# A cross and C rose window are shared; B palms is for martyrs only. Sources: assets/saint-wall/standins/ (cropped panels of the designs).
STAND = {'a': (232, 280, 640, 900), 'b': (250, 400, 610, 904), 'c': (230, 270, 640, 880)}
BIO = json.load(open(ROOT / 'data/saints-bio.json'))
def standin_kind(s):
    import zlib
    b = BIO.get(s['id']) or {}
    bio = ' '.join(x.get('t', '') for x in b.get('sentences', [])) + ' ' + str((s.get('status') or {}).get('evidence', ''))
    if re.search(r'\bmartyr', bio, re.I) and not re.search(r'not (a )?martyr|was not martyred', bio, re.I): return 'b'
    return 'a' if zlib.crc32(s['id'].encode()) % 2 == 0 else 'c'
def standins(rows):
    from PIL import Image
    have = {r['id'] for r in rows}
    D = json.load(open(ROOT / 'data/saints.json'))
    saints = D['saints'] if isinstance(D, dict) else D
    sd = ROOT / 'assets/saint-wall/standins'
    tiles = {}
    for k, box in STAND.items():
        im = Image.open(sd / ('arch-%s.jpg' % k)).convert('RGB').crop(box)
        w, h = im.size; ch = int(round(w * 7 / 5)); top = max(0, min(h - ch, (h - ch) // 2))
        im = im.crop((0, top, w, top + ch)).resize((TILE_W, int(round(TILE_W * 7 / 5))), Image.LANCZOS)
        nm = 'standin-%s.webp' % k; im.save(OUT / nm, 'WEBP', quality=80, method=6); tiles[k] = (nm, im.size)
    out = []
    for s in sorted(saints, key=lambda x: x['name']):
        if s['id'] in have or s.get('tier') == 3 or s.get('kind') != 'person': continue
        nm, (w, h) = tiles[standin_kind(s)]
        out.append({'id': s['id'], 'img': nm, 'w': w, 'h': h})
    return out

def html(rows, names, href, eager=4):
    """Static twin of the wall in scripts/saints.js (same markup)."""
    from html import escape as E
    out = []
    for i, r in enumerate(rows):
        out.append('<li class="sw-t"><a class="sw-arch" href="%s" aria-label="%s"><img src="/assets/saint-wall/%s" width="%d" height="%d" alt="" %s decoding="async"></a><p class="sw-n"><a href="%s" tabindex="-1" aria-hidden="true">%s</a></p></li>' % (
            E(href(r['id'])), E(names[r['id']]), r['img'], r['w'], r['h'], 'fetchpriority="high"' if i < eager else 'loading="lazy"', E(href(r['id'])), E(names[r['id']])))
    return '<div class="saint-wall-band"><ul class="saint-wall" aria-label="Paintings of the saints">' + ''.join(out) + '</ul></div>'

if __name__ == '__main__':
    build()
