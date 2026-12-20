#!/usr/bin/env python3
"""Scripted checks for a machine-assisted translation of a hosted non-English original (docs/PROJECT-RULES.md, rule 13).

    python3 tools/translation_checks.py ORIGINAL.txt TRANSLATION.txt [--ratio LOW HIGH] [--glossary G.json] [--names N.json] [--out report.json]

Both files are blocks separated by blank lines, one translation block per original block, in order. The tool checks, per block:
  count      the two files have the same number of blocks (checked first; nothing else runs if not);
  numbers    every Arabic numeral and every Roman numeral written in capitals in the original is in the translation, the same
             number of times (a Roman numeral is a run of I V X L C D M of two letters or more, or a lone numeral after "cap.",
             "lib." or "art."); a numeral the translation adds is listed too;
  names      every capitalised word in the middle of a sentence of the original (a proper name) is in the translation, matched by its
             first four letters without accents and case (Augustinus ~ Augustine), or by the English form --names gives it (Joan -> John);
             capitalised words like Dominus are translated, so skipped;
  length     the translation's length over the original's falls in --ratio (default 0.8 to 1.6, a wide band that catches a dropped
             or doubled block, not a style);
  glossary   each glossary term (original form -> required translation form, one JSON object) that is in the original appears in
             the translation.
It reports blocks to read; it never decides a translation is right. A flagged block is looked at by Claude, and a sample of the
unflagged blocks is read too (rule 13). Exit status is 1 if anything is flagged.
"""
import argparse, json, re, sys, unicodedata
from collections import Counter

# The label every unreviewed translation of ours carries (docs/PROJECT-RULES.md, rule 13), in its header and in the reader.
LABEL = 'Translation: Bibliotheca Catholica, machine-assisted draft, not human-reviewed. Check against the original.'
ROMAN = re.compile(r'\b(?=[IVXLCDM]{2,}\b)M{0,4}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})\b')
NUM = re.compile(r'\d+')
# Capitalised common words of devotion (Dominus, Pater, Filius ...) are translated, not carried over, so the names check skips them.
TRANSLATED_PREFIXES = ('domin', 'deus', 'deo', 'dei', 'patr', 'pater', 'fili', 'spirit', 'sanct', 'ecclesi', 'virgo', 'virgin', 'verb', 'senor', 'dieu', 'seigneur', 'signor', 'gott', 'herr', 'padre', 'pere', 'vater', 'sohn', 'hijo', 'fils', 'figlio')
WORD = re.compile(r"[^\W\d_][\w'’]*")


def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).lower()


def blocks(text):
    return [b.strip() for b in re.split(r'\n\s*\n', text) if b.strip()]


def numerals(b):
    return Counter(NUM.findall(b) + ROMAN.findall(b))


def names(b):
    """Capitalised words that do not start a sentence (a heading line or a sentence start is skipped)."""
    out = set()
    for sent in re.split(r'(?<=[.!?:;¿¡])\s+|\n', b):
        ws = WORD.findall(sent)
        for w in ws[1:]:
            if w[0].isupper() and not w.isupper() and len(w) > 2 and not fold(w).startswith(TRANSLATED_PREFIXES):
                out.add(fold(w))
    return out


def check(orig, trans, ratio=(0.8, 1.6), glossary=None, names_map=None):
    """names_map: {original name, folded: its English form}; a name listed there is looked for in that form (Joan -> John)."""
    glossary = glossary or {}
    names_map = {fold(k): fold(v) for k, v in (names_map or {}).items()}
    ob, tb = blocks(orig), blocks(trans)
    if len(ob) != len(tb):
        return [{'block': None, 'check': 'count', 'detail': f'{len(ob)} original blocks, {len(tb)} translation blocks'}]
    flags = []
    for i, (o, t) in enumerate(zip(ob, tb), 1):
        no, nt = numerals(o), numerals(t)
        if no != nt:
            flags.append({'block': i, 'check': 'numbers', 'detail': f'original {dict(no - nt)} missing, translation adds {dict(nt - no)}'})
        ft = set(fold(w) for w in WORD.findall(t))
        miss = sorted(n for n in names(o) if not (names_map[n] in fold(t) if n in names_map else any(w.startswith(n[:4]) for w in ft)))  # Augustinus ~ Augustine
        if miss:
            flags.append({'block': i, 'check': 'names', 'detail': 'not in translation: ' + ', '.join(miss)})
        r = len(t) / max(1, len(o))
        if not ratio[0] <= r <= ratio[1]:
            flags.append({'block': i, 'check': 'length', 'detail': f'ratio {r:.2f}'})
        for src, want in glossary.items():
            if re.search(r'\b' + re.escape(src) + r'\b', o, re.I) and not re.search(re.escape(want), t, re.I):
                flags.append({'block': i, 'check': 'glossary', 'detail': f'{src} -> {want}'})
    return flags


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('original'); ap.add_argument('translation')
    ap.add_argument('--ratio', nargs=2, type=float, default=[0.8, 1.6])
    ap.add_argument('--glossary'); ap.add_argument('--names'); ap.add_argument('--out')
    a = ap.parse_args(argv)
    g = json.load(open(a.glossary, encoding='utf-8')) if a.glossary else None
    n = json.load(open(a.names, encoding='utf-8')) if a.names else None
    flags = check(open(a.original, encoding='utf-8').read(), open(a.translation, encoding='utf-8').read(), tuple(a.ratio), g, n)
    rep = {'blocks': len(blocks(open(a.original, encoding='utf-8').read())), 'flagged': len({f['block'] for f in flags}), 'flags': flags}
    if a.out:
        json.dump(rep, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 1 if flags else 0


if __name__ == '__main__':
    sys.exit(main())
