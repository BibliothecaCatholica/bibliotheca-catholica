#!/usr/bin/env python3
"""Sentence-level alignment inside the paired passages of a parallel text (the click-to-match reader).

Input: a paired edition's alignment file (data/parallel/<edition>.json, groups of English and Latin blocks) and the two
hosted texts. Neither text is touched. Output: data/parallel/sentences/<edition>.json, which holds NO body text, only
character offsets into the blocks of the two TXT files (blocks cut as scripts/library.js splitText does):

    {"v": 1, "edition": ..., "method": {...}, "sentences": {"en": {"<block>": [[start, end], ...]}, "la": {...}},
     "links": [[block_en, [en sentence idx...], block_la, [la sentence idx...], confidence, "sure"|"unsure"], ...]}

Method (the standard recipe for sentence alignment, built from public parts):
  1. Cut each block into sentences at . ? ! (not after a number, a short abbreviation or an initial). A leading paragraph
     number ("10. ") is left out of the first sentence.
  2. Embed every sentence with BGE-M3 (int8 ONNX), normalised.
  3. Inside every shown group (the passage pairing already in the alignment file) find the cheapest monotone alignment by
     dynamic programming: moves 1-1, 1-2, 2-1, 2-2, 1-0, 0-1, 1-3, 3-1; cost = 1 - cosine of the (averaged) embeddings plus
     a small penalty for lengths that do not fit (Latin runs about 0.87 of the English), and a fixed cost for a skipped unit.
  4. A link is "sure" when its cosine reaches SURE and it is a 1-1, or 1-2/2-1 link that reaches SURE_MANY;
     everything else is "unsure" and the reader shows it paler. Nothing is hidden.

  python3 tools/align_sentences.py EDITION [--models DIR] [--clauses]
  python3 tools/align_sentences.py --check
"""
import hashlib, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

RATIO = 0.87                 # Latin length / English length
SKIP = 0.85                  # cost of leaving a unit unmatched
LENPEN = 0.12                # weight of the length misfit
SURE, SURE_MANY = 0.62, 0.66  # cosine floors for a "sure" link
MOVES = [(1, 1), (1, 2), (2, 1), (2, 2), (1, 0), (0, 1), (1, 3), (3, 1)]
MOVE_COST = {(1, 1): 0.0, (1, 2): 0.06, (2, 1): 0.06, (2, 2): 0.12, (1, 3): 0.14, (3, 1): 0.14, (1, 0): 0.0, (0, 1): 0.0}

ABBR = {'st', 'mr', 'mrs', 'dr', 'cap', 'ps', 'lib', 'ep', 'vid', 'cf', 'ib', 'ibid', 'aug', 'hier', 'ambr', 'no', 'vol', 'p', 'pp',
        'ver', 'vers', 'lat', 'gr', 'heb', 'sc', 'viz', 'etc', 'nn', 'tom', 'ed', 'seq', 'sq', 'eccl', 'ecclus', 'matt', 'rom', 'cor',
        # Scripture books as cited in the Latin and English notes ("Psal. XXI, 5")
        'psal', 'matth', 'marc', 'luc', 'joan', 'isai', 'apoc', 'ephes', 'eph', 'gal', 'hebr', 'jer', 'ezech', 'dan', 'deut', 'exod', 'num', 'lev', 'reg', 'par',
        'sap', 'prov', 'cant', 'thren', 'act', 'philip', 'coloss', 'thess', 'tim', 'tit', 'jac', 'petr', 'jud', 'gen', 'job', 'os', 'amos', 'mich', 'zach', 'mal', 'apost'}


