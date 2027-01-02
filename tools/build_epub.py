#!/usr/bin/env python3
"""EPUBs of the hosted editions that have a structure file (tools/structure_text.py): an EPUB 3 built from the hosted
TXT and the structured-text intermediate file.

Published: `--publish` (part of `npm run build`) writes each one to
downloads/epub/<work>-<edition>.<sha256[:12]>.epub, a content-hashed name, with data/epubs.json and data/epubs.js
(path, sha256, size). The work page links it as "EPUB (this edition)". CI also builds a review copy into epub-review/
and runs EPUBCheck on both. Entries are stored uncompressed, so the bytes do not depend on the zlib version.

Fidelity:
  * Every character of the book comes from the hosted TXT (data/texts/), rendered by the same block renderer as the
    reader and chapter pages (tools/reader_formatting.py reading_block), so the scan-verified Chapter IV verse and
    emphasis are carried over and nothing else is inferred. Hard line wraps inside a paragraph render as ordinary
    XHTML whitespace; the TXT is unchanged.
  * The Project Gutenberg header and the full license (the TXT blocks before START and after END) are included
    verbatim, as the content rules require for downloaded texts.
  * Before writing, the text of each chapter document is extracted again and compared with the TXT blocks
    (whitespace-normalized): any difference fails the build. Every XHTML document must parse as XML.
  * Deterministic: fixed timestamps and order, so the same inputs give the same SHA-256.

  python3 tools/build_epub.py [--out DIR]
"""
import argparse, os, hashlib, html, io, json, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from reader_formatting import reading_block, with_auto_layout, with_structure, has_note_link  # noqa: E402
import published  # noqa: E402
import structure_text as ST  # noqa: E402
import auto_layout as AL  # noqa: E402
from notices import PG_LINE, SE_NOTICE  # noqa: E402
from lang_codes import lang_code  # noqa: E402
import edition_credit as EC  # noqa: E402

