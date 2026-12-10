#!/usr/bin/env python3
"""Typeset PDF pilot: a print edition made from a published EPUB (downloads/epub/, data/epubs.json), so the PDF carries
exactly the words of the hosted TXT (the EPUB build already proves that) and the same cover, chapters, and notices.

Not part of `npm run build` (headless Chromium is slow and PDF bytes are not byte-stable across Chromium versions).
Output goes to --out (default .pdf-build/), never into the repository tree.

  python3 tools/build_pdf.py pg-130 [--out DIR]

Layout: A5, EB Garamond (the site's own fonts from fonts/), cover page, title page, each chapter on a new page, page
numbers in the foot, the source notice and licence after the text. PDF title, author, and subject are set from the
catalogue.
"""
import argparse, html, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
CSS = """
@page{size:148mm 210mm;margin:20mm 17mm 22mm}
@page :first{margin:0}
@font-face{font-family:'EB Garamond';font-style:normal;src:url(FONTS/ebgaramond-normal-latin.woff2) format('woff2');font-weight:400 800}
@font-face{font-family:'EB Garamond';font-style:italic;src:url(FONTS/ebgaramond-italic-latin.woff2) format('woff2');font-weight:400 800}
html{font:10.5pt/1.5 'EB Garamond',Georgia,serif;color:#1d1a17}
body{margin:0}
p{margin:0 0 .6em;text-align:justify;hyphens:auto;orphans:2;widows:2}
.cover{page-break-after:always;height:210mm;width:148mm;margin:0;padding:0}
.cover img{display:block;width:148mm;height:210mm;object-fit:cover}
.titlepage{page-break-after:always;text-align:center;padding-top:55mm}
.titlepage h1{font-weight:400;font-size:25pt;line-height:1.2;margin:0 0 .5em;color:#8b1e2d}
.titlepage .by{font-variant:small-caps;letter-spacing:.08em;font-size:12pt}
.titlepage .cross{color:#b08d3c;font-size:16pt;margin:14mm 0}
.titlepage .pub{margin-top:50mm;font-size:9pt;letter-spacing:.06em}
section.chapter{page-break-before:always}
section.chapter h2{font-weight:400;font-variant:small-caps;letter-spacing:.05em;font-size:15pt;text-align:center;margin:28mm 0 10mm;color:#8b1e2d}
section.chapter h2::after{content:'';display:block;width:14mm;border-top:.6pt solid #b08d3c;margin:5mm auto 0}
.reading-title{text-align:center;font-size:17pt;margin:10mm 0 3mm}
.reading-byline,.reading-heading{text-align:center;font-variant:small-caps;letter-spacing:.06em}
.reading-chapter{display:none}
.reading-contents{white-space:pre-line;text-align:left}
.reading-verse{margin-left:1.5em}.verse-line{display:block}
.pg-line{font-size:8.5pt;margin-top:10mm;text-align:center}
section.notice,section.colophon{page-break-before:always;font-size:8.5pt}
section.notice h1,section.colophon h1{font-size:12pt;font-weight:400;text-align:center;font-variant:small-caps}
section.notice pre{white-space:pre-wrap;font:inherit}
"""


def spine(z):
    opf = z.read('OEBPS/content.opf').decode()
    ids = re.findall(r'<itemref idref="([^"]+)"', opf)
    href = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)" media-type="application/xhtml', opf))
    return [href[i] for i in ids]


def body_of(z, name):
    s = z.read('OEBPS/' + name).decode()
    return re.search(r'<body>(.*)</body>', s, re.S).group(1)


def build(edition, out_dir):
    m = json.loads((ROOT / 'data/epubs.json').read_text())['epubs'][edition]
    lib = json.loads((ROOT / 'data/library.json').read_text())
    w = next(x for x in lib['works'] if x['id'] == m['work'])
    z = zipfile.ZipFile(ROOT / m['path'])
    files = spine(z)
    import base64
    cover = base64.b64encode(z.read('OEBPS/cover.jpg')).decode()
    parts = ['<section class="cover"><img src="data:image/jpeg;base64,%s" alt=""/></section>' % cover,
             '<section class="titlepage"><h1>%s</h1><p class="by">%s</p><p class="cross">&#10013;</p>'
             '<p class="pub">Bibliotheca Catholica<br/>bibliothecacatholica.com</p></section>' % (E(w['title']), E(w['author']))]
    for f in files:
        if f in ('cover.xhtml',):
            continue
        b = body_of(z, f)
        b = re.sub(r'<section epub:type="(chapter)"', '<section class="chapter"', b)
        b = b.replace(' epub:type="frontmatter"', '').replace(' epub:type="backmatter"', '').replace(' epub:type="appendix"', '')
        parts.append(b)
    css = CSS.replace('FONTS', (ROOT / 'fonts').as_uri())
    doc = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/><title>%s</title><style>%s</style></head><body>%s</body></html>'
           % (E(w['title']), css, ''.join(parts)))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    htmlp = out_dir / (edition + '.html')
    htmlp.write_text(doc, encoding='utf-8')
    import subprocess
    pdf = out_dir / ('%s-%s.pdf' % (m['work'], edition))
    subprocess.run(['node', str(ROOT / 'tools/render_pdf.js'), str(htmlp), str(pdf)], check=True, cwd=ROOT)
    try:
        from pypdf import PdfReader, PdfWriter
        r = PdfReader(str(pdf)); wr = PdfWriter(clone_from=r)
        wr.add_metadata({'/Title': w['title'], '/Author': w['author'], '/Subject': 'Bibliotheca Catholica edition ' + edition,
                         '/Producer': 'Bibliotheca Catholica'})
        wr.write(str(pdf))
    except ImportError:
        pass
    return pdf


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('edition')
    ap.add_argument('--out', default=str(ROOT / '.pdf-build'))
    a = ap.parse_args()
    print(build(a.edition, a.out))
