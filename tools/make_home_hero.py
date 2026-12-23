#!/usr/bin/env python3
"""Builds the home hero pictures (assets/hero/home-james-{600,1000,1536}.webp) from a source image of Giovanni Battista
Piazzetta, The Martyrdom of Saint James (1722, San Stae, Venice; public domain, artist died 1754), and updates the sizes and
checksums in data/painted-art.json.

    python3 tools/make_home_hero.py <source image> [--preview] [--source-name "File:Name.jpg"]

--preview is for the small scan cut from the Ricci contact sheet (ricci-sheet-4-venetians.jpg, upper middle): it crops the
painting out of the sheet first and marks the record as a placeholder. Without it, the source is the full painting.
The painting is nearly square, the opening is wide: the output is a 16:10 canvas on the site's oxblood (#2a0a12) with the
painting at the right, its left side melting into the ground so the title sits on the dark side. No repainting: only crop,
scale, a gentle grade of the darks toward oxblood, and feathered edges."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
GROUND = (0x2a, 0x0a, 0x12)
SHEET_BOX = (1111, 13, 1588, 580)  # painting inside the 2700 px Ricci sheet (item 20)
SIZES = {600: 'home-james-600', 1000: 'home-james-1000', 1536: 'home-james-1536'}
RATIO = 1.6                 # canvas width / height
PAINT_H = 0.86              # painting height as a share of canvas height
PAINT_TOP = 0.13           # top of painting, share of canvas height (face stays below the header)
PAINT_RIGHT = 0.93         # right edge of painting, share of canvas width
FEATHER = (0.28, 0.10, 0.07, 0.16)  # left, top, right, bottom feather, as a share of painting size
GRADE = 0.42                # how far the darks are drawn toward oxblood (0 to 1)
WARM = (1.04, 1.0, 0.94)    # slight warm balance
QUALITY = {600: 62, 1000: 66, 1536: 70}


def build(src, preview):
    im = Image.open(src).convert('RGB')
    if preview:
        im = im.crop(SHEET_BOX)
    W = 1536; H = round(W / RATIO)
    ph = round(H * PAINT_H); pw = round(ph * im.width / im.height)
    art = im.resize((pw, ph), Image.LANCZOS)
    a = np.asarray(art).astype(np.float32) / 255
    g = np.array(GROUND, np.float32) / 255
    lum = a @ np.array([.3, .59, .11], np.float32)
    w = (1 - np.clip(lum / 0.45, 0, 1)) ** 1.5 * GRADE   # strongest in the darkest darks
    a = a * (1 - w[..., None]) + g * w[..., None]
    a = np.clip(a * np.array(WARM, np.float32), 0, 1)
    # feathered alpha
    ys, xs = np.mgrid[0:ph, 0:pw].astype(np.float32)
    def ramp(v, n):
        t = np.clip(v / max(n, 1), 0, 1); return t * t * (3 - 2 * t)
    fl, ft, fr, fb = FEATHER
    al = ramp(xs, fl * pw) * ramp(pw - 1 - xs, fr * pw) * ramp(ys, ft * ph) * ramp(ph - 1 - ys, fb * ph)
    canvas = np.tile(g, (H, W, 1))
    x0 = round(PAINT_RIGHT * W) - pw; y0 = round(PAINT_TOP * H)
    x0c = max(x0, 0)
    sl = canvas[y0:y0 + ph, x0:x0 + pw]
    canvas[y0:y0 + ph, x0:x0 + pw] = sl * (1 - al[..., None]) + a * al[..., None]
    return Image.fromarray((canvas * 255 + .5).astype(np.uint8))


def main(argv):
    preview = '--preview' in argv
    name = None
    if '--source-name' in argv:
        name = argv[argv.index('--source-name') + 1]
    args = [x for i, x in enumerate(argv) if not x.startswith('--') and (i == 0 or argv[i - 1] != '--source-name')]
    full = build(args[0], preview)
    rec = {}
    for w, stem in SIZES.items():
        im = full.resize((w, round(w / RATIO)), Image.LANCZOS)
        p = ROOT / 'assets/hero' / (stem + '.webp')
        im.save(p, 'WEBP', quality=QUALITY[w], method=6)
        data = p.read_bytes()
        rec['james-%d' % w] = {'file': 'assets/hero/%s.webp' % stem, 'width': im.width, 'height': im.height,
                               'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    jp = ROOT / 'data/painted-art.json'
    d = json.loads(jp.read_text())
    h = d['home']
    h.clear()
    h.update({
        'title': 'The Martyrdom of Saint James',
        'artist': 'Giovanni Battista Piazzetta (1682-1754)',
        'date': '1722',
        'location': 'San Stae, Venice',
        'license': 'public domain (artist died 1754)',
        'source': 'Wikimedia Commons' + (': ' + name if name else (', file name to be filled' if preview else '')),
        'credit': 'Giovanni Battista Piazzetta, The Martyrdom of Saint James, 1722. San Stae, Venice. Public domain. Photograph via Wikimedia Commons.',
        'processing': 'Cropped and set at the right of a wide canvas of the site\'s oxblood (#2a0a12), with the painting\'s left, top, and bottom edges feathered into the ground and its darkest tones drawn gently toward oxblood. No repainting; faces untouched.',
        'placeholder': bool(preview),
        'files': rec})
    jp.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    for k, v in rec.items():
        print(k, v['width'], v['height'], v['bytes'])


if __name__ == '__main__':
    main(sys.argv[1:])