E = html.escape
STAMP = (2026, 11, 14, 0, 0, 0)
# The display layer (December 20, 2026): the reader's block kinds (caps, note, quote, break, numbered paragraphs, raised note calls),
# curled quotation marks and dashes written straight into the text, and underscore italics, as in the site's reader. Every EPUB
# changes when it is on; it has been on by default since the batched rebuild of December 20, 2026.
DISPLAY = os.environ.get('BC_EPUB_DISPLAY') != '0'  # on by default since the batched rebuild of December 20, 2026; BC_EPUB_DISPLAY=0 turns it off
DISPLAY_CSS = """em.u .us{display:none}
.reading-caps{text-align:center;font-variant:small-caps;letter-spacing:.07em;margin:1.4em 0 .6em;white-space:pre-line}
.reading-break{text-align:center;letter-spacing:.35em;margin:1.2em 0;color:#8c7344}
.reading-note{font-size:.84em;line-height:1.48;margin:.75em 0 .75em .9em;padding-left:.75em;border-left:2px solid #d4c5a9;color:#3d352e}
.reading-quote{margin-left:1.4em;font-size:.95em;line-height:1.52}
.pn{font-weight:bold}
sup.nc{font-size:.65em;line-height:0;vertical-align:super}sup.nc.sym{font-size:inherit;vertical-align:baseline}
"""
SUBHEAD_CSS = ".reading-subhead,.reading-subhead2,.reading-subhead3{text-indent:0;font-weight:bold;margin:1.6em 0 .5em;page-break-after:avoid}.reading-subhead{font-size:1.25em}.reading-subhead2{font-size:1.1em}.reading-subhead3{font-style:italic;font-weight:normal}"
NOTE_LINK_CSS = "a.fnref,a.fnback{color:inherit;text-decoration:none}a.fnback{font-variant-numeric:lining-nums}"  # only books with linked notes (open-access books)
EMBED_FONTS = os.environ.get('BC_EPUB_FONTS') != '0'
EMBED_FONT_FILES = (
    ('font-ebg-n', 'ebgaramond-normal-latin.woff2', 'EB Garamond', 'normal'),
    ('font-ebg-i', 'ebgaramond-italic-latin.woff2', 'EB Garamond', 'italic'),
    ('font-cg-n', 'cormorantgaramond-normal-latin.woff2', 'Cormorant Garamond', 'normal'),
    ('font-cg-i', 'cormorantgaramond-italic-latin.woff2', 'Cormorant Garamond', 'italic'),
)
FONT_CSS = ''.join(
    "@font-face{font-family:'%s';font-style:%s;font-weight:400 700;src:url('fonts/%s') format('woff2')}\n"
    % (fam, style, fn)
    for _, fn, fam, style in EMBED_FONT_FILES
) if EMBED_FONTS else ''
CSS = FONT_CSS + """body{font-family:'EB Garamond',Georgia,serif;line-height:1.62;margin:0 1.15em;color:#1f1a16}
h1,h2{font-family:'Cormorant Garamond','EB Garamond',Georgia,serif;font-weight:normal;text-align:center;line-height:1.25}
h1{font-size:1.95em;margin:2em 0 .45em}h2{font-size:1.35em;margin:2.6em 0 1.25em;font-variant:small-caps;letter-spacing:.05em}
h2::after{content:'';display:block;width:2.8em;border-top:1px solid #b89a56;margin:.6em auto 0}
p{margin:0 0 .92em;text-indent:0;orphans:2;widows:2}
.reading-title{text-align:center;font-size:1.65em;margin:2em 0 .35em}
.reading-byline,.reading-heading{text-align:center;font-variant:small-caps;letter-spacing:.07em;margin:1.4em 0 .6em}
.reading-chapter{display:none}
.reading-contents{white-space:pre-line}
.reading-verse{margin-left:1.5em}.verse-line{display:block}
.reading-lines{white-space:pre-wrap}
.notice p,.notice pre{font-size:.85em}.notice pre{white-space:pre-wrap;font-family:serif}
.colophon{font-size:.86em;line-height:1.55}
.cover{text-align:center;margin:0}.cover img{max-width:100%;max-height:100%}
.pg-line{font-size:.8em;margin-top:2em;color:#5a4f46}
.edition-line{font-size:.76em;font-style:italic;text-align:center;margin:3.2em 0 0;padding-top:.65em;border-top:1px solid #c9bda8;color:#5a4f46}
.about-edition{margin:1.8em 0}.about-edition h1{font-size:1.28em;font-variant:small-caps;letter-spacing:.06em;margin:1.2em 0 1em}
.exlibris-mark{text-align:center;color:#9b7a32;font-size:1.35em;margin:0 0 .35em}
.exlibris-id{text-align:center;font-size:.78em;font-variant:small-caps;letter-spacing:.1em;color:#6b5f55;margin:0 0 1.4em;padding-bottom:.7em;border-bottom:1px solid #d4c5a9}
.edition-credit{margin:0 0 .9em}.edition-cite{font-size:.82em;margin-top:1.6em;padding-top:.8em;border-top:1px solid #c9bda8}
""" + (DISPLAY_CSS if DISPLAY else '')


LANG = 'en'  # the edition's BCP-47 code, set by build()


def xhtml(title, body, lang=None, meta=None):
    lang = lang or LANG
    meta_tags = ''.join(
        '<meta name="%s" content="%s"/>' % (E(k), E(v))
        for k, v in (meta or {}).items() if v
    )
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="%s" xml:lang="%s">'
            '<head><meta charset="utf-8"/><title>%s</title>%s<link rel="stylesheet" type="text/css" href="style.css"/></head>'
            '<body>%s</body></html>\n' % (lang, lang, E(title), meta_tags, body))


def to_xml(fragment):
    """reading_block() writes HTML; make the two HTML-only spellings XML-safe (no text changes)."""
    return fragment.replace('&#x27;', '&#39;')


def keeps_lines(text, width, verse_book=False):
    """True when a block's line breaks are the book's own (verse, an address, a list, a title page): most of its lines
    end although the next line's first word would still have fitted (the short-line test of tools/auto_layout.py).
    Wrapped prose fills its lines, so it keeps flowing to the reader's screen width; one early break in a long
    paragraph (a file that starts some sentences on a new line) does not make it verse. In a verse book (a work
    tools/auto_layout.py excludes as verse, or one where it reflows under a fifth of the blocks) every block of two or
    more lines keeps them unless all its lines are full and none is indented."""
    lines = text.split('\n')
    if len(lines) < 2:
        return False
    if verse_book:
        return any(len(a.rstrip()) < width - AL.MARGIN for a in lines[:-1]) or any(l[:1].isspace() for l in lines[1:])
    short = sum(len(a.rstrip()) + 1 + len((b.split() or [''])[0]) < width - AL.MARGIN for a, b in zip(lines, lines[1:]))
    return 2 * short > len(lines) - 1