def clean(t):
    """What a sentence says, for matching: Scripture citations ("(Psal. XXI, 5)", a leading "XXI, 5) :") are not part of it."""
    t = re.sub(r'\([^()]{0,70}\)', ' ', t)
    t = re.sub(r'^[\s\dIVXLCDMivxlcdm,.:;\-]{0,24}\)\s*[:;.]?\s*', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t or re.sub(r'\s+', ' ', t)


def sentence_spans(text, clauses=False):
    """[(start, end)] character spans of the sentences of one block (end exclusive); the text itself is never changed."""
    start = 0
    m = re.match(r'\s*\d+\.\s+', text)  # paragraph number
    if m:
        start = m.end()
    spans, i, n = [], start, len(text)
    for m in re.finditer((r'[.?!;:]+' if clauses else r'[.?!]+') + r'["”’\')\]]*(?=\s)', text[start:]):
        end = start + m.end()
        pos = start + m.start()
        # what comes before the mark, and what after
        before = re.search(r'(\S+)$', text[:pos])
        word = before.group(1).strip('"“‘(\'[') if before else ''
        letters = re.sub(r'[^A-Za-zÆæŒœ]', '', word)
        nxt = re.match(r'\s+(\S)', text[end:])
        nxtc = nxt.group(1) if nxt else ''
        if text[pos] in '.;:' and (word.isdigit() or (len(letters) <= 1) or letters.lower() in ABBR or re.fullmatch(r'[IVXLCDM]+', word)):
            if not (nxtc and nxtc.isupper() and len(letters) > 1 and letters.lower() not in ABBR and not re.fullmatch(r'[IVXLCDM]+', word)):
                continue
        if nxtc and nxtc.islower() and text[pos] in '.?!':
            continue  # a lower-case word follows: not a sentence end ("Ps. lxxiv. and so on", "?" inside a quotation)
        if end - i > 0:
            spans.append((i, end))
            i = end
            while i < n and text[i].isspace():
                i += 1
    if i < n and text[i:].strip():
        spans.append((i, n))
    return [(s, e) for s, e in spans if text[s:e].strip()]


class Embedder:
    """BGE-M3 (int8 ONNX, Xenova/bge-m3): CLS vector, normalised. It handles Latin well: on 300 Wisdom verses it picks the
    right Latin verse for the English 98% of the time. paraphrase-multilingual-MiniLM-L12-v2 managed 7% on the same test."""

    def __init__(self, models):
        import numpy as np, onnxruntime as ort
        from tokenizers import Tokenizer
        self.np = np
        self.tok = Tokenizer.from_file(str(Path(models) / 'tokenizer.json'))
        so = ort.SessionOptions()
        so.intra_op_num_threads = 4
        self.sess = ort.InferenceSession(str(Path(models) / 'model_int8.onnx'), so, providers=['CPUExecutionProvider'])

    def __call__(self, texts, batch=16):
        np = self.np
        order = sorted(range(len(texts)), key=lambda k: len(texts[k]))
        out = np.zeros((len(texts), 1024), dtype='float32')
        for b in range(0, len(order), batch):
            idx = order[b:b + batch]
            enc = self.tok.encode_batch([re.sub(r'\s+', ' ', texts[k]) for k in idx])
            rows = [e.ids[:200] for e in enc]
            m = max(len(r) for r in rows)
            ids = np.ones((len(rows), m), dtype='int64')
            mask = np.zeros((len(rows), m), dtype='int64')
            for k, r in enumerate(rows):
                ids[k, :len(r)] = r
                mask[k, :len(r)] = 1
            h = self.sess.run(None, {'input_ids': ids, 'attention_mask': mask})[0]
            v = h[:, 0]
            v = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
            out[idx] = v
        return out


def align(ven, vla, len_en, len_la):
    """Cheapest monotone alignment. ven, vla: unit embeddings; len_*: unit character lengths.
    Returns [(en_idx_list, la_idx_list, cosine)]."""
    ven = [list(map(float, v)) for v in ven]  # plain lists: the alignment itself needs no numpy
    vla = [list(map(float, v)) for v in vla]
    n, m = len(ven), len(vla)
    INF = 1e18
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    B = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] >= INF:
                continue
            for a, b in MOVES:
                ni, nj = i + a, j + b
                if ni > n or nj > m:
                    continue
                if a and b:
                    e = [sum(c) for c in zip(*ven[i:ni])]
                    l = [sum(c) for c in zip(*vla[j:nj])]
                    cos = sum(x * y for x, y in zip(e, l)) / (math.sqrt(sum(x * x for x in e)) * math.sqrt(sum(y * y for y in l)) + 1e-9)
                    le, ll = sum(len_en[i:ni]), sum(len_la[j:nj])
                    mis = math.log((ll + 5) / ((le + 5) * RATIO))
                    c = ((1 - cos) + LENPEN * min(mis * mis * 4, 2)) * max(a, b) + MOVE_COST[(a, b)]
                else:
                    c = SKIP
                    cos = 0.0
                if D[i][j] + c < D[ni][nj]:
                    D[ni][nj] = D[i][j] + c
                    B[ni][nj] = (i, j, a, b, cos)
    out, i, j = [], n, m
    while (i, j) != (0, 0):
        pi, pj, a, b, cos = B[i][j]
        out.append((list(range(pi, i)), list(range(pj, j)), cos))
        i, j = pi, pj
    return out[::-1]


