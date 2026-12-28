#!/usr/bin/env python3
"""Count scan-OCR debris in every hosted text and rank the books (December 23, 2026).

    python3 tools/check_text_debris.py                 # ranked table of all live editions
    python3 tools/check_text_debris.py data/texts/x.txt  # one text, with example lines
    python3 tools/check_text_debris.py --gate data/texts/x.txt   # exit 1 if the text is not "fine"

Faults counted (per 10,000 words): library stamps ("Digitized by"), running heads inside the body, footnote
reference lines cut into a sentence ("* Imitation, II, ii."), stray symbols inside words, ct-ligature damage
("perfed:", "effe(5ts"), common OCR letter swaps (tbe, tlie, ot for of, 1 for I) and Gutenberg or
transcriber boilerplate left in the reading text. Chapter numbers missing is counted as headings with a title
but no number in a book that has numbered ones elsewhere (only a rough guide).

Verdicts: fine (< 6), small fixes (6 to 12), rebuild (12 or more; calibrated on the five damaged books of Dec 23 at 14 to 22). Warnings only, except with --gate.
A new book should come out "fine" before it is hosted.
"""
import glob, json, re, sys

FAULTS = {
    'stamp': re.compile(r'Digiti[sz]ed by|Public Library|BRIGHAM|University Library|Harvard College|Library of Congress'),
    'runhead': re.compile(r'(CHAP\.? ?[IVXLCl1TtH]+[.,]?\]? ?(OF|THE|[A-Z]{3,}))|(\[?\s*(BOOK|Book) [IVX1]+\.?\]\s)|(^\s*\d{1,3}\s+THE [A-Z]{4,}( [A-Z]+)*\s*$)|(\bTHE (ASCENT|INTERIOR CASTLE|DARK NIGHT|SPIRITUAL COMBAT)\b[^\n]{0,25}\d{1,3}\s)|(OF (MOUNT CARMEL|THE SOUL)\.? \d{2,3}\b)|(^[A-Z][A-Z\' ]{8,}\s\d{1,3}$)', re.M),
    'symbol': re.compile(r'[A-Za-z][\^~|¢©£■▼€\\][A-Za-z]|[A-Za-z]{2}[\^■▼]|[¤■▼]|[a-z]\d[a-z]'),
    'ctlig': re.compile(r'[a-z]{2,}(?:\(5t|\(ft|\(fl|\(5|&t|&s|&ion)\w*'),
    'ocrword': re.compile(r'\b(tbe|tlie|tbat|wbich|bave|ot|aud|Tbe|Tho|bo|tho)\b'),
    'digitI': re.compile(r'(?<![\w.])1 (am|have|will|shall|was|do|would|had|cannot)\b'),
}
INFO = {'boiler': re.compile(r'Project Gutenberg|Produced by|Transcriber.s Note|TRANSCRIBER|START OF (THE|THIS) PROJECT')}


def ligature_words(text):
    """Words like "fad:" or "perfed:" where "d:" stands for "ct:" (the ct ligature read as d)."""
    vocab = set(re.findall(r'[a-z]+', text.lower()))
    hits = []
    for m in re.finditer(r'\b([a-z]{1,9})d[:;]', text):
        stem = m.group(1)
        if stem + 'ct' in vocab and stem + 'd' not in vocab and len(stem) > 1:
            hits.append((text.count('\n', 0, m.start()) + 1, m.group(0)))
    return hits


def footnote_cuts(lines):
    """Short reference lines ("* S. Luke xiv. 33.") that interrupt a sentence."""
    n, ex = 0, []
    ref = re.compile(r'^\s*([*†‡§|]|\[?Note:)\s*\S')
    book = re.compile(r'^\s*(\*|†|‡|§|\|\||t|f)?\s*(Ib\.|Ibid|S\.|St\.|Gen|Ex|Lev|Num|Deut|Ps|Prov|Wis|Eccl|Is|Jer|Matt|Luke|John|Rom|Cor|Heb|Apoc|Cf|See|Bk|Ch|Imit)\b[^.]{0,30}[ivxlc\d]+[.,]', re.I)
    for i in range(1, len(lines) - 1):
        s = lines[i].strip()
        if not s or len(s) > 140 or lines[i - 1].strip() == '':
            continue
        if ref.match(s) or (book.match(s) and len(s) < 70 and s[0] in '*†‡§|tf'):
            n += 1
            if len(ex) < 4:
                ex.append((i + 1, s[:90]))
    return n, ex