def lines_class(fragment, text, width, verse_book=False):
    """December 19, 2026: e-readers collapse a paragraph's line breaks, which ran verse together. A block that is not
    reflowed prose or scan-verified verse and keeps_lines() gets class reading-lines (white-space: pre-wrap), as the
    site's reader shows it. In a verse book the display layer's reflow mark (reading-prose) does not take the lines away, as
    keeps_lines() says for every block there (December 20, 2026). No character of the text changes."""
    head, rest = fragment.split('>', 1)
    if ('reading-prose' in head and not verse_book) or 'reading-verse' in head or 'reading-contents' in head or not keeps_lines(text, width, verse_book):
        return fragment
    head = head[:-1] + ' reading-lines"' if head.endswith('"') and ' class="' in head else head + ' class="reading-lines"'
    return head + '>' + rest


def without_screen_only(e):
    """Layout that tools/auto_layout.py marks for the screen only (screenOnly blocks, 'argument' and 'summary') is left out,
    so the published files keep the file's lines there until a batched rebuild takes it up."""
    a = e.get('autoLayout')
    if not a or not a.get('screenOnly'):
        return e
    skip = set(a['screenOnly'])
    flow = AL.ranges_of([i for lo, hi in a['reflow'] for i in range(lo, hi + 1) if i not in skip])
    kinds = {k: list(v) for k, v in a.get('kinds', {}).items() if k not in ('argument', 'summary')}
    for i, k in a.get('unflowedKinds', {}).items():
        kinds.setdefault(k, []).append([int(i), int(i)])
    return dict(e, autoLayout=dict(a, reflow=flow, kinds=kinds))


def fold_marks(s):
    """The curled quotation marks and em dashes the display layer writes (reader_formatting.typo_marks) folded back to the file's
    straight marks and double hyphen, on both sides of the text check; every other character must match exactly."""
    return s.translate({0x201c: '"', 0x201d: '"', 0x2018: "'", 0x2019: "'"}).replace('\u2014', '--')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


RELATORS = (('translator', 'trl'), ('editor', 'edt'), ('illustrator', 'ill'), ('adapter', 'adp'))


def extra_metadata(w, e):
    """Descriptive metadata from the catalogue (never from the text): the edition's contributors with MARC roles where
    the role is a plain one, the catalogue category as the subject, and the work's description."""
    out = []
    for n, c in enumerate(e.get('contributors') or []):
        out.append('<dc:contributor id="c%d">%s</dc:contributor>' % (n + 1, E(c['name'])))
        rel = next((code for word, code in RELATORS if c.get('role', '').startswith(word)), None)
        if rel:
            out.append('<meta refines="#c%d" property="role" scheme="marc:relators">%s</meta>' % (n + 1, rel))
    if w.get('category'):
        out.append('<dc:subject>' + E(w['category']) + '</dc:subject>')
    if w.get('description'):
        out.append('<dc:description>' + E(w['description']) + '</dc:description>')
    return ''.join(out)


def credit_block(cr):
    """The full credit block (the mockup's first column): paragraphs and the 'Cite as' line. Divs, not <p>, so the text check
    below, which compares every <p> of a book document with the TXT, never counts our own words as the book's."""
    return (''.join('<div class="edition-credit">' + E(x) + '</div>' for x in cr['para'])
            + '<div class="edition-cite">' + EC.cite_html(cr, E) + '</div>')


