#!/usr/bin/env python3
"""Word meanings for the Latin side of the click-to-match reader.

Source: William Whitaker's WORDS (DICTLINE.GEN, INFLECTS.LAT, ADDONS.LAT), whose author made "source code and data files ...
freely available to anyone who wishes to use them, for whatever purpose" (github.com/mk270/whitakers-words, README, Licensing).
We say so in the credit line next to every meaning.

For a hosted Latin text this tool lists every word form the text uses and, for each, the dictionary words it can be (stem plus
ending, matched with Whitaker's own rules), the parsing ("accusative singular masculine"), and his short English meaning.
Output: data/latin-words/<edition>.json  {"v":1,"source":...,"glosses":[...],"forms":{form:[[headword,partOfSpeech,parsing,glossIndex],...]}}
Forms are written the way the reader looks them up: lower case, æ/œ spelled out, u for v, i for j, no accents.

  python3 tools/latin_words.py EDITION --whitaker DIR     (DIR holds DICTLINE.GEN, INFLECTS.LAT, ADDONS.LAT)
"""
import json, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

FREQ = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4, 'F': 5, 'X': 2, 'N': 6}
POSNAME = {'N': 'noun', 'V': 'verb', 'ADJ': 'adjective', 'ADV': 'adverb', 'PREP': 'preposition', 'CONJ': 'conjunction',
           'INTERJ': 'interjection', 'PRON': 'pronoun', 'PACK': 'pronoun', 'NUM': 'numeral', 'VPAR': 'participle', 'SUPINE': 'supine'}
CASE = {'NOM': 'nominative', 'GEN': 'genitive', 'DAT': 'dative', 'ACC': 'accusative', 'ABL': 'ablative', 'VOC': 'vocative', 'LOC': 'locative', 'X': ''}
NUM = {'S': 'singular', 'P': 'plural', 'X': ''}
GEN = {'M': 'masculine', 'F': 'feminine', 'N': 'neuter', 'C': 'common gender', 'X': ''}
TENSE = {'PRES': 'present', 'IMPF': 'imperfect', 'FUT': 'future', 'PERF': 'perfect', 'PLUP': 'pluperfect', 'FUTP': 'future perfect', 'X': ''}
VOICE = {'ACTIVE': 'active', 'PASSIVE': 'passive', 'X': ''}
MOOD = {'IND': 'indicative', 'SUB': 'subjunctive', 'IMP': 'imperative', 'INF': 'infinitive', 'PPL': 'participle', 'X': ''}
COMP = {'POS': '', 'COMP': 'comparative', 'SUPER': 'superlative', 'X': ''}


def norm(w):
    w = w.lower().replace('æ', 'ae').replace('œ', 'oe').replace('ǽ', 'ae')
    w = unicodedata.normalize('NFD', w)
    w = ''.join(c for c in w if not unicodedata.combining(c))
    return w.replace('j', 'i').replace('v', 'u')


def load_dict(path):
    """Entries: (stems[4], pos, codes[list], meaning, freq)."""
    out = []
    for line in Path(path).read_text(errors='replace').splitlines():
        if len(line) < 80:
            continue
        stems = [line[i * 19:(i + 1) * 19].strip() for i in range(4)]
        pos = line[76:83].strip()
        rest = line[83:]
        m = re.search(r'^(.*?)\b([A-Z]) ([A-Z]) ([A-Z]) ([A-F]) ([A-Z])\s+(.*)$', rest)
        if not m:
            continue
        codes = m.group(1).split()
        freq = m.group(5)
        meaning = m.group(7).strip().rstrip(';').strip()
        out.append((stems, pos, codes, meaning, freq))
    return out


