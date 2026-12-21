"""Turn Unlimited-OCR-2's raw layout output into page-bounded Markdown, and into lines for per-line engine choice.

Raw format (documented in github.com/baidu/Unlimited-OCR utils/README.md, checked November 23, 2026). The model emits no
Markdown. Each document is one string of layout blocks, one <PAGE> per input page, in order:

    <PAGE><BLOCK>title<LEVEL1>[x1,y1,x2,y2]<FORK>Chapter One
    <BLOCK>text[x1,y1,x2,y2]<FORK>body text ...
    <BLOCK>cross_table[x1,y1,x2,y2]<FORK><table>...</table><PAGE><BLOCK>append_table[...]<FORK>...

* labels: title (with <LEVELn>), text, image/figure/chart/seal, table, and cross_<t>/append_<t> for blocks continued across
  pages; <MERGE> joins same-page columns
* bounding boxes are on a 0-1000 grid of the page, (x1, y1) top left
* blank pages still carry their <PAGE> marker

This module keeps page boundaries (unlike the official converter, utils/process_unlimitedOCR2.py, which merges continued blocks
across pages for benchmark scoring): Bibliotheca Catholica checks every page against its own image, so a page's words must
stay on that page. Continued blocks are marked, not merged.
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass
from difflib import SequenceMatcher

PAGE_RE = re.compile(r'<\s*/?\s*PAGE\s*\d*\s*>', re.I)
BLOCK_RE = re.compile(
    r'<\s*BLOCK\s*>\s*(?P<label>[A-Za-z_]+)\s*'
    r'(?:<\s*/?\s*LEVEL\s*(?P<lv1>\d*)\s*[>}]?)?\s*'
    r'(?:\[\s*(?P<x1>-?\d+)\s*[,，]\s*(?P<y1>-?\d+)\s*[,，]\s*(?P<x2>-?\d+)\s*[,，]\s*(?P<y2>-?\d+)\s*\])?\s*'
    r'(?:<\s*/?\s*LEVEL\s*(?P<lv2>\d*)\s*[>}]?)?\s*'
    r'(?:<\s*FORK\s*>)?', re.I)
STRAY_RE = re.compile(r'<[|｜]/?[a-zA-Z_]+[|｜]>|<image>|<\s*/?\s*(?:BLOCK|FORK|MERGE)\s*>|<\s*/?\s*LEVEL\s*\d*\s*[>}]?', re.I)
FIGURES = {'image', 'figure', 'chart', 'seal'}
RUNNING = {'header', 'page_number'}  # running heads: a book's text drops them, so the archive.org line stays
SUPER_RE = re.compile(r'\s*\$\s*\^\s*\{\s*([^{}$]{1,6}?)\s*\}\s*\$')
HYPHENS = ('-', '\u00ac', '\u2010', '\u00ad')


@dataclass
class Block:
    page: int                 # 1-based page number in the request order
    label: str                # base label, e.g. "text", "title", "table"
    continued: str            # "", "cross" (continues on the next page), or "append" (continues the previous page)
    level: int | None         # heading level for titles
    bbox: tuple[int, int, int, int] | None  # 0-1000 grid
    content: str


def _clamp(v: int) -> int:
    return max(0, min(1000, v))


def parse(raw: str) -> list[list[Block]]:
    """Split raw output into pages of blocks. The text before the first <PAGE> is ignored (it is empty in the model's output)."""
    pages = PAGE_RE.split(raw)[1:] if PAGE_RE.search(raw) else [raw]
    out = []
    for n, seg in enumerate(pages, 1):
        blocks = []
        ms = list(BLOCK_RE.finditer(seg))
        for i, m in enumerate(ms):
            end = ms[i + 1].start() if i + 1 < len(ms) else len(seg)
            label = m.group('label').lower()
            cont = ''
            for pre in ('cross_', 'append_'):
                if label.startswith(pre):
                    cont, label = pre[:-1], label[len(pre):]
            lv = m.group('lv1') or m.group('lv2')
            box = None
            if m.group('x1') is not None:
                box = tuple(_clamp(int(m.group(k))) for k in ('x1', 'y1', 'x2', 'y2'))
            content = STRAY_RE.sub('', seg[m.end():end]).strip()
            blocks.append(Block(n, label, cont, int(lv) if lv else (1 if label == 'title' else None), box, content))
        out.append(blocks)
    return out


def to_markdown(raw: str) -> str:
    """Page-bounded Markdown: a "<!-- page N -->" comment opens each page; titles become headings; figures become image
    references named by page and box; tables stay HTML; a block continued across a page break is marked, never merged."""
    lines = []
    for n, blocks in enumerate(parse(raw), 1):
        lines.append(f'<!-- page {n} -->')
        for b in blocks:
            mark = ' <!-- continued on next page -->' if b.continued == 'cross' else ''
            if b.continued == 'append':
                lines.append('<!-- continued from previous page -->')
            if b.label == 'title':
                lines.append('#' * min(6, b.level or 1) + ' ' + ' '.join(b.content.split()) + mark)
            elif b.label in FIGURES:
                box = '_'.join(map(str, b.bbox)) if b.bbox else 'nobox'
                lines.append(f'![](page{n}_{box}.jpg){mark}')
            else:
                lines.append(b.content + mark)
            lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def page_lines(blocks: list[Block], obj_width: int, obj_height: int) -> list[dict]:
    """Lines for tools/transcribe_scan.py's per-line engine choice, in djvu coordinates (the same keys Tesseract lines carry:
    x, x2, top, y, h, text), plus `block` (which block the line came from) and `label`. The model gives boxes per block, not
    per line, and usually one unbroken paragraph per block; any text lines it does give are spread evenly down the box.
    lines_along() cuts these back into the printed lines. Tables and figures are left out: per-line choice compares running
    text. A raised footnote number, which the model writes as TeX ("$ ^{65} $"), becomes the bare number against its word."""
    out = []
    for n, b in enumerate(blocks):
        if b.bbox is None or b.label in FIGURES or b.label == 'table':
            continue
        texts = [t for t in (SUPER_RE.sub(r'\1', html.unescape(re.sub(r'<[^>]+>', ' ', l))).strip() for l in b.content.split('\n')) if t]
        if not texts:
            continue
        x1, y1, x2, y2 = b.bbox
        top, bot = y1 * obj_height / 1000, y2 * obj_height / 1000
        h = (bot - top) / len(texts)
        for i, t in enumerate(texts):
            t0 = top + i * h
            out.append({'x': int(x1 * obj_width / 1000), 'x2': int(x2 * obj_width / 1000), 'top': int(t0), 'y': int(t0 + h),
                        'h': max(1, int(h)), 'text': ' '.join(t.split()), 'block': n, 'label': b.label})
    return out


def _key(s: str) -> str:
    return ''.join(c.lower()[:1] for c in s if c.isalnum())


def _cut(lines: list[str], text: str) -> list[str]:
    """Split a block's text where the printed lines break, by aligning the letters of the two readings. A word the engine
    joined across a line-end hyphen is cut back in two, so the pieces line up with the neighbouring lines whichever engine
    each of those is taken from."""
    at = [i for i, c in enumerate(text) if c.isalnum()]  # where each letter of _key(text) stands in text
    keys = [_key(l) for l in lines]
    s_base, s_read = ''.join(keys), _key(text)
    ops = ([('equal', 0, len(s_base), 0, len(s_read))] if s_base == s_read and s_base
           else SequenceMatcher(None, s_base, s_read, autojunk=False).get_opcodes())

    def letter(p):
        for tag, i1, i2, j1, j2 in ops:
            if i1 <= p < i2:
                return j1 + (p - i1 if tag == 'equal' else round((p - i1) * (j2 - j1) / (i2 - i1)))
        return len(at)

    edges, hyphen, p = [0], [], 0
    for line, k in zip(lines[:-1], keys[:-1]):
        p += len(k)
        q = letter(p)
        cut = at[q] if q < len(at) else len(text)
        start = text.rfind(' ', 0, cut) + 1
        end = text.find(' ', cut) if ' ' in text[cut:] else len(text)
        added = False
        if not any(c.isalnum() for c in text[start:cut]):
            cut = start                                   # the next line starts a word (perhaps after a quotation mark)
        elif cut < len(text) and line.rstrip().endswith(HYPHENS):
            added = not text[:cut].endswith('-')          # inside a joined word: cut it back where the page does
        else:
            cut = start if cut - start < end - cut else end
        edges.append(max(cut, edges[-1]))
        hyphen.append(added)
    edges.append(len(text))
    pieces = [text[a:b].strip() for a, b in zip(edges, edges[1:])]
    return [s + '-' if s and i < len(hyphen) and hyphen[i] else s for i, s in enumerate(pieces)]


def lines_along(base: list[dict], read: list[dict], similar: float = 0.6) -> list[dict | None]:
    """The block readings of page_lines() (`read`) cut into the printed lines of `base`. A printed line belongs to the block
    whose box covers at least half its height; the block's words are then divided among its lines. Returns one entry per base
    line: that line with the engine's words, or None where no block covers it or the words there do not resemble the line
    (so a misplaced box can never move text from elsewhere on the page into it)."""
    whole: dict[int, dict] = {}
    for r in read:
        if r.get('label') in RUNNING:
            continue
        w = whole.setdefault(r['block'], dict(r, text=[]))
        w['top'], w['y'] = min(w['top'], r['top']), max(w['y'], r['y'])
        w['text'].append(r['text'])
    members: dict[int, list[int]] = {n: [] for n in whole}
    for i, a in enumerate(base):
        best, share = None, 0.5
        for n, w in whole.items():
            if min(a['x2'], w['x2']) <= max(a['x'], w['x']):
                continue
            s = (min(a['y'], w['y']) - max(a['top'], w['top'])) / max(1, a['y'] - a['top'])
            if s >= share:
                best, share = n, s
        if best is not None:
            members[best].append(i)
    out: list[dict | None] = [None] * len(base)
    for n, idx in members.items():
        if not idx:
            continue
        pieces = _cut([base[i]['text'] for i in idx], ' '.join(' '.join(whole[n]['text']).split()))
        for i, piece in zip(idx, pieces):
            if piece:
                ka, kb = _key(base[i]['text']), _key(piece)
                if ka == kb:
                    ok = True
                else:
                    sm = SequenceMatcher(None, ka, kb, autojunk=False)
                    ok = sm.real_quick_ratio() >= similar and sm.quick_ratio() >= similar and sm.ratio() >= similar
            else:
                ok = False
            if ok:
                out[i] = dict(base[i], text=piece)
    return out


def _owners(base: list[dict], read: list[dict]) -> list:
    """For each base line, the block whose box covers most of it, if that is more than half: a line that only reaches into
    a box stays with its neighbour (Footsteps page image 51, December 12, 2026)."""
    boxes: dict = {}
    for r in read:
        b = boxes.setdefault(r['block'], [r['x'], r['top'], r['x2'], r['y']])
        b[1], b[3] = min(b[1], r['top']), max(b[3], r['y'])
    out = []
    for a in base:
        area = max(1, (a['x2'] - a['x']) * (a['y'] - a['top']))
        best, share = None, 0.5
        for n, (x1, y1, x2, y2) in boxes.items():
            s = max(0, min(a['x2'], x2) - max(a['x'], x1)) * max(0, min(a['y'], y2) - max(a['top'], y1)) / area
            if s > share:
                best, share = n, s
        out.append(best)
    return out


def _count(lines: list[dict]) -> int:
    """Words of two or more letters or digits: the specks an OCR reads as words are not counted."""
    return sum(len(_key(w)) > 1 for line in lines for w in line['text'].split())


def blocks_missing_text(base: list[dict], read: list[dict], min_words: int = 5) -> set[int]:
    """The blocks of the engine's reading that hold text the base OCR has no line for (archive.org sometimes skips a page's
    lines, or keeps only pieces of them). Two signs, either is enough. The lines under a block's box have far fewer words
    than the block (at least 8 and a fifth fewer): pieces of lines. Or, with the two readings of the whole page aligned
    letter by letter, a run of at least `min_words` words has no counterpart, unless the base has about as many letters at
    that spot (a garbled line, not a missing one) or holds the same letters elsewhere on the page (a different reading
    order)."""
    words = [(w, r['block']) for r in read if r.get('label') not in RUNNING for w in r['text'].split()]
    if not words:
        return set()
    out = set()
    owner = _owners(base, read)
    for n in {b for _, b in words}:
        mine = [r for r in read if r['block'] == n]
        short = _count(mine) - _count([a for a, o in zip(base, owner) if o == n])
        if short >= 8 and short * 5 >= _count(mine):
            out.add(n)
    for i, j in _runs(base, [w for w, _ in words], min_words):
        out.update(b for _, b in words[i:j])
    return out


def lost_runs(chosen: list[dict], read: list[dict], min_words: int = 6) -> list[str]:
    """Report only: runs of words the engine read that the page's chosen lines have no counterpart for, whichever
    reading each line came from."""
    words = [w for r in read if r.get('label') not in RUNNING for w in r['text'].split()]
    return [' '.join(words[i:j]) for i, j in _runs(chosen, words, min_words)]


def _runs(base: list[dict], words: list[str], min_words: int):
    """(start, end) of each run of at least `min_words` of `words` with no counterpart in the base lines."""
    if not words:
        return
    page = ''.join(_key(a['text']) for a in base)
    keys = [_key(w) for w in words]
    match: list[int | None] = [None] * sum(map(len, keys))
    s_keys = ''.join(keys)
    run_ops = ([('equal', 0, len(page), 0, len(s_keys))] if page == s_keys and page
               else SequenceMatcher(None, page, s_keys, autojunk=False).get_opcodes())
    for tag, i1, i2, j1, j2 in run_ops:
        if tag == 'equal':
            match[j1:j2] = range(i1, i2)
    hits, p = [], 0
    for k in keys:
        hits.append([m for m in match[p:p + len(k)] if m is not None])
        p += len(k)
    found = [bool(k) and len(h) * 2 > len(k) for k, h in zip(keys, hits)]
    for i, k in enumerate(keys):  # a lone short word matched by chance inside a missing passage does not end it
        if found[i] and len(k) <= 3 and 0 < i < len(keys) - 1 and not found[i - 1] and not found[i + 1]:
            found[i] = False
    grams = {page[i:i + 5] for i in range(len(page) - 4)}
    i = 0
    while i < len(words):
        if found[i]:
            i += 1
            continue
        j = i
        while j < len(words) and not found[j]:
            j += 1
        key = ''.join(keys[i:j])
        before = next((hits[k][-1] for k in range(i - 1, -1, -1) if found[k]), -1)
        after = next((hits[k][0] for k in range(j, len(words)) if found[k]), len(page))
        there = max(0, after - before - 1)  # base letters between the matched words around the run
        own = [key[k:k + 5] for k in range(len(key) - 4)]
        if j - i >= min_words and own and there * 2 < len(key) and sum(g in grams for g in own) * 2 < len(own):
            yield i, j
        i = j


def take_blocks(base: list[dict], read: list[dict], blocks: set[int]) -> tuple[list[dict], list[tuple[int, list[dict]]]]:
    """Swap whole blocks of the engine's reading in for the base lines that lie mostly inside their boxes. Returns (the base lines that stay,
    inserts): each insert is (how many of the staying lines come before it, the block's lines), in page order. A block keeps
    the type size of the lines it replaces and starts a paragraph, as the engine set it. Its text is cut into lines at the
    page's own line spacing: one tall line would look set apart from the page, and be dropped as a running head."""
    if not blocks:
        return base, []
    margin = sorted(a['x'] for a in base)[len(base) // 2] if base else None
    gone: set[int] = set()
    found = []
    owner = _owners(base, read)
    steps = sorted(b['y'] - a['y'] for a, b in zip(base, base[1:]) if b['y'] > a['y'])
    for n in sorted(blocks):
        own = [r for r in read if r['block'] == n]
        top = min(r['top'] for r in own)
        under = [i for i, o in enumerate(owner) if o == n]
        gone.update(under)
        start = under[0] if under else sum((a['top'] + a['y']) / 2 < top for a in base)
        like = [base[i] for i in under] or base
        h = sorted(a['h'] for a in like)[len(like) // 2] if like else own[0]['h']
        step = steps[len(steps) // 2] if steps else h
        lines = []
        for r in own:
            words = r['text'].split()
            rows = max(1, min(len(words), round((r['y'] - r['top']) / max(1, step))))
            for k in range(rows):
                y = r['top'] + round((k + 1) * (r['y'] - r['top']) / rows)
                lines.append(dict(r, x=r['x'] if margin is None else margin, top=y - h, y=y, h=h, paraStart=k == 0,
                                  text=' '.join(words[len(words) * k // rows:len(words) * (k + 1) // rows]),
                                  engine='unlimited-ocr-only'))
        found.append((start, lines))
    stay = [a for i, a in enumerate(base) if i not in gone]
    return stay, [(sum(i not in gone for i in range(start)), lines) for start, lines in sorted(found, key=lambda f: f[0])]