def build(work='orthodoxy', edition='pg-130-r2', out_dir=ROOT / '.epub-build'):
    lib = json.loads((ROOT / 'data/library.json').read_text())
    w = next(x for x in lib['works'] if x['id'] == work)
    e = with_structure(next(x for x in w['editions'] if x['id'] == edition))
    global LANG
    LANG = lang_code(e) or 'en'
    if DISPLAY: e = without_screen_only(with_auto_layout(e))
    S = json.loads((ROOT / ST.EDITIONS[(work, edition)]['out']).read_text())
    raw = (ROOT / e['text']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == e['sha256'] == S['txt']['sha256'], 'TXT changed since the structure was built'
    assert S['gate']['passed'], 'structure gate did not pass'
    B = ST.txt_blocks(e['text'])
    lo, hi = S['txt']['bodyStart'], S['txt']['bodyEnd']
    width = AL.wrap_width(raw.decode('utf-8-sig'))  # the file's wrap width; a verse-only file has none, so 70 at least there
    verse_book = work in AL.EXCLUDE
    if verse_book: width = max(width, 70)
    al = ROOT / 'data/auto-layout' / (edition + '.json')
    if not verse_book and al.exists():
        st = json.loads(al.read_text()).get('stats', {})
        verse_book = st.get('multiLineBlocks', 0) >= 20 and st.get('share', 1) < 0.2
    def block(i): return lines_class(to_xml(reading_block(e, B[i], i, anchor=has_note_link(e, i), direct=DISPLAY)), B[i], width, verse_book)
    tp = json.loads((ROOT / 'data/text-pages.json').read_text())['works'].get(work)
    GROUPS = {x['heading']: x['group'] for x in tp['items'] if x.get('group')} if tp else {}  # a book, part or volume a chapter opens
    TITLES = {x['heading']: x['title'] for x in tp['items']} if tp else {}  # the site's chapter titles where it has chapter pages
    pg = re.search(r'gutenberg\.org/ebooks/(\d+)', e['source'])
    cr = EC.credit(w, e)  # the credit mark (tools/edition_credit.py); None for an edition with no editionCredit
    end_line = '<div class="edition-line">' + E(cr['line']) + '</div>' if cr else ''
    canon_url = EC.work_url(work)
    prov_meta = {
        'bc:publisher': 'Bibliotheca Catholica',
        'bc:edition': edition,
        'bc:url': canon_url,
        'bc:source': e.get('source') or '',
        'bc:sha256': e['sha256'],
    }
    exlibris_head = (
        '<div class="exlibris-mark">&#10013;</div>'
        '<div class="exlibris-id">Bibliotheca Catholica &#183; Edition ' + E(edition) + '</div>'
    )

    docs = []  # (id, file, title, xhtml, blocks it carries)
    subs = {}  # file -> the anchors inside it that the contents list names under it
    group_of = {}  # file -> the book, part or volume that file opens (contents list nests the chapters under it)
    # The edition cover (design C; tools/covers.py), first in the book.
    cover = (ROOT / 'assets/covers' / (edition + '-epub.jpg')).read_bytes()  # JPEG: a core EPUB media type, unlike WebP
    docs.append(('cover', 'cover.xhtml', 'Cover', xhtml('Cover', '<section epub:type="cover" class="cover"><img src="cover.jpg" alt="Cover of '
                 + E(w['title']) + ' by ' + E(w['author']) + '"/></section>', meta=prov_meta), []))
    if cr:  # the credit's front page, right after the cover (not in the contents list)
        docs.append(('about', 'about.xhtml', 'About this edition', xhtml('About this edition',
                     '<section epub:type="frontmatter" class="about-edition">' + exlibris_head + '<h1>About this edition</h1>' + credit_block(cr) + '</section>', meta=prov_meta), []))
    first_ch = S['chapters'][0]['heading']
    moved = (S.get('presentation') or {}).get('front', [])  # step 2b: e.g. the proofreader's credit, with the notices
    front = [i for i in range(lo, first_ch) if i not in moved]
    book = S.get('title') or w['title']  # a part of a work in several books names its part (the Summa)
    docs.append(('front', 'front.xhtml', book,
                 xhtml(book, '<section epub:type="frontmatter">' + ''.join(block(i) for i in front) + '</section>', meta=prov_meta), front))
    for n, c in enumerate(S['chapters']):
        ids = c.get('before', []) + list(range(c['start'], c['end'] + 1))  # a division heading or plate printed before it
        title = c['num'] + '. ' + TITLES.get(c['heading'], c['title'])
        marks = {x['block']: x for x in c.get('anchors', [])}  # the articles of a Summa question: a contents entry each
        body = ('<section epub:type="chapter" aria-labelledby="h"><h2 id="h">' + E(title) + '</h2>'
                + ''.join(block(i).replace('<p', '<p id="%s"' % marks[i]['id'], 1) if i in marks else block(i) for i in ids) + end_line + '</section>')
        docs.append(('ch%02d' % (n + 1), 'ch%02d.xhtml' % (n + 1), title, xhtml(title, body, meta=prov_meta), ids))
        if marks: subs[docs[-1][1]] = [(x['id'], x['title']) for x in c['anchors']]
        if c['heading'] in GROUPS or c.get('group'): group_of[docs[-1][1]] = GROUPS.get(c['heading']) or c['group']
    back = list(range(S['chapters'][-1]['end'] + 1, hi + 1))
    if back:  # what follows the last chapter (Story of a Soul: the epilogue, counsels, letters, prayers, and poems)
        docs.append(('back', 'back.xhtml', 'After the last chapter', xhtml(w['title'], '<section epub:type="backmatter">'
                     + ''.join(block(i) for i in back) + '</section>', meta=prov_meta), back))
    end_notice = (PG_LINE.replace(' target="_blank" rel="noopener"', '') if pg
                  else E(SE_NOTICE) if 'standardebooks.org' in e['source'] else '')
    if end_notice:  # rule 2: the source's own notice once, at the end of the text (Gutenberg: the 1.E.1 sentence verbatim)
        did, fn, t, doc, ids = docs[-1]
        doc = doc.replace('</section></body>', '<div class="pg-line">' + end_notice + '</div></section></body>')
        docs[-1] = (did, fn, t, doc, ids)

    # The source's header and license, verbatim (content rule 2)
    head = B[:lo]
    tail = B[hi + 1:]
    label = 'Project Gutenberg eBook #' + pg.group(1) if pg else e['label']
    notice = ('<section class="notice" epub:type="appendix"><h1>Source notice and license</h1>'
              '<p>This edition reproduces ' + E(label) + '. Its header' + (', the transcriber\'s credit,' if moved else '') + ' and the full license follow exactly as in the source file.</p>'
              + ''.join('<pre>' + E(b) + '</pre>' for b in head + [B[i] for i in moved] + tail) + '</section>')
    docs.append(('notice', 'notice.xhtml', 'Source notice and license', xhtml('Source notice and license', notice), []))
    f = e.get('readerFormatting')
    colophon = ('<section class="colophon"><h1>About this edition</h1>'
                + (credit_block(cr) if cr else '')
                + '<p>' + E(w['author']) + ', <i>' + E(book) + '</i>. ' + E(e['label']) + '. Source: ' + E(e['source']) + '.</p>'
                '<p>' + E(e['rights']) + '</p>'
                '<p>Prepared by Bibliotheca Catholica from the hosted text (SHA-256 ' + e['sha256'] + '), with '
                + ('divisions from the site\'s map of the hosted text' if S['gate'].get('mode') == 'map'
                   else 'questions and articles from the site\'s index of the hosted text' if S['gate'].get('mode') == 'summa'
                   else 'chapter structure from Project Gutenberg\'s HTML for the same eBook, matched word for word with the hosted text')
                + '. No words were changed.</p>'
                + ('<p>' + E(f['note']) + ' Witness: ' + E(f['evidence']) + '.</p>' if f and f.get('sha256') == e['sha256'] else '')
                + '<p>Published by Bibliotheca Catholica, bibliothecacatholica.com.</p></section>')
    docs.append(('colophon', 'colophon.xhtml', 'About this edition', xhtml('About this edition', colophon), []))

    # Fidelity: every carried block's text, extracted from the XHTML, equals the TXT block.
    for did, fn, title, doc, ids in docs:
        root = ET.fromstring(doc.encode('utf-8'))  # well-formed XML or fail
        if ids:
            got = [norm(''.join(p.itertext())) for p in root.iter('{http://www.w3.org/1999/xhtml}p')]
            assert [fold_marks(x) for x in got] == [fold_marks(norm(B[i])) for i in ids], 'text differs in ' + fn

    items, open_group = [], False
    for did, fn, t, doc, ids in docs:
        if did == 'about':
            continue  # beside the cover, not a contents entry
        if fn in group_of:
            items.append(('</ol></li>' if open_group else '') + '<li><span>%s</span><ol>' % E(group_of[fn])); open_group = True
        elif open_group and did in ('back', 'notice', 'colophon'):
            items.append('</ol></li>'); open_group = False
        items.append('<li><a href="%s">%s</a>%s</li>' % (fn, E(t), '<ol>' + ''.join('<li><a href="%s#%s">%s</a></li>' % (fn, i, E(x)) for i, x in subs[fn]) + '</ol>' if fn in subs else ''))
    nav = '<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>' + ''.join(items) + ('</ol></li>' if open_group else '') + '</ol></nav>'
    navdoc = xhtml('Contents', nav)
    ET.fromstring(navdoc.encode('utf-8'))
    uid = 'urn:bibliotheca-catholica:%s:%s:%s' % (work, edition, e['sha256'][:12])
    opf = ('<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="' + LANG + '">'
           '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
           '<dc:identifier id="uid">' + uid + '</dc:identifier><dc:title>' + E(book) + '</dc:title>'
           '<dc:creator>' + E(w['author']) + '</dc:creator><dc:language>' + LANG + '</dc:language>'
           '<dc:source>' + E(e['source']) + '</dc:source><dc:rights>' + E(e['rights']) + '</dc:rights>'
           '<dc:relation>' + E(canon_url) + '</dc:relation>'
           '<dc:publisher>Bibliotheca Catholica</dc:publisher>' + extra_metadata(w, e) +
           '<meta property="dcterms:provenance">Bibliotheca Catholica edition ' + E(edition) + '; ' + E(canon_url) + '; SHA-256 ' + e['sha256'] + '</meta>'
           '<meta property="dcterms:modified">2026-11-14T00:00:00Z</meta></metadata><manifest>'
           '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
           '<item id="css" href="style.css" media-type="text/css"/>'
           '<item id="cover-image" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>'
           + (''.join('<item id="%s" href="fonts/%s" media-type="font/woff2"/>' % (fid, fn) for fid, fn, _, _ in EMBED_FONT_FILES) if EMBED_FONTS else '')
           + ''.join('<item id="%s" href="%s" media-type="application/xhtml+xml"/>' % (did, fn) for did, fn, t, d, i in docs)
           + '</manifest><spine>' + ''.join('<itemref idref="%s"/>' % did for did, fn, t, d, i in docs) + '</spine></package>\n')
    ET.fromstring(opf.encode('utf-8'))
    container = ('<?xml version="1.0" encoding="utf-8"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                 '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>\n')

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        def put(name, data, store=False):
            zi = zipfile.ZipInfo(name, STAMP)
            zi.compress_type = zipfile.ZIP_STORED  # stored: identical bytes whatever the zlib version (local and CI)
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)
        put('mimetype', 'application/epub+zip', store=True)  # first and uncompressed (OCF)
        put('META-INF/container.xml', container)
        put('OEBPS/content.opf', opf)
        put('OEBPS/nav.xhtml', navdoc)
        put('OEBPS/style.css', CSS + (NOTE_LINK_CSS if (e.get('autoLayout') or {}).get('fn') else '') + (SUBHEAD_CSS if 'subhead' in ((e.get('autoLayout') or {}).get('kinds') or {}) else ''))
        put('OEBPS/cover.jpg', cover, store=True)
        if EMBED_FONTS:
            for _, fn, _, _ in EMBED_FONT_FILES:
                fp = ROOT / 'fonts' / fn
                if fp.exists():
                    put('OEBPS/fonts/' + fn, fp.read_bytes(), store=True)
        for did, fn, t, doc, ids in docs:
            put('OEBPS/' + fn, doc)
    data = buf.getvalue()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / ('%s-%s.epub' % (work, edition))
    path.write_bytes(data)
    report = {'file': str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path), 'bytes': len(data),
              'sha256': hashlib.sha256(data).hexdigest(), 'documents': [fn for d, fn, t, x, i in docs],
              'chapters': len(S['chapters']), 'bookBlocks': sum(len(i) for d, f, t, x, i in docs)}
    (out_dir / ('%s-%s.json' % (work, edition))).write_text(json.dumps(report, indent=1) + '\n')
    return report


