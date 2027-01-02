#!/usr/bin/env python3
"""Typeset PDF pilot: a print edition made from a published EPUB (downloads/epub/, data/epubs.json), so the PDF carries
exactly the words of the hosted TXT (the EPUB build already proves that) and the same cover, chapters, and notices.

Not part of `npm run build` (headless Chromium is slow and PDF bytes are not byte-stable across Chromium versions).
Output goes to --out (default /tmp/bc-pdf-build): never inside the repository, where the HTML tests would scan it.

  python3 tools/build_pdf.py pg-130 [--out DIR]

Layout: A5, EB Garamond (the site's own fonts from fonts/), cover page, title page, each chapter on a new page, page
numbers in the foot (not on the cover; needs poppler's pdfunite), the source notice and licence after the text. PDF title, author, and subject are set from the
catalogue.
"""
import argparse, html, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from lang_codes import lang_code  # noqa: E402
import edition_credit as EC  # noqa: E402
E = html.escape
CSS = """
@page{size:148mm 210mm;margin:20mm 17mm 22mm}
@font-face{font-family:'EB Garamond';font-style:normal;src:url(FONTS/ebgaramond-normal-latin.woff2) format('woff2');font-weight:400 800}
@font-face{font-family:'EB Garamond';font-style:italic;src:url(FONTS/ebgaramond-italic-latin.woff2) format('woff2');font-weight:400 800}
@font-face{font-family:'Cormorant Garamond';font-style:normal;src:url(FONTS/cormorantgaramond-normal-latin.woff2) format('woff2');font-weight:300 700}
@font-face{font-family:'Cormorant Garamond';font-style:italic;src:url(FONTS/cormorantgaramond-italic-latin.woff2) format('woff2');font-weight:300 700}
html{font:10.5pt/1.5 'EB Garamond',Georgia,serif;color:#1d1a17;font-feature-settings:"locl" 0;font-language-override:normal}
body{margin:0}
p{margin:0 0 .6em;text-align:justify;hyphens:auto;orphans:2;widows:2}
.cover{height:210mm;width:148mm;margin:0;padding:0}
.cover svg{display:block;width:148mm;height:210mm}
.cover img.art{display:block;width:148mm;height:210mm;object-fit:cover}
.reading-heading.toc-head{break-before:page}
.titlepage{page-break-after:always;text-align:center;padding-top:55mm}
.titlepage p{text-align:center}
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
.reading-lines{white-space:pre-wrap;text-align:left;hyphens:manual}
em.u .us{display:none}
em.u.b{font-style:normal}
p.reading-mark{height:0;margin:0;overflow:hidden}
.reading-caps{text-align:center;font-variant:small-caps;letter-spacing:.07em;margin:5mm 0 2mm;white-space:pre-line;break-after:avoid}
.reading-break{text-align:center;letter-spacing:.35em;margin:4mm 0}
.reading-note{font-size:9pt;line-height:1.4;margin:2mm 0 2mm 2mm;text-align:left}
.reading-quote{margin-left:5mm;font-size:10.5pt}
.pn{font-weight:bold}
sup.nc{font-size:.65em;line-height:0;vertical-align:super}sup.nc.sym{font-size:inherit;vertical-align:baseline}
.pg-line{font-size:8.5pt;margin-top:10mm;text-align:center}
section.notice,section.colophon{page-break-before:always;font-size:8.5pt}
.edition-line{display:none}  /* the credit's short line is the PDF page footer (render_pdf.js), not a line under each chapter */
section.about-edition{page-break-before:always;page-break-after:always;padding-top:30mm}
section.about-edition h1{font-size:14pt;font-weight:400;text-align:center;font-variant:small-caps;letter-spacing:.05em;margin:0 0 8mm}
.edition-credit{margin:0 0 .6em;text-align:left}
.edition-cite{font-size:8.5pt;margin-top:8mm;padding-top:3mm;border-top:.6pt solid #b08d3c;overflow-wrap:anywhere}
section.notice h1,section.colophon h1{font-size:12pt;font-weight:400;text-align:center;font-variant:small-caps}
section.notice p,section.colophon p{text-align:left;overflow-wrap:anywhere}
section.notice pre{white-space:pre-wrap;font:inherit}
"""


VERSE = {'pg-1719', 'pg-1004', 'pg-1004-r2', 'pg-22403-r2', 'pg-48927', 'pg-48927-r2', 'pg-7165'}  # the five verse works tools/auto_layout.py leaves unflowed: keep the file's line breaks


def spine(z):
    opf = z.read('OEBPS/content.opf').decode()
    ids = re.findall(r'<itemref idref="([^"]+)"', opf)
    href = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)" media-type="application/xhtml', opf))
    return [href[i] for i in ids]


def body_of(z, name):
    s = z.read('OEBPS/' + name).decode()
    return re.search(r'<body>(.*)</body>', s, re.S).group(1)


def short_notice(b, text_file):
    """A Project Gutenberg edition's appendix of header and full license (about ten pages) becomes one short page: the
    1.E.1 sentence stays at the end of the text, and the full license stays unchanged in the edition's text file and at
    gutenberg.org (owner decision pending, December 11, 2026; --full-notice keeps the full appendix)."""
    m = re.search(r'This edition reproduces (Project Gutenberg eBook #\d+)', b)
    if not m or '<section class="notice"' not in b:
        return b
    new = ('<section class="notice"><h1>Source notice</h1><p>This edition reproduces %s. The Project Gutenberg License covers the '
           'source file. The file\'s complete header and the full license are kept unchanged in this edition\'s text file, '
           'https://bibliothecacatholica.com/%s, and are also at https://www.gutenberg.org/license.</p></section>' % (m.group(1), E(text_file)))
    return re.sub(r'<section class="notice".*?</section>', lambda _: new, b, flags=re.S)


