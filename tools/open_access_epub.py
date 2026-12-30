"""Extract the plain text of a publisher's open-access EPUB into a hosted TXT (rule 1: the publisher's own digital text, no OCR).

Usage: python3 tools/open_access_epub.py EPUB OUT.txt --title TITLE --header HEADER.txt [--skip FILE ...] [--verse CLASS ...]

Blocks follow the EPUB's reading order: headings and paragraphs become blank-line separated blocks; a note call
becomes "[n]" and each note keeps its number as "[n] text"; consecutive paragraphs whose class starts with a --verse prefix (and has no "ref" in it) form one block
with a line break between lines. Italics become the library's _underscore_ marks (shown as italics, never as underscores). Page-break markers, links, fonts and images are dropped; the words are never
changed. Cover pages (a file named cover*) are skipped.
"""
import argparse
import hashlib
import re
import zipfile
from urllib.parse import unquote
from lxml import etree, html

BLOCKS = {'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'blockquote', 'li'}
ITALIC_CLASSES = ('up-italic-bodytext', 'italic', 'bolditalic')
OPEN, CLOSE = '\ue000', '\ue001'  # italic start and end while the text is built


def local(el):
    return el.tag.split('}')[-1] if isinstance(el.tag, str) else ''


def text_of(el, skip_first_anchor=False):
    out = []
    state = {'ital': False, 'head': local(el) in ('h1', 'h2', 'h3', 'h4', 'h5')}

    def walk(n):
        tag = local(n)
        et = n.get('epub:type') or n.get('{http://www.idpf.org/2007/ops}type') or ''
        cls = n.get('class') or ''
        if et == 'pagebreak':
            out.append(n.tail or '')
            return
        if et == 'noteref' or 'footnote-link' in cls or 'footnote-anchor' in cls:
            out.append('[' + ''.join(n.itertext()).strip() + ']')
            out.append(n.tail or '')
            return
        if tag == 'br':
            out.append(' ')
        elif (tag in ('i', 'em') or any(c in ITALIC_CLASSES for c in cls.split())) and not state['ital'] and not state['head']:
            state['ital'] = True
            out.append(OPEN + (n.text or ''))
            for c in n:
                walk(c)
            out.append(CLOSE)
            state['ital'] = False
        else:
            out.append(n.text or '')
            for c in n:
                walk(c)
        out.append(n.tail or '')
    out.append(el.text or '')
    for c in el:
        walk(c)
    return italics(re.sub(r'[ \t\r\n\u00a0]+', ' ', ''.join(out)).strip()).strip()


def italics(t):
    """Turn the italic start and end marks into the library's _underscore_ italics. A mark pair is dropped when it would not
    read back cleanly (an empty span, or a letter touching it), so a block never shows a stray underscore; spaces move outside."""
    if OPEN not in t:
        return t
    plain = t.replace(OPEN, '').replace(CLOSE, '')
    if '_' in plain:  # an address or a name with its own underscores: leave the whole block plain
        return plain
    t = re.sub(CLOSE + OPEN, '', t)  # two italic runs that touch are one
    t = re.sub(OPEN + r'(\s*)' + CLOSE, r'\1', t)
    t = re.sub(OPEN + r'(\s+)', r'\1' + OPEN, t)
    t = re.sub(r'(\s+)' + CLOSE, CLOSE + r'\1', t)
    out, i = [], 0
    for m in re.finditer(OPEN + '([^' + OPEN + CLOSE + ']*)' + CLOSE, t):
        a, b = m.start(), m.end()
        before = t[a - 1] if a else ' '
        after = t[b] if b < len(t) else ' '
        inner = m.group(1)
        ok = inner.strip() and not before.isalnum() and not after.isalnum() and '_' not in inner
        out.append(t[i:a] + ('_' + inner + '_' if ok else inner))
        i = b
    res = (''.join(out) + t[i:]).replace(OPEN, '').replace(CLOSE, '')
    return res if clean(res) else plain


def clean(t):
    """True when the underscores pair the way the reader's italics rule (tools/auto_layout.py underscore_spans) reads them."""
    if '_' not in t:
        return True
    if '__' in t:
        return False
    marks = [m.start() for m in re.finditer('_', t)]
    if len(marks) % 2:
        return False
    for a, b in zip(marks[::2], marks[1::2]):
        before = t[a - 1] if a else ' '
        after = t[b + 1] if b + 1 < len(t) else ' '
        inner = t[a + 1:b]
        if before.isalnum() or after.isalnum() or not inner.strip() or inner[0].isspace() or inner[-1].isspace():
            return False
    return True


HEADINGS = []  # (level, text) of every sub-heading (h2 to h6), in reading order


def blocks_of(data, verse):
    root = html.fromstring(data) if not data.lstrip().startswith(b'<?xml') else etree.fromstring(data, etree.HTMLParser())
    body = root.find('.//body')
    res, run = [], []

    def flush():
        nonlocal run
        if run:
            res.append('\n'.join(run))
            run = []

    def walk(n):
        tag = local(n)
        if tag in BLOCKS:
            cls = n.get('class') or ''
            if 'Footnote-List' in cls:
                nr = n.find('.//span[@class="Footnote-Nr"]')
                num = ''.join(nr.itertext()).strip() if nr is not None else ''
                if nr is not None:
                    tail = nr.tail
                    for c in list(nr):
                        nr.remove(c)
                    nr.text = None
                    nr.tail = tail
                t = '[' + num + '] ' + text_of(n)
            else:
                t = text_of(n)
            if not t:
                return
            if tag in ('h2', 'h3', 'h4', 'h5', 'h6'):
                HEADINGS.append((int(tag[1]), t))
            if any(c.startswith(v) and 'ref' not in c for c in cls.split() for v in verse):
                run.append(t)
            else:
                flush()
                res.append(t)
            return
        for c in n:
            walk(c)
    walk(body)
    flush()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('epub'); ap.add_argument('out')
    ap.add_argument('--title', required=True)
    ap.add_argument('--header', required=True)
    ap.add_argument('--skip', nargs='*', default=[])
    ap.add_argument('--verse', nargs='*', default=[])
    ap.add_argument('--headings', help='write the sub-headings (level, text) to this JSON file')
    a = ap.parse_args()
    z = zipfile.ZipFile(a.epub)
    opf_path = re.search(r'full-path=["\']([^"\']+)["\']', z.read('META-INF/container.xml').decode()).group(1)
    base = opf_path.rsplit('/', 1)[0]
    opf = etree.fromstring(z.read(opf_path))
    ns = {'o': 'http://www.idpf.org/2007/opf'}
    manifest = {i.get('id'): i.get('href') for i in opf.find('o:manifest', ns)}
    all_blocks = []
    for ref in opf.find('o:spine', ns):
        href = unquote(manifest[ref.get('idref')])
        name = href.rsplit('/', 1)[-1]
        if name in a.skip or name.startswith('cover'):
            continue
        all_blocks += blocks_of(z.read(base + '/' + href), a.verse)
    header = open(a.header, encoding='utf-8').read().strip()
    txt = header + '\n\n*** START OF THE HOSTED TEXT: ' + a.title + ' ***\n\n' + '\n\n'.join(all_blocks) + '\n\n*** END OF THE HOSTED TEXT: ' + a.title + ' ***\n'
    open(a.out, 'w', encoding='utf-8', newline='\n').write(txt)
    if a.headings:
        import json
        open(a.headings, 'w', encoding='utf-8').write(json.dumps(HEADINGS, ensure_ascii=False, indent=0) + '\n')
    print(len(all_blocks), 'blocks', len(txt.split()), 'words', hashlib.sha256(txt.encode()).hexdigest())

if __name__ == '__main__':
    main()