def load_infl(path):
    out = []
    for line in Path(path).read_text(errors='replace').splitlines():
        line = line.split('--')[0].rstrip()
        if not line.strip() or not line[0].isupper():
            continue
        t = line.split()
        if t[0] not in POSNAME or len(t) < 5:
            continue
        # ... stemkey endlen [ending] age freq
        if t[-3].isdigit() and t[-4].isdigit():  # no ending: ... key 0 age freq? (endlen 0)
            key, endlen, ending = int(t[-4]), int(t[-3]), ''
            fields = t[1:-4]
        elif t[-4].isdigit() and t[-5].isdigit():
            key, endlen, ending = int(t[-5]), int(t[-4]), t[-3]
            fields = t[1:-5]
        else:
            continue
        out.append({'pos': t[0], 'f': fields, 'key': key, 'ending': ending, 'age': t[-2], 'freq': t[-1]})
    return out


def describe(pos, f):
    """A readable parsing from an inflection's fields."""
    f = [x for x in f]
    try:
        if pos in ('N', 'PRON', 'PACK', 'NUM'):
            # decl var case num gender [value]
            c, n, g = f[2], f[3], f[4]
            return ' '.join(x for x in (CASE.get(c, c), NUM.get(n, n), GEN.get(g, g)) if x)
        if pos == 'ADJ':
            c, n, g, cp = f[2], f[3], f[4], f[5]
            return ' '.join(x for x in (CASE.get(c, c), NUM.get(n, n), GEN.get(g, g), COMP.get(cp, cp)) if x)
        if pos == 'V':
            tense, voice, mood, person, num = f[2], f[3], f[4], f[5], f[6]
            if mood == 'INF':
                return ' '.join(x for x in (TENSE.get(tense, tense), VOICE.get(voice, voice), 'infinitive') if x)
            p = {'1': '1st', '2': '2nd', '3': '3rd', '0': ''}.get(person, person)
            return ' '.join(x for x in (TENSE.get(tense, tense), VOICE.get(voice, voice), MOOD.get(mood, mood), p, NUM.get(num, num)) if x)
        if pos == 'VPAR':
            c, n, g, tense, voice = f[2], f[3], f[4], f[5], f[6]
            return ' '.join(x for x in (CASE.get(c, c), NUM.get(n, n), GEN.get(g, g), TENSE.get(tense, tense), VOICE.get(voice, voice), 'participle') if x)
        if pos == 'SUPINE':
            return 'supine'
        if pos == 'ADV':
            return COMP.get(f[0], '') if f else ''
        if pos in ('PREP',):
            return 'with ' + CASE.get(f[0], f[0]).lower() if f else ''
    except IndexError:
        pass
    return ''


def compat(entry_pos, codes, infl):
    f = infl['f']
    p = infl['pos']
    if p == 'VPAR' or p == 'SUPINE':
        return entry_pos == 'V' and len(codes) >= 2 and f[0] in (codes[0], '0') and f[1] in (codes[1], '0')
    if p != entry_pos:
        return False
    if p in ('N', 'ADJ', 'PRON', 'PACK', 'NUM', 'V'):
        if len(codes) < 2 or len(f) < 2:
            return False
        if f[0] != '0' and f[0] != codes[0]:
            return False
        if f[1] != '0' and f[1] != codes[1]:
            return False
        if p == 'N' and len(codes) >= 3 and len(f) >= 5:
            g = f[4]
            if g not in ('X', 'C') and codes[2] not in ('X', 'C') and g != codes[2]:
                return False
        if p == 'ADJ' and len(f) >= 6 and len(codes) >= 3 and codes[2] not in ('X',) and f[5] != 'X' and codes[2] != f[5]:
            return False
        return True
    if p == 'PREP':
        return not f or not codes or f[0] == codes[0]
    if p == 'ADV':
        return not f or not codes or f[0] in (codes[0], 'X')
    return True


