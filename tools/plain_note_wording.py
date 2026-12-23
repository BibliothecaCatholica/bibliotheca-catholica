#!/usr/bin/env python3
"""Reader-facing edition notes say "our automatic word check", not "the read gate".

"The read gate" is our working name for the word-level check a transcription must pass.
Readers see the notes in data/library.json, so the notes use plain words (site sweep,
December 23, 2026). Run this after a hosting batch if the old wording comes back:

    python3 tools/plain_note_wording.py          # rewrite data/library.json in place
    python3 tools/plain_note_wording.py --check  # exit 1 if the old wording is present

It changes wording only: no ids, files, scores, or hashes. Rebuild afterwards (npm run build).
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET = ROOT / 'data' / 'library.json'

# Order matters: the longer phrases first.
REPLACEMENTS = [
    ('with the read gate passed', 'and it passed our automatic word check'),
    ('the read gate is a floor and not proofreading', 'this automatic word check is not proofreading'),
    ('pass the read gate', 'pass our automatic word check'),
    ('the read gate', 'our automatic word check'),
]


def plain(text):
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)
    return text


def main(argv):
    before = TARGET.read_text(encoding='utf-8')
    after = plain(before)
    if '--check' in argv:
        if after != before:
            print('data/library.json still says "the read gate"; run tools/plain_note_wording.py')
            return 1
        return 0
    if after != before:
        TARGET.write_text(after, encoding='utf-8')
        print('data/library.json: wording updated')
    else:
        print('data/library.json: nothing to change')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