def paragraph_faults(text):
    """Footnote paragraphs ("[Note: ...]", "* Ps. 1. 19.") and paragraphs that stop mid-sentence (page-turn splits)."""
    paras = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
    foot, split, fex, sex = 0, 0, [], []
    for i, para in enumerate(paras):
        if re.match(r'^(\[Note:|[†‡§|]{1,2}\s*\S|\*+\s?[A-Za-z0-9])', para) and not para.startswith('***') and len(para) < 400:
            foot += 0.3 if para.startswith('[Note:') else 1
            if len(fex) < 4:
                fex.append((0, para[:80]))
        if i + 1 < len(paras) and len(para) > 60 and not re.search(r'[.!?:;"”’)\]*_—-]$', para) and re.match(r'^[a-z]', paras[i + 1]):
            split += 1
            if len(sex) < 4:
                sex.append((0, para[-40:] + ' | ' + paras[i + 1][:30]))
    return foot, split, fex, sex


def lost_headings(lines):
    """Titles in capitals with no CHAPTER/BOOK/PART numeral line just above, in a book that numbers its chapters elsewhere."""
    num = re.compile(r'^\s*(CHAPTER|BOOK|PART|CANTO|SECTION)\b', re.I)
    numbered = sum(1 for l in lines if num.match(l))
    if numbered < 5:
        return 0, []
    n, ex = 0, []
    for i, l in enumerate(lines):
        t = l.strip()
        if len(t) > 14 and t.upper() == t and re.search(r'[A-Z]{4}', t) and not num.match(t) and not re.search(r'\d', t) and not t.startswith('***'):
            if not any(num.match(lines[j]) for j in range(max(0, i - 3), i)):
                n += 1
                if len(ex) < 4:
                    ex.append((i + 1, t[:70]))
    return (n if n > numbered * 0.3 else 0), ex


def scan(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    lines = text.split('\n')
    words = max(1, len(text.split()))
    counts, ex = {}, {}
    body = text
    for k, rx in FAULTS.items():
        hits = [(text.count('\n', 0, m.start()) + 1, m.group(0).strip()[:70]) for m in rx.finditer(text)]
        counts[k] = len(hits)
        ex[k] = hits[:4]
    counts['heading'], ex['heading'] = lost_headings(lines)
    lw = ligature_words(text)
    counts['ctlig'] += len(lw)
    ex['ctlig'] = (ex['ctlig'] + lw)[:4]
    counts['footcut'], ex['footcut'] = footnote_cuts(lines)
    foot, split, fex, sex = paragraph_faults(text)
    counts['footpara'], ex['footpara'] = round(foot), fex
    counts['split'], ex['split'] = split, sex
    counts['boiler'] = len(INFO['boiler'].findall(text))
    weights = dict(stamp=3, runhead=1, symbol=1, ctlig=1, ocrword=0.5, digitI=1, footcut=1, footpara=1, split=1, heading=0.1)
    score = sum(weights[k] * counts[k] for k in weights) / words * 10000
    if sum(v for k, v in counts.items() if k in weights) < 4:
        score = min(score, 5.9)  # too few hits in a short text to call it damaged
    verdict = 'fine' if score < 6 else 'small fixes' if score < 12 else 'rebuild'
    return dict(words=words, counts=counts, score=round(score, 1), verdict=verdict), ex


def live_texts():
    lib = json.load(open('data/library.json'))
    out = []
    for w in lib['works']:
        for e in w.get('editions', []):
            if e.get('retired') or not e.get('text'):
                continue
            out.append((w['id'], e['id'], e['text']))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    gate = '--gate' in sys.argv
    if args:
        bad = False
        for p in args:
            r, ex = scan(p)
            print(p, r['verdict'], r['score'], r['counts'])
            for k, v in ex.items():
                for ln, s in v:
                    print(f'   {k} line {ln}: {s}')
            bad |= r['verdict'] != 'fine'
        sys.exit(1 if gate and bad else 0)
    rows = []
    for work, ed, p in live_texts():
        try:
            r, _ = scan(p)
        except OSError:
            continue
        rows.append((r['score'], work, ed, r))
    rows.sort(reverse=True)
    for s, work, ed, r in rows:
        c = r['counts']
        print(f"{r['verdict']:12} {s:7.1f} {r['words']:8} {ed:45} " + ' '.join(f'{k}={v}' for k, v in c.items() if v))
    from collections import Counter
    print(Counter(r['verdict'] for _, _, _, r in rows))


if __name__ == '__main__':
    main()