def headword(entry, infls_by_pos):
    stems, pos, codes, _, _ = entry
    want = {'N': ('NOM', 'S'), 'ADJ': ('NOM', 'S', 'M'), 'PRON': ('NOM', 'S')}.get(pos)
    s1 = stems[0]
    if pos in ('N', 'ADJ', 'PRON'):
        for gender in (want[2:] or (None,)) + (('X', 'C', 'F', 'N') if pos == 'ADJ' else ()):
            for inf in infls_by_pos[pos]:
                w = want[:2] + ((gender,) if gender else ())
                if inf['key'] == 1 and compat(pos, codes, inf) and tuple(inf['f'][2:2 + len(w)]) == w:
                    return s1 + inf['ending']
        for inf in infls_by_pos[pos]:
            if inf['key'] in (1, 2) and compat(pos, codes, inf) and inf['f'][2:4] == ['NOM', 'S']:
                return stems[inf['key'] - 1] + inf['ending']
        return s1
    if pos == 'NUM':  # the dictionary form of a numeral is the cardinal (unus) or the ordinal (primus) stem plus -us
        return (stems[1] if 'ORD' in codes else stems[0]) + 'us' if (stems[1] if 'ORD' in codes else stems[0]) else s1
    if pos == 'V':
        for inf in infls_by_pos['V']:
            if inf['key'] == 1 and compat(pos, codes, inf) and inf['f'][2:7] == ['PRES', 'ACTIVE', 'IND', '1', 'S']:
                return s1 + inf['ending']
        for inf in infls_by_pos['V']:  # deponent: passive form
            if inf['key'] == 1 and compat(pos, codes, inf) and inf['f'][2:7] == ['PRES', 'PASSIVE', 'IND', '1', 'S']:
                return s1 + inf['ending']
        return s1
    return s1


def build_index(entries, infls):
    by_pos = defaultdict(list)
    for inf in infls:
        by_pos[inf['pos']].append(inf)
    by_ending = defaultdict(list)
    for inf in infls:
        by_ending[norm(inf['ending'])].append(inf)
    stem_index = defaultdict(list)  # normalised stem -> [(entry idx, stem key)]
    for i, e in enumerate(entries):
        for k, s in enumerate(e[0]):
            if (s and s != 'zzz') or (not s and e[1] == 'V' and e[2][:2] == ['5', '1'] and k < 4 and e[0][1] == '' ):
                stem_index[norm(s)].append((i, k + 1))
    return by_pos, by_ending, stem_index


def analyse(word, entries, by_pos, by_ending, stem_index, heads):
    out = []
    seen = set()
    for cut in range(0, len(word) + 1):
        stem, end = word[:cut], word[cut:]
        for (ei, key) in stem_index.get(stem, ()):
            for inf in by_ending.get(end, ()):
                if inf['key'] != key:
                    continue
                e = entries[ei]
                p = inf['pos']
                base = e[1]
                if p in ('VPAR', 'SUPINE'):
                    if base != 'V':
                        continue
                elif p != base:
                    continue
                if not compat(base, e[2], inf):
                    continue
                sig = (ei, describe(p, inf['f']))
                if sig in seen:
                    continue
                seen.add(sig)
                rank = FREQ.get(e[4], 3) * 2 + FREQ.get(inf['freq'], 3) + (2 if inf['age'] not in ('X', 'A', 'B', 'C', 'D') else 0)
                if ei not in heads:
                    heads[ei] = headword(e, by_pos)
                out.append([heads[ei], POSNAME.get(p, p.lower()), describe(p, inf['f']), e[3], rank])
    out.sort(key=lambda r: r[4])
    return out


