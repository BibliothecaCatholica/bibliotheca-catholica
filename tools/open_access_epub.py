"""Extract the plain text of a publisher's open-access EPUB into a hosted TXT (rule 1: the publisher's own digital text, no OCR).

Usage: python3 tools/open_access_epub.py EPUB OUT.txt --title TITLE --header HEADER.txt [--skip FILE ...] [--verse CLASS ...]

Blocks follow the EPUB's reading order: headings and paragraphs become blank-line separated blocks; a note call
becomes "[n]" and each note keeps its number as "[n] text"; consecutive paragraphs whose class starts with a --verse prefix (and has no "ref" in it) form one block
with a line break between lines. Page-break markers, italics, links, fonts and images are dropped; the words are never
changed. Cover pages (a file named cover*) are skipped.
"""
import argparse
import hashlib
import re
import zipfile
from urllib.parse import unquote
from lxml import etree, html

BLOCKS = {'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'blockquote', 'li'}


def local(el):
    return el.tag.split('}')[-1] if isinstance(el.tag, str) else ''


def text_of(el, skip_first_anchor=False):
    out = []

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
        else:
            out.append(n.text or '')
            for c in n:
                walk(c)
        out.append(n.tail or '')
    out.append(el.text or '')
    for c in el:
        walk(c)
    return re.sub(r'[ \t\r\n\u00a0]+', ' ', ''.join(out)).replace('\u00a0', ' ').strip()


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
    print(len(all_blocks), 'blocks', len(txt.split()), 'words', hashlib.sha256(txt.encode()).hexdigest())

if __name__ == '__main__':
    main()
