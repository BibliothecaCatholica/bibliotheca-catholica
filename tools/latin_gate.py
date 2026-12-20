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

A checked form must be a whole word as the page prints it. Half of a word that was divided at a line end is not one, and
entering it in `verified` would pass a broken text: fragments() names every checked form that stands beside a line-end
hyphen, and unjoined() every hyphen left at a line end. Both must be empty before a text is pinned. edge_only() names
the checked forms that occur only as the first or last word of a line, which is where a lost half or a margin note
leaves its mark; those are looked at on the page again.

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


LETTERS = "A-Za-zÀ-ÿŒœ"
UNJOINED = re.compile(r'([%s]+)-(?=\s|$|(?:\S{1,6}[ \t]*){1,2}(?:\n|$))' % LETTERS)
# a word divided at a line end, with up to two short strays between the halves (a margin date, a line number, a note mark)
SPLIT = re.compile(r'([%s]+)-[ \t]*((?:\S{1,6}[ \t]*){0,2})\n[ \t]*((?:[^%s\s]\S{0,5}[ \t]+|[%s]{1,4}\.[ \t]+){0,2})([%s]+)'
                   % (LETTERS, LETTERS, LETTERS, LETTERS))


def unjoined(text):
    """Words still ending in a hyphen before a space or a line end: [(word, line number)]."""
    return [(m.group(1), text.count('\n', 0, m.start()) + 1) for m in UNJOINED.finditer(text)]


def fragments(text, verified):
    """Checked forms that are halves of a divided word here: {form: [(first half, second half, line number)]}."""
    verified = {fold(w) for w in verified}
    out = {}
    for m in SPLIT.finditer(text):
        a, b = fold(m.group(1)), fold(m.group(4))
        for f in (a, b):
            if f in verified:
                out.setdefault(f, []).append((m.group(1), m.group(4), text.count('\n', 0, m.start()) + 1))
    return out


def edge_only(text, verified):
    """Checked forms that occur only as the first or the last word of a line (never inside one), with a line number."""
    verified = {fold(w) for w in verified}
    inside, edge = set(), {}
    for n, line in enumerate(text.split('\n'), 1):
        words = [fold(w) for w in WORD.findall(line) if len(w) > 2]
        for k, w in enumerate(words):
            if w in verified:
                if 0 < k < len(words) - 1:
                    inside.add(w)
                else:
                    edge.setdefault(w, n)
    return {w: n for w, n in sorted(edge.items()) if w not in inside}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('text'); ap.add_argument('--id'); ap.add_argument('--verified')
    a = ap.parse_args()
    t = re.sub(r'(?m)^=== leaf \d+ ===$', '', Path(a.text).read_text(encoding='utf-8'))
    ver = Path(a.verified).read_text(encoding='utf-8').split() if a.verified else ()
    r = score(t, ver)
    print(json.dumps({k: v for k, v in r.items() if k != 'unreadForms'}, ensure_ascii=False))
    print('%d unread forms' % len(r['unreadForms']))
    raw = Path(a.text).read_text(encoding='utf-8')
    frag, hyph, edge = fragments(raw, ver), unjoined(raw), edge_only(raw, ver)
    if frag:
        print('NOT whole words, remove from the checked forms and join the halves:')
        for f, where in sorted(frag.items()):
            print('  %s: %s' % (f, '; '.join('%s- / %s (line %d)' % w for w in where[:3])))
    if hyph:
        print('%d hyphens left at a line end: %s' % (len(hyph), ', '.join('%s- (line %d)' % h for h in hyph[:20])))
    if edge:
        print('checked forms seen only at the edge of a line, look again on the page: '
              + ', '.join('%s (line %d)' % e for e in edge.items()))
    if a.id:
        print('sample to check on the page images:', ' '.join(sample(a.id, r['unreadForms'])))


if __name__ == '__main__':
    main()