# Whitaker's data has no entry for the verb "to be" (his program builds its forms in code), so its forms are written out here.
SUM_MEANING = 'be, exist; (also used to form the perfect passive and the future participle)'
SUM = {
    'present indicative': ['sum', 'es', 'est', 'sumus', 'estis', 'sunt'],
    'imperfect indicative': ['eram', 'eras', 'erat', 'eramus', 'eratis', 'erant'],
    'future indicative': ['ero', 'eris', 'erit', 'erimus', 'eritis', 'erunt'],
    'perfect indicative': ['fui', 'fuisti', 'fuit', 'fuimus', 'fuistis', 'fuerunt', 'fuere'],
    'pluperfect indicative': ['fueram', 'fueras', 'fuerat', 'fueramus', 'fueratis', 'fuerant'],
    'future perfect indicative': ['fuero', 'fueris', 'fuerit', 'fuerimus', 'fueritis', 'fuerint'],
    'present subjunctive': ['sim', 'sis', 'sit', 'simus', 'sitis', 'sint'],
    'imperfect subjunctive': ['essem', 'esses', 'esset', 'essemus', 'essetis', 'essent', 'forem', 'fores', 'foret', 'forent'],
    'perfect subjunctive': ['fuerim', 'fueris', 'fuerit', 'fuerimus', 'fueritis', 'fuerint'],
    'pluperfect subjunctive': ['fuissem', 'fuisses', 'fuisset', 'fuissemus', 'fuissetis', 'fuissent'],
}
SUM_OTHER = {'esse': 'present infinitive', 'fuisse': 'perfect infinitive', 'fore': 'future infinitive', 'es': 'present imperative 2nd singular',
             'esto': 'future imperative', 'este': 'present imperative 2nd plural', 'futurus': 'future participle nominative singular masculine',
             'futura': 'future participle nominative singular feminine', 'futurum': 'future participle accusative singular masculine / neuter',
             'futuri': 'future participle', 'futuro': 'future participle', 'futuros': 'future participle', 'futurae': 'future participle'}
SUM_FORMS = defaultdict(list)
for _lab, _fs in SUM.items():
    for _i, _f in enumerate(_fs):
        SUM_FORMS[_f].append(_lab + (' ' + ['1st singular', '2nd singular', '3rd singular', '1st plural', '2nd plural', '3rd plural'][_i % 6] if _i < 6 else ' 3rd plural'))
for _f, _lab in SUM_OTHER.items():
    SUM_FORMS[_f].append(_lab)


def short_gloss(g, n=130):
    g = g.lstrip('|').strip()
    if len(g) <= n:
        return g
    cut = g[:n]
    k = max(cut.rfind(';'), cut.rfind(','))
    return (cut[:k] if k > n * 0.5 else cut.rsplit(' ', 1)[0]) + ' …'


def words_of(text):
    return sorted(set(norm(w) for w in re.findall(r"[A-Za-zÆæŒœ]+", text)))


def lookup_all(words, dpath, ipath, counts=None):
    """words: the forms to look up; counts: {form: times it occurs} (used to put the likelier dictionary word first)."""
    entries = load_dict(dpath)
    infls = load_infl(ipath)
    by_pos, by_ending, stem_index = build_index(entries, infls)
    heads = {}
    raw = {}
    for w in words:
        res = analyse(w, entries, by_pos, by_ending, stem_index, heads)
        if w in SUM_FORMS:
            res = [['sum', 'verb', lab, SUM_MEANING, -1] for lab in SUM_FORMS[w]] + [r for r in res if r[0] not in ('ed', 'edo')]
        tack = ''
        if not res:
            for t, label in (('que', 'and'), ('ne', 'whether / not'), ('ve', 'or')):
                if w.endswith(t) and len(w) > len(t) + 1:
                    res = analyse(w[:-len(t)], entries, by_pos, by_ending, stem_index, heads)
                    if res:
                        tack = ' + -%s (%s)' % (t, label)
                        break
        res = [r[:4] + [r[4]] for r in res]
        if tack:
            for r in res:
                r[2] = (r[2] + tack).strip()
        if res:
            raw[w] = res
    # Which dictionary word is likelier in this book: count the occurrences of forms that can only be that word.
    pop = defaultdict(int)
    for w, res in raw.items():
        hp = {(r[0], r[1]) for r in res}
        if len(hp) == 1:
            pop[next(iter(hp))] += (counts or {}).get(w, 1)
    forms = {}
    for w, res in raw.items():
        res = sorted(res, key=lambda r: (r[4] >= 0, r[4] + (4 if r[1] == "numeral" else 0), -pop[(r[0], r[1])]))  # the written-out forms of sum first, then Whitaker's frequency, then the word better attested in this book
        keep, per = [], defaultdict(int)
        for r in res:
            r[3] = short_gloss(r[3])
            if per[(r[0], r[3])] < 2 and len(keep) < 4:
                per[(r[0], r[3])] += 1
                keep.append(r)
        forms[w] = keep
    return forms


