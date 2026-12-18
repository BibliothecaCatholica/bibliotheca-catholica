#!/usr/bin/env python3
"""Put back the printed headings that the archive.org-line build dropped, using only text that Unlimited-OCR-2 (the local
model) read as a title block on the page. Nothing is typed by hand. Usage:
  restore_headings.py TEXT.txt UOCR_DIR FIRST_LEAF LAST_LEAF OUT.txt REPORT.json
UOCR_DIR holds NNNN-s1.txt page reads (1-based file number = leaf + 1). For every title / title1 / title2 / section_header block
in the leaf range, the heading is inserted as its own paragraph before the paragraph that starts with the first words of the
next text block on that page (or after the previous block when the heading ends the page). Headings equal to a running head,
and headings already present right before their anchor, are skipped. Anything that cannot be anchored goes in the report."""
import sys, re, json, glob, os, unicodedata
BLK = re.compile(r'<BLOCK>(\w+)(?:<LEVEL(\d)>)?\[[\d, ]+\]<FORK>(.*?)(?=<BLOCK>|\Z)', re.S)
def norm(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    return re.findall(r'[a-z0-9]+', s.lower().replace('æ', 'ae').replace('œ', 'oe'))
def main(text_p, d, a, b, out_p, rep_p):
    text = open(text_p, encoding='utf8').read()
    paras = text.split('\n\n')
    heads = []   # (leaf, heading, anchor words, where)
    running = set()
    pages = {}
    for f in sorted(glob.glob(os.path.join(d, '*-s1.txt'))):
        leaf = int(os.path.basename(f)[:4]) - 1
        if not a <= leaf <= b: continue
        pages[leaf] = [(m.group(1), m.group(3).strip()) for m in BLK.finditer(open(f, encoding='utf8', errors='replace').read())]
        for k, t in pages[leaf]:
            if k == 'header': running.add(' '.join(norm(t)))
    from collections import Counter
    def clean(t): return re.sub(r'\$\^\{[^}]*\}\$|[\u00b9\u00b2\u00b3*]', '', re.sub(r'\s+', ' ', t)).lstrip('.,;: ').strip()
    seen = Counter()
    for blocks in pages.values():
        for k in {' '.join(norm(clean(t))) for kk, t in blocks if kk in ('title', 'section_header')}: seen[k] += 1
    tops = set()
    for blocks in pages.values():
        first = next(((kk, t) for kk, t in blocks if kk not in ('page_number', 'image') and norm(t)), None)
        if first: tops.add(first)
    def is_head(k, t):
        if k not in ('title', 'section_header'): return False
        h = ' '.join(norm(clean(t)))
        if os.environ.get('DROPTOP') and (k, t) in tops and not h.startswith(('chapter', 'book', 'part', 'the first book', 'the second book', 'the third book', 'the fourth book')): return False
        if not h or h in running or re.fullmatch(r'[\d\sivxlcdm.]*', h): return False
        return seen[h] < 3 or h.startswith(('chapter', 'book', 'part'))
    groups = []   # (leaf, [headings], words of following text block, words of preceding text block)
    for leaf, blocks in sorted(pages.items()):
        i = 0
        while i < len(blocks):
            if not is_head(*blocks[i]): i += 1; continue
            g = []
            while i < len(blocks) and is_head(*blocks[i]): g.append(clean(blocks[i][1])); i += 1
            def body(seq): return [norm(x) for kk, x in seq if kk in ('text', 'list') and len(norm(x)) >= 6]
            nxt = body(blocks[i:])
            if not nxt and leaf + 1 in pages: nxt = body(pages[leaf + 1])
            groups.append((leaf, g, nxt[0] if nxt else None))
    stream = []   # (word, paragraph, index of word in paragraph)
    for j, p in enumerate(paras):
        for n, w in enumerate(norm(p)): stream.append((w, j, n))
    grams = {}
    for i in range(len(stream) - 4):
        grams.setdefault(tuple(x[0] for x in stream[i:i + 5]), []).append(i)
    report = {'inserted': [], 'present': [], 'unanchored': []}
    cuts = {}   # (paragraph, word index) -> [headings]
    cursor = 0
    for leaf, g, nxt in groups:
        hit = None
        if nxt:
            for off in range(0, min(len(nxt) - 4, 25)):
                c = [i for i in grams.get(tuple(nxt[off:off + 5]), []) if cursor - 50 <= i < cursor + 40000]
                if c: hit = max(0, min(c) - off); break
        if hit is None:
            report['unanchored'] += [{'leaf': leaf, 'heading': h} for h in g]; continue
        _, j, n = stream[hit]
        if n < 6: n = 0
        near = [' '.join(norm(paras[x])) for x in range(max(0, j - 4), j + (1 if n else 0)) if len(norm(paras[x])) < 30]
        for h in g:
            hn = ' '.join(norm(h))
            if any(hn in x for x in near): report['present'].append({'leaf': leaf, 'heading': h})
            else:
                cuts.setdefault((j, n), []).append(h)
                report['inserted'].append({'leaf': leaf, 'heading': h, 'before': ' '.join(x[0] for x in stream[hit:hit + 8])})
        cursor = hit
    def split(p, n):
        ms = [m for m in re.finditer(r'\S+', p)]
        count = 0
        for m in ms:
            if count >= n: return p[:m.start()].rstrip(), p[m.start():]
            count += len(norm(m.group()))
        return p, ''
    outp = []
    for j, p in enumerate(paras):
        rest, done = p, 0
        for n, hs in sorted((n, h) for (x, n), h in cuts.items() if x == j):
            if n:
                head, rest = split(rest, n - done); outp.append(head); done = n
            outp += hs
        if rest: outp.append(rest)
    open(out_p, 'w', encoding='utf8').write('\n\n'.join(outp))
    report['counts'] = {k: len(v) for k, v in report.items() if isinstance(v, list)}
    json.dump(report, open(rep_p, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    print(report['counts'])
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6])