VERSE_NO = re.compile(r'^\d+(?:[:,]\d+)?\s+')


def verse_file(edition):
    """Scripture books are already paired verse to verse: each verse block is one sentence and each pair one sure link (no model needed)."""
    import parallel_text as pt
    meta = json.load(open(ROOT / 'data/parallel' / (edition + '.json')))
    en_path, la_path = ROOT / 'data/texts' / (edition + '.txt'), ROOT / meta['latin']['path'].lstrip('/')
    blk = {'en': pt.blocks(en_path.read_text()), 'la': pt.blocks(la_path.read_text())}
    sp = {'en': {}, 'la': {}}
    links = []
    for gi, g in enumerate(meta['pairs']):
        for side, idxs in (('en', g[0]), ('la', g[1])):
            for b in idxs:
                t = blk[side][b]
                m = VERSE_NO.match(t)
                a = m.end() if m else 0
                if t[a:].strip():
                    sp[side][b] = [[a, len(t)]]
        en = [[b, 0] for b in g[0] if b in sp['en']]
        la = [[b, 0] for b in g[1] if b in sp['la']]
        if en and la:
            # the two printings can number a verse differently (or the pairing can be off): show those pale
            na, nb = (VERSE_NO.match(blk['en'][en[0][0]]), VERSE_NO.match(blk['la'][la[0][0]]))
            same = bool(na and nb and na.group().strip() == nb.group().strip())
            links.append({'g': gi, 'en': en, 'la': la, 'cos': 1.0, 'k': 'sure' if same else 'unsure'})
    return {'v': 1, 'edition': edition, 'lexicon': 'vulgate',
            'sha256': {'en': hashlib.sha256(en_path.read_bytes()).hexdigest(), 'la': meta['latin']['sha256']},
            'method': {'verses': 'paired verse to verse by the hosted pairing'},
            'sentences': {s: {str(b): v for b, v in sp[s].items()} for s in sp}, 'links': links}