def build_set(a):
    import parallel_text as pt
    from collections import Counter
    src = "William Whitaker's WORDS (freely available for any use), github.com/mk270/whitakers-words"
    counts = Counter()
    for ed in a.set:
        meta = json.load(open(ROOT / 'data/parallel' / (ed + '.json')))
        txt = '\n\n'.join(pt.blocks((ROOT / meta['latin']['path'].lstrip('/')).read_text()))
        counts.update(norm(w) for w in re.findall(r"[A-Za-zÆæŒœ]+", txt))
    wd = Path(a.whitaker)
    forms = lookup_all(sorted(counts), wd / 'DICTLINE.GEN', wd / 'INFLECTS.LAT', counts)
    shards = defaultdict(dict)
    for w, rs in forms.items():
        shards[w[0]][w] = rs
    base = Path(a.out) if a.out else ROOT / 'data/latin-words' / a.edition
    base.mkdir(parents=True, exist_ok=True)
    total = 0
    for letter, fs in sorted(shards.items()):
        glosses, gi = [], {}
        for w in fs:
            for r in fs[w]:
                r.pop()
                if r[3] not in gi:
                    gi[r[3]] = len(glosses)
                    glosses.append(r[3])
                r[3] = gi[r[3]]
        t = json.dumps({'v': 1, 'set': a.edition, 'glosses': glosses, 'source': src, 'forms': fs}, separators=(',', ':'), ensure_ascii=False)
        (base / (letter + '.json')).write_text(t)
        total += len(t)
    print('forms in the texts', len(counts), 'with a meaning', len(forms), '%.1f%%' % (100 * len(forms) / len(counts)),
          'shards', len(shards), 'bytes', total, file=sys.stderr)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('edition', help='an edition id, or with --set the name of the shared list')
    ap.add_argument('--set', nargs='+', metavar='EDITION', help='one shared list for several editions, written as data/latin-words/<name>/<first letter>.json so a phone fetches only the letter it needs')
    ap.add_argument('--whitaker', required=True, help='folder with DICTLINE.GEN, INFLECTS.LAT')
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    import parallel_text as pt
    if a.set:
        return build_set(a)
    meta = json.load(open(ROOT / 'data/parallel' / (a.edition + '.json')))
    la = pt.blocks((ROOT / meta['latin']['path'].lstrip('/')).read_text())
    words = words_of('\n\n'.join(la))
    from collections import Counter
    counts = Counter(norm(w) for w in re.findall(r"[A-Za-zÆæŒœ]+", '\n\n'.join(la)))
    wd = Path(a.whitaker)
    forms = lookup_all(words, wd / 'DICTLINE.GEN', wd / 'INFLECTS.LAT', counts)
    glosses, gi = [], {}
    for w in forms:
        for r in forms[w]:
            r.pop()  # rank only orders them
            if r[3] not in gi:
                gi[r[3]] = len(glosses)
                glosses.append(r[3])
            r[3] = gi[r[3]]
    out = {'v': 1, 'edition': a.edition, 'glosses': glosses,
           'source': "William Whitaker's WORDS (freely available for any use), github.com/mk270/whitakers-words",
           'forms': forms}
    p = Path(a.out) if a.out else ROOT / 'data/latin-words' / (a.edition + '.json')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, separators=(',', ':'), ensure_ascii=False))
    print('forms in text', len(words), 'with a meaning', len(forms), '%.1f%%' % (100 * len(forms) / max(1, len(words))), file=sys.stderr)


if __name__ == '__main__':
    main()
