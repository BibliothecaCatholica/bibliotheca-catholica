#!/usr/bin/env python3
"""tools/lang/la-whitaker.txt: Latin word forms for the read gate, generated from William Whitaker's WORDS
(owner decision, December 20, 2026: a Latin dictionary may be added to the gate for our own Latin transcriptions).

WORDS keeps a dictionary of stems (DICTLINE.GEN) and a table of endings (INFLECTS.LAT). This tool joins every stem to
every ending of its part of speech and declension or conjugation, and writes the distinct forms, one a line, folded as
`tools/transcribe_scan.py` compares them. Forms are over-generated on purpose (a deponent verb also gets active
endings): the list answers "is this spelling a Latin word", never "is this the word on the page", so the page-image
sample (`foreignWords`) stays the check on the reading itself.

    python3 tools/build_latin_forms.py --src <folder with DICTLINE.GEN and INFLECTS.LAT> [--check]

Source: https://github.com/mk270/whitakers-words (DICTLINE.GEN, INFLECTS.LAT). Licence, from its README: "Permission is
hereby freely given for any and all use of program and data." Copyright William A. Whitaker (1936-2010).
"""
import argparse, hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'tools/lang/la-whitaker.txt'
ENCLITICS = ('que', 'ne', 've')


def entries(text):
    """(stems, part of speech, which, variant) for each dictionary line; an absent stem is ''."""
    for line in text.splitlines():
        if len(line) < 80:
            continue
        stems = [line[i:i + 19].strip() for i in (0, 19, 38, 57)]
        stems = ['' if s == 'zzz' else s for s in stems]
        part = line[76:100].split()
        if not part:
            continue
        pos = part[0]
        which, var = (int(part[1]), int(part[2])) if len(part) > 2 and part[1].isdigit() and part[2].isdigit() else (0, 0)
        yield stems, pos, which, var


def inflections(text):
    """{part of speech: [(which, variant, stem key, ending)]}."""
    out = {}
    for line in text.splitlines():
        line = line.split('--')[0]
        f = line.split()
        if not f:
            continue
        pos = f[0]
        nums = [i for i, x in enumerate(f) if x.isdigit()]
        if pos in ('ADV', 'PREP', 'CONJ', 'INTERJ') or len(nums) < 4:
            continue
        which, var = int(f[nums[0]]), int(f[nums[1]])
        # the last two numbers before the ending (or before the age and frequency letters) are the stem key and the ending's size
        key_i = next(i for i in range(len(f) - 1, 0, -1) if f[i].isdigit() and f[i - 1].isdigit() and i - 1 > nums[1])
        key, size = int(f[key_i - 1]), int(f[key_i])
        ending = f[key_i + 1] if size else ''
        if size and len(ending) != size:
            continue
        out.setdefault(pos, []).append((which, var, key, ending))
    return out


TACKONS = ('dam', 'cumque', 'cunque', 'libet', 'vis', 'quam', 'piam', 'nam')
DOUBLED = ('quisquis', 'quidquid', 'quicquid', 'quicquam', 'quemquem', 'quoquo', 'quaqua')


def forms(dictline, inflects):
    infl = inflections(inflects)
    use = {'N': ('N',), 'ADJ': ('ADJ',), 'V': ('V', 'VPAR', 'SUPINE'), 'NUM': ('NUM',), 'PRON': ('PRON',), 'PACK': ('PRON',)}
    seen, relative = set(), set()
    for stems, pos, which, var in entries(dictline):
        if pos in ('ADV', 'PREP', 'CONJ', 'INTERJ') or which == 9:
            seen.update(s for s in stems if s)  # not inflected: each stem is a word
            if pos not in use:
                continue
        for table in use.get(pos, ()):
            for w, v, key, ending in infl.get(table, ()):
                if w not in (0, which) or v not in (0, var):
                    continue
                stem = stems[key - 1] if 0 < key <= 4 else ''
                if stem:
                    seen.add(stem + ending)
                    if pos in ('PRON', 'PACK') and stems[0] == 'qu':
                        relative.add(stem + ending)
    # WORDS keeps the indefinite pronouns as qui or quis with a particle joined on (its PACK entries and TACKONs), which the
    # tables above do not join: quidam, quaecumque, quilibet, quivis, quisquam, quispiam, quisnam. Before -dam an m is
    # written n (quendam, quorundam). The doubled and assimilated forms are listed whole.
    for w in relative:
        for t in TACKONS:
            seen.add(w + t)
        if w.endswith('m'):
            seen.add(w[:-1] + 'ndam')
    if relative:
        seen.update(DOUBLED)
    out = set()
    for w in seen:
        w = w.lower()
        if not re.fullmatch(r'[a-z]+', w):
            continue
        out.add(w)
        out.add(w.replace('j', 'i'))  # WORDS spells consonantal i as j in a few endings (cujus); printed texts use either
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--check', action='store_true', help='fail if the committed list is not what the sources yield')
    a = ap.parse_args()
    src = Path(a.src)
    raw = {n: (src / n).read_bytes() for n in ('DICTLINE.GEN', 'INFLECTS.LAT')}
    words = forms(raw['DICTLINE.GEN'].decode('latin-1'), raw['INFLECTS.LAT'].decode('latin-1'))
    text = '\n'.join(words) + '\n'
    if a.check:
        assert OUT.read_text(encoding='utf-8') == text, 'tools/lang/la-whitaker.txt is not what the sources yield'
        print('la-whitaker.txt matches its sources (%d forms)' % len(words))
        return
    OUT.write_text(text, encoding='utf-8')
    mp = ROOT / 'tools/lang/manifest.json'
    m = json.loads(mp.read_text())
    m['whitaker'] = {'lang': 'la', 'words': len(words), 'files': 2,
                     'licence': "Whitaker's WORDS: \"Permission is hereby freely given for any and all use of program and data.\"",
                     'committable': True, 'source': 'https://github.com/mk270/whitakers-words',
                     'sha256': {n: hashlib.sha256(b).hexdigest() for n, b in raw.items()},
                     'builtBy': 'tools/build_latin_forms.py'}
    mp.write_text(json.dumps(m, indent=1, ensure_ascii=False) + '\n')
    print('%d forms -> %s' % (len(words), OUT.relative_to(ROOT)))


if __name__ == '__main__':
    main()
