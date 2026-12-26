#!/usr/bin/env python3
"""Builds the painted bands for the Rites & Liturgy pages (assets/hero/rites-meirelles-*.webp, rites-carreno-*.webp).

    python3 tools/make_rites_heroes.py <meirelles.jpg> <carreno.jpg>

Both are public-domain photographs of paintings (credits: tools/credits_page.py, tools/site_copy.py). True colour: no grade,
no tint, no mask. Meirelles: Primeira Missa no Brasil, trimmed 1% off the right and bottom (a dark scan edge). Carreno:
The Foundation of the Trinitarian Order (Louvre RF 1964 36), cropped to the altar and the priest."""
import sys
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parents[1] / 'assets/hero'
SIZES = (640, 1000, 1400, 2000)
JOBS = {'rites-meirelles': (0, 0, 0.99, 0.99), 'rites-carreno': (0.03, 0.44, 0.97, 0.88)}


def main(meirelles, carreno):
    for name, src in (('rites-meirelles', meirelles), ('rites-carreno', carreno)):
        im = Image.open(src).convert('RGB')
        w, h = im.size
        b = JOBS[name]
        im = im.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))
        for s in SIZES:
            t = im.resize((s, round(im.size[1] * s / im.size[0])), Image.LANCZOS) if im.size[0] > s else im
            t.save(OUT / f'{name}-{s}.webp', quality=80, method=6)
            print(name, s, t.size)


if __name__ == '__main__':
    main(*sys.argv[1:3])
