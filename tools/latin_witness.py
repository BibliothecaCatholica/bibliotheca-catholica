#!/usr/bin/env python3
"""Compare our Latin transcription with a second reading of the same scan.

The Latin read gate (tools/latin_gate.py) cannot tell a misread word that is still a Latin word (fanem for famem,
indicaretur for iudicaretur). A second, independent reading of the same pages can: where the two readings differ and
the other reading's word is also a Latin word, the line is looked at again on the page image. This tool only lists
those places. It never supplies a reading: the page decides, and the correction is made by the transcription's own
engines and local model.

It also gives the share of our words found, in order, in the second reading. A hosted transcription needs 95%
(docs/PROJECT-RULES.md, "Scan agreement"); the second reading usually still holds notes and page headings, which do not
count against us.

    python3 tools/latin_witness.py FINAL.txt WITNESS [--from "first words"] [--to "words after the end"] [--tsv OUT.tsv]

WITNESS is a text file, or the saved page of https://archive.org/stream/<id>/<id>_djvu.txt (the text inside its <pre>).
--from and --to cut the witness to the part that holds our text.
"""
import argparse, collections, difflib, html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import latin_gate as G  # noqa: E402

GATE = 0.95
LEAF = re.compile(r'=== leaf \d+ ===')


def witness_text(raw, start=None, end=None):
    m = re.search(r'<pre[^>]*>(.*?)</pre>', raw, re.S)
    t = html.unescape(m.group(1)) if m else raw
    if start:
        if start not in t:
            raise SystemExit('the witness does not hold %r' % start)
        t = t[t.index(start):]
    if end and end in t:
        t = t[:t.index(end)]
    return re.sub(r'-\s*\n\s*', '', t)  # line-end hyphens joined


def compare(ours, witness):
    """{'words', 'share', 'gate', 'differences': [(our word, witness word, context, line number)]}."""
    ours = LEAF.sub(lambda m: ' ' * len(m.group()), ours)
    marks = list(G.WORD.finditer(ours))
    A, B = [G.fold(m.group()) for m in marks], [G.fold(w) for w in G.WORD.findall(witness)]
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    same, diffs = 0, []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            same += i2 - i1
        elif op == 'replace' and i2 - i1 == j2 - j1 <= 2:
            for k in range(i2 - i1):
                theirs, m = B[j1 + k], marks[i1 + k]
                if len(theirs) > 2 and G.is_read(theirs):
                    ctx = re.sub(r'\s+', ' ', ours[max(0, m.start() - 40):m.end() + 30]).strip()
                    diffs.append((m.group(), theirs, ctx, ours.count('\n', 0, m.start()) + 1))
    return {'words': len(A), 'share': round(same / max(1, len(A)), 4), 'gate': GATE, 'differences': diffs}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('final'); ap.add_argument('witness')
    ap.add_argument('--from', dest='start'); ap.add_argument('--to', dest='end'); ap.add_argument('--tsv')
    a = ap.parse_args()
    r = compare(Path(a.final).read_text(encoding='utf-8'),
                witness_text(Path(a.witness).read_text(encoding='utf-8', errors='replace'), a.start, a.end))
    print('%d words, %.2f%% found in order in the second reading (needs %.0f%%)' % (r['words'], 100 * r['share'], 100 * GATE))
    times = collections.Counter((G.fold(d[0]), d[1]) for d in r['differences'])
    # a pair seen once or twice is more likely a misreading of ours than one seen fifty times (the witness's own habit)
    rows = ['%s\t%s\t%d\t%d\t%s' % (d[0], d[1], times[(G.fold(d[0]), d[1])], d[3], d[2])
            for d in sorted(r['differences'], key=lambda d: (times[(G.fold(d[0]), d[1])], d[3]))]
    print('%d places where the second reading has another Latin word; check each on the page image' % len(rows))
    if a.tsv:
        Path(a.tsv).write_text('ours\tsecond reading\ttimes\tline\tcontext\n' + '\n'.join(rows) + '\n', encoding='utf-8')
    else:
        print('\n'.join(rows))


if __name__ == '__main__':
    main()