def build(edition, out_dir, full_notice=False):
    m = json.loads((ROOT / 'data/epubs.json').read_text())['epubs'][edition]
    lib = json.loads((ROOT / 'data/library.json').read_text())
    w = next(x for x in lib['works'] if x['id'] == m['work'])
    ed = next(e for e in w['editions'] if e['id'] == edition)
    text_file = ed['text']
    z = zipfile.ZipFile(ROOT / m['path'])
    title = html.unescape(re.search(r'<dc:title>(.*?)</dc:title>', z.read('OEBPS/content.opf').decode('utf-8')).group(1))  # the work's title; a part of the Summa names its part
    files = spine(z)
    art = ROOT / 'assets/cover-art' / (edition + '.jpg')  # an owner-supplied cover (assets/cover-art/), when there is one
    if art.exists():
        import base64
        svg = '<img class="art" src="data:image/jpeg;base64,%s" alt=""/>' % base64.b64encode(art.read_bytes()).decode()
    else:  # the series cover's vector source: sharp at any size
        svg = (ROOT / 'assets/covers' / (edition + '.svg')).read_text(encoding='utf-8')
    parts = ['<section class="cover">' + svg + '</section>',
             '<section class="titlepage"><h1>%s</h1><p class="by">%s</p><p class="cross">&#10013;</p>'
             '<p class="pub">Bibliotheca Catholica<br/>bibliothecacatholica.com</p></section>' % (E(title), E(w['author']))]
    for f in files:
        if f in ('cover.xhtml',):
            continue
        b = body_of(z, f)
        if not full_notice:
            b = short_notice(b, text_file)
        b = re.sub(r'<section epub:type="(chapter)"', '<section class="chapter"', b)
        b = b.replace(' epub:type="frontmatter"', '').replace(' epub:type="backmatter"', '').replace(' epub:type="appendix"', '')
        b = re.sub(r'<p class="reading-heading">(\s*contents\s*)</p>', r'<p class="reading-heading toc-head">\1</p>', b, flags=re.I)
        if re.fullmatch(r'\s*(<section[^>]*>\s*</section>\s*)*', b):  # an empty front-matter section printed as a blank page
            continue
        parts.append(b)
    css = CSS.replace('FONTS', (ROOT / 'fonts').as_uri())
    if 'class="fnref"' in ''.join(parts):  # linked notes (open-access books): the link keeps the text's colour
        css += 'a.fnref,a.fnback{color:inherit;text-decoration:none}'
    if 'reading-subhead' in ''.join(parts):  # sub-headings of open-access books
        css += '.reading-subhead,.reading-subhead2,.reading-subhead3{text-indent:0;font-weight:bold;margin:5mm 0 2mm;break-after:avoid}.reading-subhead{font-size:13pt}.reading-subhead2{font-size:11.5pt}.reading-subhead3{font-style:italic;font-weight:normal}'
    if edition in VERSE:
        css += 'p{white-space:pre-line;text-align:left;hyphens:manual}'
    head = '<!DOCTYPE html><html lang="%s"><head><meta charset="utf-8"/><title>%s</title><style>%s</style></head><body>' % (lang_code(ed) or 'en', E(title), css)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    import subprocess
    pdf = out_dir / ('%s-%s.pdf' % (m['work'], edition))
    # The cover is its own one-page PDF with no page number; the rest is numbered from the title page.
    cover_css = css + '@page{margin:0}html,body{margin:0}'
    (out_dir / (edition + '-cover.html')).write_text(head.replace(css, cover_css) + parts[0] + '</body></html>', encoding='utf-8')
    (out_dir / (edition + '.html')).write_text(head + ''.join(parts[1:]) + '</body></html>', encoding='utf-8')
    subprocess.run(['node', str(ROOT / 'tools/render_pdf.js'), str(out_dir / (edition + '-cover.html')), str(out_dir / (edition + '-cover.pdf')), 'nofooter'], check=True, cwd=ROOT)
    cr = EC.credit(w, ed)  # page number, then the short credit line, in the foot of every page after the cover
    subprocess.run(['node', str(ROOT / 'tools/render_pdf.js'), str(out_dir / (edition + '.html')), str(out_dir / (edition + '-body.pdf')), '', cr['footer'] if cr else ''], check=True, cwd=ROOT)
    subprocess.run(['pdfunite', str(out_dir / (edition + '-cover.pdf')), str(out_dir / (edition + '-body.pdf')), str(pdf)], check=True)
    try:
        from pypdf import PdfReader, PdfWriter
        r = PdfReader(str(pdf)); wr = PdfWriter(clone_from=r)
        wr.add_metadata({'/Title': title, '/Author': w['author'], '/Subject': 'Bibliotheca Catholica edition ' + edition,
                         '/Producer': 'Bibliotheca Catholica'})
        wr.write(str(pdf))
    except ImportError:
        pass
    return pdf


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('edition')
    ap.add_argument('--full-notice', action='store_true', help='keep the full source header and license appendix')
    ap.add_argument('--out', default='/tmp/bc-pdf-build')
    a = ap.parse_args()
    print(build(a.edition, a.out, a.full_notice))
