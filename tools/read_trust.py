#!/usr/bin/env python3
"""A second opinion on a finished scan transcription: what the read-gate score cannot see (report only; no OCR, network or GPU).

The read gate (tools/transcribe_scan.py) counts the words that are not in a word list. It cannot see a wrong word that is itself
a word ("lime" for "time", "lie" for "he"), a side note or printer's signature set down in the middle of a sentence, a word
doubled or split at a line end ("con concerning", "inter preted"), or a mark inside a word ("w^as", "tho>e": such a token
matches no word pattern and was counted as read). On 18 page images of hosted editions (December 28, 2026) a book scored
99.97% had about one slip in a hundred words on its sampled pages and one scored 99.2% had none.

This tool looks for those, two ways:
  * in the text alone: marks inside words, doubled and split words, scan stamps left in;
  * against a second reading of the same page images, when there is one (the Tesseract .tsv files the transcription already
    left in its cache, or any folder of per-leaf .tsv or .txt files): each page is found in the text by its words, the two
    readings are lined up word by word, and the places where they differ are sorted by kind. Where both readings are words,
    one of the two is wrong and only the page image can say which: those are the places to look at.

Nothing is changed and no word is supplied. The output is a list of places to check against the scan, by leaf, and counts per
10,000 words that can be compared between books.

    python3 tools/read_trust.py data/texts/<edition>.txt [--second DIR] [--langs fr,la] [--cache DIR] [--json OUT]

DIR: files named <anything><leaf digits>[-s1][.langs].tsv (Tesseract TSV) or .txt (plain, or Unlimited-OCR-2's raw output), one per
leaf: <cache>/img/<ia>/ for Tesseract, <cache>/uocr/<ia>/ for OCR-2.
"""
import argparse, collections, difflib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import transcribe_scan as T  # noqa: E402

L = T.LETTERS
INNER_MARK = T.INNER_MARK  # a mark between two letters: w^as, tho>e, affe&ion
STAMP = re.compile(r'(?i)digiti[sz]ed\s+by\b')  # a scanner's stamp left in the text
COMMON = 200  # a short word this frequent in the library's texts stands alone often enough ("her hermitage") not to be called a doubled piece
EDGE = 8      # words at the top and bottom of a page: running heads, page numbers, catchwords and footnotes differ there by design


def body(text):
    return text.split('*** START OF THE TRANSCRIPTION ***', 1)[-1].split(T.END, 1)[0]


def strip(tok):
    return re.sub(f"^[^{L}0-9]+|[^{L}0-9]+$", '', tok)


def norm(tok):
    # compared without case, with the long s as s and the ligatures spelled out: "mediæval" and "mediaeval" are one reading
    return T.fold_s(strip(tok).lower().replace('’', "'")).replace('æ', 'ae').replace('œ', 'oe')


def is_word(w, V, langs=()):
    """A word the gate would count as read: known to the library's vocabulary or to a word list of the edition's languages."""
    return bool(w) and (not re.search(f'[{L}]', w) or T.known(w, V) or any(T.read_in_language(w, l) for l in langs))


def text_checks(text, V, langs=()):
    """Findings in the text alone: [{kind, at (token index), text}]."""
    toks = text.split()
    out = []
    for i, t in enumerate(toks):
        if INNER_MARK.search(t) and not re.match(r'https?:|www\.', t):
            out.append({'kind': 'mark-in-word', 'at': i, 'text': t})
        if STAMP.match(' '.join(toks[i:i + 3])):
            out.append({'kind': 'stamp', 'at': i, 'text': ' '.join(toks[i:i + 3])})
    for i, (x, y) in enumerate(zip(toks, toks[1:])):
        yc = re.sub(f"[^{L}]+$", '', y)
        if not (x.isalpha() and x.islower() and yc.isalpha() and yc.islower()):
            continue
        if len(yc) >= 3 and not is_word(yc, V, langs) and T.known(x + yc, V) and V.get((x + yc).lower(), 0) >= 3:
            out.append({'kind': 'split-word', 'at': i, 'text': f'{x} {yc}'})  # "inter preted": the line-end hyphen was lost
        elif 3 <= len(x) <= 5 and len(yc) > len(x) + 2 and yc.startswith(x) and V.get(x, 0) < COMMON and is_word(yc, V, langs):
            out.append({'kind': 'doubled-piece', 'at': i, 'text': f'{x} {yc}'})  # "con concerning": the first half of the word, then the whole word
    return out


def tsv_words(path):
    """The words of a Tesseract TSV in reading order, with line-end hyphens rejoined."""
    lines = collections.OrderedDict()
    for row in Path(path).read_text(encoding='utf-8', errors='replace').splitlines()[1:]:
        r = row.split('\t')
        if len(r) >= 12 and r[0] == '5' and r[11].strip():
            lines.setdefault((r[1], r[2], r[3], r[4]), []).append(r[11].strip())
    return rejoin('\n'.join(' '.join(ws) for ws in lines.values()))


def rejoin(page_text):
    return re.sub(f'([{L}])[-\u00ac]\n([{L}])', r'\1\2', page_text).split()


def second_pages(folder):
    """{leaf: [tokens]} from a folder of per-leaf .tsv or .txt files; the leaf is the last run of 3 or more digits in the name's stem."""
    out = {}
    for p in sorted(Path(folder).iterdir()):
        if p.suffix not in ('.tsv', '.txt'):
            continue
        m = re.findall(r'(\d{3,})', p.name.split('.')[0].split('-s')[0])
        if not m or (int(m[-1]) in out and p.suffix == '.txt'):
            continue
        if p.suffix == '.tsv':
            out[int(m[-1])] = tsv_words(p)
        else:  # plain text, or Unlimited-OCR-2's raw layout output (its <PAGE>, <BLOCK>label[box]<FORK> marks are taken out)
            out[int(m[-1])] = rejoin(re.sub(r'<BLOCK>\w*\[[\d, ]*\]|<[A-Z]+>', ' ', p.read_text(encoding='utf-8', errors='replace')))
    return out