def publish():
    """Build every structured edition's EPUB into downloads/epub/ under a content-hashed name, with a manifest."""
    import shutil, tempfile
    out = ROOT / 'downloads/epub'
    out.mkdir(parents=True, exist_ok=True)
    rows, keep = {}, set()
    if os.environ.get('BC_EPUB_FROM_FILES'):
        # The live build (tools/deploy_build.sh): the EPUBs in downloads/epub/ are committed and CI rebuilds every one on each pull
        # request (git diff --exit-code), so read them back instead of building all of them again (about 3 minutes).
        # A missing file or a name whose hash does not match its bytes stops the build.
        for (work, edition) in sorted(ST.EDITIONS):
            found = sorted(out.glob('%s-%s.????????????.epub' % (work, edition)))
            if len(found) != 1:
                raise SystemExit('BC_EPUB_FROM_FILES: expected one EPUB for %s %s in downloads/epub/, found %d' % (work, edition, len(found)))
            data = found[0].read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            if found[0].name != '%s-%s.%s.epub' % (work, edition, digest[:12]):
                raise SystemExit('BC_EPUB_FROM_FILES: %s does not match its own hash' % found[0].name)
            keep.add(found[0].name)
            rows[edition] = {'work': work, 'path': 'downloads/epub/' + found[0].name, 'sha256': digest, 'size': len(data)}
            part = json.loads((ROOT / ST.EDITIONS[(work, edition)]['out']).read_text()).get('part')
            if part: rows[edition]['part'] = part
    else:
      with tempfile.TemporaryDirectory() as tmp:
        for (work, edition) in sorted(ST.EDITIONS):
            r = build(work, edition, Path(tmp))
            name = '%s-%s.%s.epub' % (work, edition, r['sha256'][:12])
            shutil.copyfile(Path(tmp) / ('%s-%s.epub' % (work, edition)), out / name)
            keep.add(name)
            rows[edition] = {'work': work, 'path': 'downloads/epub/' + name, 'sha256': r['sha256'], 'size': r['bytes']}
            part = json.loads((ROOT / ST.EDITIONS[(work, edition)]['out']).read_text()).get('part')
            if part: rows[edition]['part'] = part  # one book of a work published in several (the Summa): the site names it beside the link
      for p in out.glob('*.epub'):
        if p.name not in keep:
            p.unlink()
    # Served from R2 (files.bibliothecacatholica.com) once the manifest (data/published/) records a verified upload of these exact bytes;
    # the file in downloads/epub/ stays in git as the source copy.
    if True:
        man = published.load_manifest()
        up = {f['key']: f for it in man['items'] for f in it['files'] if f.get('upload') and f['upload'].get('verified')}
        for v in rows.values():
            key = 'epub/' + Path(v['path']).name
            if key in up and up[key]['upload']['sha256'] == v['sha256']:
                v['url'] = man['publicBase'].rstrip('/') + '/' + key
    if True:  # typeset PDFs (tools/publish_pdfs.py): linked only while they were made from this exact EPUB
        for ed, p in published.load_pdfs()['pdfs'].items():
            if ed in rows and p['epubSha256'] == rows[ed]['sha256']:
                rows[ed]['pdf'] = {'url': p['url'], 'size': p['size']}
    m = {'note': 'Generated by tools/build_epub.py --publish. EPUB 3 files of the hosted editions with a structure file; '
                 'every character of the text comes from the hosted TXT.',
         'epubs': rows}
    (ROOT / 'data/epubs.json').write_text(json.dumps(m, indent=1) + '\n')
    (ROOT / 'data/epubs.js').write_text('window.EPUBS=' + json.dumps({k: {x: v[x] for x in ('path', 'size', 'url', 'pdf', 'part') if x in v} for k, v in rows.items()}, separators=(',', ':')) + ';\n')
    return m


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(ROOT / '.epub-build'))
    ap.add_argument('--publish', action='store_true')
    a = ap.parse_args()
    if a.publish:
        m = publish()
        print('published EPUBs: ' + ', '.join('%s %d bytes' % (k, v['size']) for k, v in m['epubs'].items()))
        raise SystemExit(0)
    r = build(out_dir=Path(a.out))
    print('%s: %d bytes, sha256 %s, %d chapters, %d book blocks' % (r['file'], r['bytes'], r['sha256'], r['chapters'], r['bookBlocks']))
