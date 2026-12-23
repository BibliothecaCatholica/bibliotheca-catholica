#!/usr/bin/env python3
"""Builds the home hero pictures (assets/hero/home-james-{600,1000}.webp) from the full-size image of Giovanni Battista
Piazzetta, The Martyrdom of Saint James (1722, San Stae, Venice; public domain, artist died 1754), and updates the sizes and
checksums in data/painted-art.json.

    python3 tools/make_home_hero.py <source image> [--source-name "File:Name.jpg"]

The files hold the painting alone (1000 px is the source's full width). The page (styles.css, "Home painting") places it at the
right, feathers its left, top, and bottom into the oxblood ground with CSS masks, and lets it run off the right edge of the page.
Grade: gentle curves only, no repainting. Midtones and highlights are lifted a little, reds and browns get a touch of vibrance,
the darkest darks are drawn slightly toward oxblood so the feathered edges meet the ground, and a very light grain is added before
encoding so the long dark gradients do not band."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GROUND = (0x2a, 0x0a, 0x12)
SIZES = {600: 'home-james-600', 1000: 'home-james-1000'}
GRADE = 0.38                # how far the darkest darks are drawn toward oxblood (0 to 1)
LIFT = 0.82                 # midtone gamma on luminance (below 1 lifts)
HIGHLIGHT = 1.12            # gain on the lightest tones
VIBRANCE = 0.20             # saturation boost, strongest where the colour is quiet
WARM = (1.03, 1.0, 0.97)    # slight warm balance
GRAIN = 1.1                 # grain, in 8-bit levels (standard deviation)
QUALITY = {600: 74, 1000: 80}


def build(src):
    im = Image.open(src).convert('RGB')
    a = np.asarray(im).astype(np.float32) / 255
    # a small green ring (a scan mark, about 12 px wide, near the middle of the picture) is filled from its surroundings
    cy, cx, r = 596, 462, 9
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = np.hypot(yy - cy, xx - cx)
    a[d <= r] = np.median(a[(d > r + 2) & (d <= r + 6)], axis=0)
    w3 = np.array([.3, .59, .11], np.float32)
    lum = a @ w3
    lum2 = np.clip(lum, 1e-4, 1) ** LIFT
    t = np.clip((lum - 0.55) / 0.45, 0, 1); lum2 = lum2 * (1 + (HIGHLIGHT - 1) * t * t * (3 - 2 * t))
    a = a * (lum2 / np.clip(lum, 1e-4, 1))[..., None]
    l = (a @ w3)[..., None]
    sat = np.clip(np.abs(a - l).max(axis=2, keepdims=True) / np.clip(a.max(axis=2, keepdims=True), 1e-3, 1), 0, 1)
    a = l + (a - l) * (1 + VIBRANCE * (1 - sat))
    a = np.clip(a * np.array(WARM, np.float32), 0, 1)
    g = np.array(GROUND, np.float32) / 255
    lum = a @ w3
    w = (1 - np.clip(lum / 0.36, 0, 1)) ** 1.4 * GRADE
    a = a * (1 - w[..., None]) + g * w[..., None]
    rng = np.random.default_rng(7)
    a = a + rng.normal(0, GRAIN / 255, a.shape[:2])[..., None] * np.array([1, .9, .9], np.float32)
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
        'processing': 'Shown at the right of the opening on the site\'s oxblood (#2a0a12), its left, top, and bottom edges feathered into the ground by the page, and running off the right edge. Gentle tone curves lift the midtones and highlights, a touch of vibrance warms the reds and browns, and the darkest tones are drawn slightly toward oxblood; a very light grain prevents banding. No repainting; faces natural.',
        'placeholder': False,
        'files': rec})
    jp.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
    for k, v in rec.items():
        print(k, v['width'], v['height'], v['bytes'])


if __name__ == '__main__':
    main(sys.argv[1:])