def check():
    """Fails if a sentence file no longer fits the hosted texts it was made from (build step)."""
    import parallel_text as pt
    bad = []
    for f in sorted((ROOT / 'data/parallel/sentences').glob('*.json')):
        d = json.load(open(f))
        ed = d['edition']
        meta = json.load(open(ROOT / 'data/parallel' / (ed + '.json')))
        en_path, la_path = ROOT / 'data/texts' / (ed + '.txt'), ROOT / meta['latin']['path'].lstrip('/')
        if hashlib.sha256(en_path.read_bytes()).hexdigest() != d['sha256']['en'] or hashlib.sha256(la_path.read_bytes()).hexdigest() != d['sha256']['la']:
            bad.append('%s: the hosted text changed since the sentences were aligned; rebuild with tools/align_sentences.py' % ed)
            continue
        blocks = {'en': pt.blocks(en_path.read_text()), 'la': pt.blocks(la_path.read_text())}
        for side in ('en', 'la'):
            for b, spans in d['sentences'][side].items():
                text = blocks[side][int(b)]
                for s, e in spans:
                    if not (0 <= s < e <= len(text)) or not text[s:e].strip():
                        bad.append('%s: %s block %s has a sentence outside its text' % (ed, side, b))
        for i, l in enumerate(d['links']):
            for side in ('en', 'la'):
                for b, s in l[side]:
                    if str(b) not in d['sentences'][side] or s >= len(d['sentences'][side][str(b)]):
                        bad.append('%s: link %d names a sentence that does not exist' % (ed, i))
            if l['k'] not in ('sure', 'unsure'):
                bad.append('%s: link %d has no confidence' % (ed, i))
    if bad:
        print('\n'.join(bad[:20]), file=sys.stderr)
        sys.exit(1)
    print('sentence alignment ok', file=sys.stderr)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('edition', nargs='?')
    ap.add_argument('--models', required=False, help='folder with model_int8.onnx and tokenizer.json (Xenova/bge-m3)')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--clauses', action='store_true', help='also cut at ; and : (finer, but it matched worse: the translator\'s clauses and ours rarely end together)')
    ap.add_argument('--out', default='')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--verses', action='store_true', help='Scripture books: one verse is one sentence, the existing pairs are the links')
    a = ap.parse_args()
    if a.check:
        return check()
    if a.verses:
        out = verse_file(a.edition)
        p = Path(a.out) if a.out else ROOT / 'data/parallel/sentences' / (a.edition + '.json')
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, separators=(',', ':'), ensure_ascii=False))
        print(a.edition, 'verse links', len(out['links']), file=sys.stderr)
        return
    import parallel_text as pt
    meta = json.load(open(ROOT / 'data/parallel' / (a.edition + '.json')))
    en = pt.blocks((ROOT / 'data/texts' / (a.edition + '.txt')).read_text())
    la = pt.blocks((ROOT / meta['latin']['path'].lstrip('/')).read_text())
    groups = meta['pairs'][:a.limit] if a.limit else meta['pairs']
    sp_en, sp_la = {}, {}
    for g in groups:
        for bi in g[0]:
            sp_en[bi] = sentence_spans(en[bi], a.clauses)
        for bi in g[1]:
            sp_la[bi] = sentence_spans(la[bi], a.clauses)
    texts_en = [clean(en[b][s:e]) for b in sp_en for s, e in sp_en[b]]
    texts_la = [clean(la[b][s:e]) for b in sp_la for s, e in sp_la[b]]
    print('sentences', len(texts_en), len(texts_la), file=sys.stderr)
    if not a.models:
        sys.exit('--models DIR is needed (model_int8.onnx and tokenizer.json from Xenova/bge-m3)')
    emb = Embedder(a.models)
    E_en, E_la = emb(texts_en), emb(texts_la)
    off_en, off_la, k = {}, {}, 0
    for b in sp_en:
        off_en[b] = k
        k += len(sp_en[b])
    k = 0
    for b in sp_la:
        off_la[b] = k
        k += len(sp_la[b])
    links = []
    for gi, g in enumerate(groups):
        units_en = [(b, s) for b in g[0] for s in range(len(sp_en[b]))]
        units_la = [(b, s) for b in g[1] for s in range(len(sp_la[b]))]
        if not units_en or not units_la:
            continue
        ven = E_en[[off_en[b] + s for b, s in units_en]]
        vla = E_la[[off_la[b] + s for b, s in units_la]]
        len_en = [sp_en[b][s][1] - sp_en[b][s][0] for b, s in units_en]
        len_la = [sp_la[b][s][1] - sp_la[b][s][0] for b, s in units_la]
        for ei, li, cos in align(ven, vla, len_en, len_la):
            if not ei or not li:
                continue
            many = len(ei) + len(li) > 2
            kind = 'sure' if cos >= (SURE_MANY if many else SURE) else 'unsure'
            links.append({'g': gi, 'en': [list(units_en[x]) for x in ei], 'la': [list(units_la[x]) for x in li],
                          'cos': round(cos, 3), 'k': kind})
    out = {'v': 1, 'edition': a.edition,
           'sha256': {'en': hashlib.sha256((ROOT / 'data/texts' / (a.edition + '.txt')).read_bytes()).hexdigest(), 'la': meta['latin']['sha256']},
           'method': {'embed': 'BAAI/bge-m3 (int8 ONNX)', 'align': 'monotone DP, moves 1-1 1-2 2-1 2-2 1-3 3-1 and skips',
                      'sure': SURE, 'sureMany': SURE_MANY},
           'sentences': {'en': {str(b): v for b, v in sp_en.items()}, 'la': {str(b): v for b, v in sp_la.items()}},
           'links': links}
    p = Path(a.out) if a.out else ROOT / 'data/parallel/sentences' / (a.edition + '.json')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, separators=(',', ':'), ensure_ascii=False))
    sure = sum(1 for l in links if l['k'] == 'sure')
    print('links', len(links), 'sure', sure, 'unsure', len(links) - sure, file=sys.stderr)


if __name__ == '__main__':
    main()
