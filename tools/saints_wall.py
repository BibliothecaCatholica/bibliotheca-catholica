#!/usr/bin/env python3
"""The Saints page wall (December 30, 2026): paintings only, no captions. Builds small tiles in assets/saint-wall/
from the painted hero of each saint (data/saints-art.json), the More paintings rows, the home portraits, and the
three prayer-card paintings (Patrick, Michael, Basil: assets/prayer-cards/, PR 664).
Writes data/saints-wall.json (ordered list of {id, img, w, h}); run tools/build_saints.py afterwards.
The credits for every painting live on the credits page, not on the wall."""
import json, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/saint-wall'
TILE_W = 520
# (saint id, source file relative to repo root, focus y 0..1 or None to use the hero's own position)
ORDER = [
 ('francis-of-assisi','assets/saint-art/francis-rubens.webp'),
 ('augustine-of-hippo','assets/saint-art/augustine-pianca.webp'),
 ('teresa-of-avila','assets/saint-art/teresa-ribera.webp'),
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
BOX = {'catherine-of-siena': (452, 241, 1043, 1009)}

def build():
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
        focus = 0.3
        if sid in art and art[sid]['img'] in rel and sid not in BOX:
            try: focus = float(art[sid]['pos'].split()[1].rstrip('%')) / 100
            except Exception: pass
        # keep each tile between 0.8 and 1.35 tall for its width so the wall stays calm
        ratio = min(max(h / w, 0.8), 1.35)
        ch = int(round(w * ratio))
        if ch < h:
            top = int(round((h - ch) * focus)); im = im.crop((0, top, w, top + ch))
        elif ch > h:  # very wide picture: crop the sides, keep centre
            cw = int(round(h / ratio)); left = (w - cw) // 2; im = im.crop((left, 0, left + cw, h))
        im = im.resize((TILE_W, int(round(TILE_W * im.size[1] / im.size[0]))), Image.LANCZOS)
        name = '%02d-%s.webp' % (n + 1, sid)
        im.save(OUT / name, 'WEBP', quality=74, method=6)
        rows.append({'id': sid, 'img': name, 'w': im.size[0], 'h': im.size[1]})
    (ROOT / 'data/saints-wall.json').write_text(json.dumps({'tiles': rows}, ensure_ascii=False, indent=1) + '\n')
    print(len(rows), 'tiles', sum((OUT / r['img']).stat().st_size for r in rows) // 1024, 'KB')

def html(rows, names, href, eager=4):
    """Static twin of the wall in scripts/saints.js (same markup)."""
    from html import escape as E
    out = []
    for i, r in enumerate(rows):
        out.append('<li class="sw-t"><a href="%s" aria-label="%s"><img src="/assets/saint-wall/%s" width="%d" height="%d" alt="" %s decoding="async"><span class="sw-n" aria-hidden="true">%s</span></a></li>' % (
            E(href(r['id'])), E(names[r['id']]), r['img'], r['w'], r['h'], 'fetchpriority="high"' if i < eager else 'loading="lazy"', E(names[r['id']])))
    return '<div class="saint-wall-band"><ul class="saint-wall" aria-label="Paintings of the saints">' + ''.join(out) + '</ul></div>'

if __name__ == '__main__':
    build()
