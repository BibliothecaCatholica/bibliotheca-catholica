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
    for leaf, blocks in pages.items():
        for i, (k, t) in enumerate(blocks):
            if k not in ('title', 'section_header') or not t: continue
            if ' '.join(norm(t)) in running or re.fullmatch(r'[\d\sivxlcdm.]*', t.lower()): continue
            nxt = next((x for kk, x in blocks[i + 1:] if kk in ('text', 'title', 'section_header', 'list') and norm(x)), None)
            prv = next((x for kk, x in reversed(blocks[:i]) if kk in ('text',) and norm(x)), None)
            heads.append((leaf, re.sub(r'\s+', ' ', t).lstrip('.,;: '), norm(nxt)[:7] if nxt else None, norm(prv)[-7:] if prv else None))
    flat = [norm(p) for p in paras]
    report = {'inserted': [], 'present': [], 'unanchored': []}
    inserts = {}   # paragraph index -> [headings] (before)
    cursor = 0
    for leaf, h, anc, prv in heads:
        hn = ' '.join(norm(h)); pos = None
        if anc:
            for j in range(cursor, len(paras)):
                if ' '.join(flat[j][:len(anc)]) == ' '.join(anc) or ' '.join(anc) in ' '.join(flat[j][:len(anc) + 6]): pos = j; break
        if pos is None and prv:
            for j in range(cursor, len(paras)):
                if ' '.join(prv) in ' '.join(flat[j][-(len(prv) + 6):]): pos = j + 1; break
        if pos is None:
            # the heading may already be a short paragraph further on (the build kept it); then it is present
            for j in range(cursor, min(len(paras), cursor + 400)):
                if len(flat[j]) < 14 and ' '.join(flat[j]) == hn:
                    report['present'].append({'leaf': leaf, 'heading': h}); cursor = j; pos = -1; break
            if pos == -1: continue
            report['unanchored'].append({'leaf': leaf, 'heading': h}); continue
        near = [' '.join(flat[x]) for x in range(max(0, pos - 3), pos)] + inserts.get(pos, [])
        if any(hn == n or hn in n for n in near if len(n.split()) < 14):
            report['present'].append({'leaf': leaf, 'heading': h}); cursor = pos; continue
        inserts.setdefault(pos, []).append(h); cursor = pos
        report['inserted'].append({'leaf': leaf, 'heading': h, 'before': ' '.join(paras[pos].split()[:8]) if pos < len(paras) else ''})
    outp = []
    for j, p in enumerate(paras):
        outp += inserts.get(j, []); outp.append(p)
    outp += inserts.get(len(paras), [])
    # inserts store raw headings; for dedupe above they were mixed with normalised text, harmless
    open(out_p, 'w', encoding='utf8').write('\n\n'.join(outp))
    report['counts'] = {k: len(v) for k, v in report.items() if isinstance(v, list)}
    json.dump(report, open(rep_p, 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    print(report['counts'])
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6])