def locate(page, hosted, index):
    """Where a page's words stand in the text: (start, end) token positions, or None when too few four-word runs are found."""
    hits = []
    for i in range(len(page) - 3):
        for j in index.get(tuple(page[i:i + 4]), ()):
            hits.append((j - i, j))
    if len(hits) < max(4, len(page) // 12):
        return None
    hits.sort()
    med = hits[len(hits) // 2][0]
    near = [j for off, j in hits if abs(off - med) < 300]
    return max(0, min(near) - 3), min(len(hosted), max(near) + 4 + 3)


def compare(page_raw, hosted_raw, V, langs=()):
    """Line up one page's second reading with the text's span for it and sort the differences by kind. A difference in the first
    or last EDGE words of the page is left out (running heads, page numbers, notes), and so is one where the second reading is
    not a word and the text's is (the second engine's own slip)."""
    a = [norm(t) for t in page_raw]
    b = [norm(t) for t in hosted_raw]
    found = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == 'equal' or i1 < EDGE or i2 > len(a) - EDGE:
            continue
        sec, txt = [x for x in a[i1:i2] if x], [x for x in b[j1:j2] if x]
        ctx = ' '.join(hosted_raw[max(0, j1 - 4):j2 + 4])
        item = {'text': ' '.join(hosted_raw[j1:j2]), 'second': ' '.join(page_raw[i1:i2]), 'context': ctx}
        if ''.join(sec) == ''.join(txt):
            # the text has "inter preted" where the page reads one word. When every piece is itself a word ("in a" against a
            # second reading's "ina") the text is believed unless the whole is a common word ("under stood")
            odd = any(not is_word(x, V, langs) or (len(x) == 1 and x not in 'aio') for x in txt)
            if len(txt) > len(sec) and all(is_word(x, V, langs) for x in sec) and (odd or all(V.get(x, 0) >= 50 for x in sec)):
                found.append(dict(item, kind='split-word'))
            continue
        if not sec:
            if 1 <= len(txt) <= 6:
                found.append(dict(item, kind='extra-in-text'))  # a side note, a signature, a doubled piece
            continue
        if not txt:
            if len(sec) >= 6 and sum(is_word(x, V, langs) for x in sec) >= 0.8 * len(sec):
                found.append(dict(item, kind='missing-from-text'))
            continue
        if not all(is_word(x, V, langs) for x in sec):
            continue  # the second reading is not words here: no evidence against the text
        if all(is_word(x, V, langs) for x in txt):
            found.append(dict(item, kind='word-against-word' if len(sec) == len(txt) else 'words-differ'))
        else:
            found.append(dict(item, kind='unread-second-reads'))  # the gate already counts this one; the second reading offers a word
    return found


def report(text, V, second=None, langs=()):
    text = body(text)
    hosted_raw = text.split()
    words = T.count_words(text)
    kinds = collections.Counter()
    found = text_checks(text, V, langs)
    pages = {'given': 0, 'placed': 0, 'words': 0}
    if second:
        hosted = [norm(t) for t in hosted_raw]
        index = collections.defaultdict(list)
        for i in range(len(hosted) - 3):
            index[tuple(hosted[i:i + 4])].append(i)
        for leaf, raw in sorted(second.items()):
            pages['given'] += 1
            span = locate([norm(t) for t in raw], hosted, index)
            if span is None:
                continue
            pages['placed'] += 1
            pages['words'] += len(raw)
            for f in compare(raw, hosted_raw[span[0]:span[1]], V, langs):
                found.append(dict(f, leaf=leaf))
    for f in found:
        kinds[f['kind']] += 1
    in_text = ('mark-in-word', 'stamp', 'doubled-piece')
    per = lambda n, d: round(1e4 * n / max(1, d), 1)
    compared = {k: n for k, n in kinds.items() if k not in in_text and k != 'split-word'}
    return {'words': words, 'kinds': dict(kinds),
            'textPer10k': per(sum(kinds[k] for k in in_text) + sum(1 for f in found if f['kind'] == 'split-word' and 'leaf' not in f), words),
            **({'pages': pages, 'comparedPer10k': per(sum(compared.values()) + sum(1 for f in found if f['kind'] == 'split-word' and 'leaf' in f), pages['words']),
                'wordAgainstWordPer10k': per(kinds['word-against-word'] + kinds['words-differ'], pages['words'])} if second else {}),
            'found': found}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('text')
    ap.add_argument('--second', help='folder of per-leaf second readings (.tsv or .txt)')
    ap.add_argument('--langs', default='', help='the edition\'s other languages, e.g. fr,la')
    ap.add_argument('--cache', default=None, help='where the vocabulary may be cached')
    ap.add_argument('--json', help='write the full list of places here')
    a = ap.parse_args()
    V = T.vocabulary(a.cache)
    rep = report(Path(a.text).read_text(encoding='utf-8'), V, second_pages(a.second) if a.second else None, [x for x in a.langs.split(',') if x])
    if a.json:
        Path(a.json).write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in rep.items() if k != 'found'}, ensure_ascii=False))
    for f in rep['found'][:40]:
        print(f"  {f['kind']:20} leaf {f.get('leaf', '-')}: {f['text']!r}" + (f" | second reading {f['second']!r} | {f['context']}" if 'second' in f else ''))


if __name__ == '__main__':
    main()
