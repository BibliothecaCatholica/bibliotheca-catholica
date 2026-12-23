#!/usr/bin/env python3
"""Warn about a word fragment doubled before the whole word, such as "spe special" or "blas blasphemy" (December 22, 2026).

    python3 tools/check_doubled_fragments.py [data/texts/<edition>.txt ...]

With no arguments every hosted text is checked. It only prints warnings and always exits 0.
This is what an OCR line-end hyphen break leaves behind when the first half is kept and the joined word is added too.
A short fragment (2 to 5 letters) that is followed by a word starting with it, and that is itself rare in the book
(2 times or fewer), is reported. Real pairs such as "that that" are not rare words, so they are not reported.
"""
import collections, glob, re, sys

PAIR = re.compile(r'\b([A-Za-z]{2,5}) (\1[a-z]{2,})\b')


def check(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    count = collections.Counter(re.findall(r'[a-z]+', text.lower()))
    return [m for m in PAIR.finditer(text)
            if count[m.group(1).lower()] <= 2 and count[m.group(2).lower()] >= 1], text


def main():
    paths = sys.argv[1:] or sorted(glob.glob('data/texts/*.txt'))
    total = 0
    for path in paths:
        hits, text = check(path)
        if not hits:
            continue
        total += len(hits)
        print(f'WARNING {path}: {len(hits)} doubled fragment(s)')
        for m in hits[:5]:
            line = text.count('\n', 0, m.start()) + 1
            print(f'  line {line}: "{m.group(0)}"')
        if len(hits) > 5:
            print(f'  ... {len(hits) - 5} more')
    print(f'{total} doubled fragment(s) in {len(paths)} text(s); warnings only.')


if __name__ == '__main__':
    main()
