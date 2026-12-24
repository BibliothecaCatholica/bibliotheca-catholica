#!/usr/bin/env python3
"""Clean scanner and library debris out of a machine-read scan text, and log every change.

The reads from the home PC (tools/transcribe_scan.py) are exact OCR. They keep whatever the scan holds that is not the
book: Google and library boilerplate, bookplates, date-due cards, and a few running heads or page numbers that slipped
through. This tool only CUTS whole lines and makes exact one-line replacements that the caller names; it never types new
words. Every cut line and every replacement is written to a log (kept beside the text in docs/research/) so a reader can
see exactly what was removed or changed, with the line number in the text as it was before cleaning.

  python3 tools/clean_scan_text.py data/texts/ia-X.txt --out data/texts/ia-X.txt --log docs/research/near-miss-2026-12-23/ia-X.cleanlog.json \
      --cut 10-28 --cut 1756-1770 --sub 172='CHAPTEB II.'='CHAPTER II.' --heads 'LIFE OF ST. JOHN OF THE CROSS.'
  --cut A-B       cut lines A to B (1-based, inclusive); a blank line left doubled is collapsed
  --sub N='old'='new'   on line N, replace the exact text `old` by `new` (an OCR confusion that the page shows is another letter)
  --heads TEXT    cut every line that is exactly TEXT (a running head left in the body); at least 3 must match
  --show A-B      print lines and exit
"""
import argparse, json, re, sys
from pathlib import Path

START = '*** START OF THE TRANSCRIPTION ***'


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('text')
    ap.add_argument('--out')
    ap.add_argument('--log')
    ap.add_argument('--cut', action='append', default=[])
    ap.add_argument('--sub', action='append', default=[])
    ap.add_argument('--heads', action='append', default=[])
    ap.add_argument('--show')
    a = ap.parse_args(argv)
    lines = Path(a.text).read_text(encoding='utf-8').split('\n')
    if a.show:
        lo, hi = (int(x) for x in a.show.split('-'))
        for n in range(lo, hi + 1):
            print(n, lines[n - 1][:200])
        return 0
    body_start = next((i for i, l in enumerate(lines) if l.strip() == START), 0)
    cut, subs, log = set(), [], {'cutLines': [], 'replacements': [], 'runningHeads': {}}
    for r in a.cut:
        lo, hi = (int(x) for x in (r.split('-') + [r])[:2]) if '-' in r else (int(r), int(r))
        assert lo > body_start + 1, f'--cut {r} reaches into the header (body starts at line {body_start + 2})'
        cut.update(range(lo, hi + 1))
    for h in a.heads:
        hits = [i + 1 for i, l in enumerate(lines) if i > body_start and l.strip() == h]
        assert len(hits) >= 3, f'--heads {h!r}: only {len(hits)} lines match'
        cut.update(hits)
        log['runningHeads'][h] = hits
    for s in a.sub:
        m = re.fullmatch(r"(\d+)='(.*)'='(.*)'", s)
        assert m, f'bad --sub {s!r}'
        n, old, new = int(m[1]), m[2], m[3]
        assert old in lines[n - 1], f'line {n} has no {old!r}: {lines[n - 1][:100]!r}'
        assert lines[n - 1].count(old) == 1, f'line {n} has {old!r} more than once'
        subs.append((n, old, new))
    out = []
    for i, l in enumerate(lines, 1):
        if i in cut:
            if l.strip():
                log['cutLines'].append({'line': i, 'text': l})
            continue
        for n, old, new in subs:
            if n == i:
                log['replacements'].append({'line': i, 'before': l, 'after': l.replace(old, new)})
                l = l.replace(old, new)
        out.append(l)
    text = '\n'.join(out)
    text = re.sub(r'\n{3,}', '\n\n', text)  # a cut can leave two blank lines in a row
    if a.out:
        Path(a.out).write_text(text, encoding='utf-8')
    if a.log:
        Path(a.log).parent.mkdir(parents=True, exist_ok=True)
        Path(a.log).write_text(json.dumps(log, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'cut {len(log["cutLines"])} non-blank lines, {len(log["replacements"])} replacements')
    return 0


if __name__ == '__main__':
    sys.exit(main())
