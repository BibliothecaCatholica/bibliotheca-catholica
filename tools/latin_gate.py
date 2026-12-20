#!/usr/bin/env python3
"""The read gate for our own Latin transcriptions (owner decision, December 20, 2026).

A Latin text transcribed from a scan is hosted only if at least 99.5% of its words are read, like every other
transcription (docs/PROJECT-RULES.md, "Read gate"). The English vocabulary of tools/transcribe_scan.py knows little
Latin, so a Latin word is read when:

  * the committed Latin lists know it (tools/lang/la-*.txt: the Clementine Vulgate's forms and the forms generated from
    Whitaker's WORDS), with or without one of the enclitics -que, -ne, -ve; or
  * it is a Roman numeral; or
  * it is in `verified`: a form checked against the page image of the same scan, either one by one or as the whole of a
    language sample that came back clean (transcribe_scan.foreign_sample(): at least 10% of the unread forms and at
    least 30; one wrong form in the sample means every unread form is checked by hand).

A list only says a spelling is a Latin word. It cannot tell a misread word that is still a word, which is what the
page-image sample and the hand pass are for.

    python3 tools/latin_gate.py TEXT.txt [--id ID] [--verified FORMS.txt]   # prints the score and the unread forms
"""
import argparse, collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import transcribe_scan as T  # noqa: E402

GATE = 0.995
WORD = re.compile(r"[A-Za-zÀ-ÿŒœ]+")
ROMAN = re.compile(r'(?=[ivxlcdm])m{0,3}(cm|cd|d?c{0,3})(xc|xl|l?x{0,3})(ix|iv|v?i{0,3})$')
ENCLITICS = ('que', 'ne', 've')
_LISTS = []


def lists():
    if not _LISTS:
        words = set()
        for f in sorted(T.COMMITTED_LISTS.glob('la-*.txt')):
            words.update(T.fold_word(w) for w in f.read_text(encoding='utf-8').split('\n') if w)
        _LISTS.append(words)
    return _LISTS[0]


def fold(w):
    return T.fold_word(w).replace('æ', 'ae').replace('œ', 'oe')


def is_read(w, verified=frozenset()):
    L = lists()
    if w in L or w in verified or ROMAN.match(w):
        return True
    return any(w.endswith(e) and len(w) > len(e) + 1 and w[:-len(e)] in L for e in ENCLITICS)


def score(text, verified=()):
    """{'words', 'unread', 'readRate', 'gate', 'unreadForms': {form: count}, 'lists', 'verifiedForms'}."""
    verified = frozenset(fold(w) for w in verified)
    words = [fold(w) for w in WORD.findall(text)]
    unread = collections.Counter(w for w in words if not is_read(w, verified))
    return {'words': len(words), 'unread': sum(unread.values()),
            'readRate': round(1 - sum(unread.values()) / max(1, len(words)), 4), 'gate': GATE,
            'unreadForms': dict(sorted(unread.items())),
            'lists': sorted(f.name for f in T.COMMITTED_LISTS.glob('la-*.txt')),
            'verifiedForms': len(verified),
            'method': 'share of words known to the committed Latin lists (with -que, -ne, -ve), Roman numerals, or forms '
                      'checked against the page image (tools/latin_gate.py)'}


def sample(edition, forms):
    """The reproducible sample of unread forms to check on the page images (the foreign-words rule)."""
    return T.foreign_sample(edition, 'lat', sorted(set(forms)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('text'); ap.add_argument('--id'); ap.add_argument('--verified')
    a = ap.parse_args()
    t = re.sub(r'(?m)^=== leaf \d+ ===$', '', Path(a.text).read_text(encoding='utf-8'))
    ver = Path(a.verified).read_text(encoding='utf-8').split() if a.verified else ()
    r = score(t, ver)
    print(json.dumps({k: v for k, v in r.items() if k != 'unreadForms'}, ensure_ascii=False))
    print('%d unread forms' % len(r['unreadForms']))
    if a.id:
        print('sample to check on the page images:', ' '.join(sample(a.id, r['unreadForms'])))


if __name__ == '__main__':
    main()
