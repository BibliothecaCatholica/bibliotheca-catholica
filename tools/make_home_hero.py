#!/usr/bin/env python3
"""Builds the home hero pictures (assets/hero/home-james-{600,1000}.webp) from the full-size image of Giovanni Battista
Piazzetta, The Martyrdom of Saint James (1722, San Stae, Venice; public domain, artist died 1754), and updates the sizes and
checksums in data/painted-art.json.

    python3 tools/make_home_hero.py <source image> [--source-name "File:Name.jpg"]

The files hold the painting alone (1000 px is the source's full width). The page (styles.css, "Home painting") places it at the
right, feathers its left, top, and bottom into the oxblood ground with CSS masks, and lets it run off the right edge of the page.
True colour: the scan is resized only (no curves, vibrance, warm balance, ground tint, or grain). The one retouch is a 12 px scan-mark
ring near the middle, filled from its surroundings."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GROUND = (0x2a, 0x0a, 0x12)
SIZES = {600: 'home-james-600', 1000: 'home-james-1000'}
QUALITY = {600: 74, 1000: 80}


def build(src):
    im = Image.open(src).convert('RGB')
    a = np.asarray(im).astype(np.float32) / 255
    # a small green ring (a scan mark, about 12 px wide, near the middle of the picture) is filled from its surroundings
    cy, cx, r = 596, 462, 9
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = np.hypot(yy - cy, xx - cx)
    a[d <= r] = np.median(a[(d > r + 2) & (d <= r + 6)], axis=0)
    # true colour: no curves, vibrance, warm balance, ground tint, or grain; plain resize only
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


def main(argv):
    name = None
    if '--source-name' in argv:
        name = argv[argv.index('--source-name') + 1]
    args = [x for i, x in enumerate(argv) if not x.startswith('--') and (i == 0 or argv[i - 1] != '--source-name')]
    full = build(args[0])
    rec = {}
    for w, stem in SIZES.items():
        im = full if w == full.width else full.resize((w, round(w * full.height / full.width)), Image.LANCZOS)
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
        'source': 'Wikimedia Commons' + (': ' + name if name else ''),
        'credit': 'Giovanni Battista Piazzetta, The Martyrdom of Saint James, 1722. San Stae, Venice. Public domain. Photograph via Wikimedia Commons.',
        'processing': 'Shown at the right of the opening below the header bar on the site\'s oxblood (#2a0a12). True colour: the scan is resized only, with no tone curves, vibrance, warm balance, ground tint, or grain. The only retouch is a small green scan-mark ring (about 12 px) near the middle of the picture, filled from its surroundings.',
        'placeholder': False,
        'files': rec})
    jp.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    for k, v in rec.items():
        print(k, v['width'], v['height'], v['bytes'])


if __name__ == '__main__':
    main(sys.argv[1:])
