#!/usr/bin/env python3
"""What each language source would add to the read gate (local measurement; reads the owner's language downloads, changes no score).

    python3 tools/lang_coverage.py --lists DIR --hunspell DIR [--uocr CACHE_DIR] [--out report.json]

For every source it counts the words of three bodies of text that are unread today and would be read if the source were used:
  * hosted: the unread Latin-alphabet words of each hosted scan edition under scorer version 2, with the language of their
    passage (tools/read_languages.py) and the unread Greek and Hebrew words, each looked up in that language's lists only;
  * held: the unread forms in the run records under docs/research (books not hosted), looked up in every list of their kind
    (no passage context, so an upper bound: a short garbled form can match a big dictionary by chance);
  * Greek the OCR-2 engine read on pages already cached (--uocr), checked against each Greek list.
Run it with the lang-venv Python (it has `spylls` for Hunspell). The Hunspell dictionaries and the CC BY-SA lists are read in place.
"""
import argparse, collections, glob, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import transcribe_scan as T  # noqa: E402


def load_lists(d):
    out = {}
    for f in sorted(Path(d).glob('*-*.txt')):
        out[f.stem] = set(f.read_text(encoding='utf-8').split('\n'))
    return out


def held_records():
    best = {}
    for f in glob.glob(str(ROOT / 'docs/research/**/*.json'), recursive=True):
        try:
            d = json.loads(Path(f).read_text(encoding='utf-8'))
        except Exception:
            continue
        if isinstance(d, dict) and 'unreadForms' in d and 'readGate' in d and d.get('edition'):
            key = (d['readGate'].get('measured', ''), d['readGate'].get('words', 0))
            if d['edition'] not in best or key > best[d['edition']][0]:
                best[d['edition']] = (key, d)
    return {k: v[1] for k, v in best.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--lists', required=True)
    ap.add_argument('--hunspell')
    ap.add_argument('--uocr')
    ap.add_argument('--out')
    a = ap.parse_args()
    lists = load_lists(a.lists)
    V = T.vocabulary()
    T.load_hunspell(a.hunspell) if a.hunspell else None
    checkers = {lang: fns[0] for lang, fns in T.LANG_CHECK.items()}
    report = {'lists': {k: len(v) for k, v in lists.items()}, 'hunspell': sorted(checkers)}

    def found(form, lang):
        """The sources that have this unread form, for its language."""
        hits = []
        if lang in ('grc', 'heb'):
            n = T.norm_word(form)
            hits = [k for k, v in lists.items() if k.startswith(lang + '-') and n in v]
        else:
            w = T.fold_word(form)
            hits = [k for k, v in lists.items() if k.startswith(lang + '-') and w in v]
            if lang in checkers and (checkers[lang](form) or checkers[lang](w)):
                hits.append('hunspell-' + lang)
        return hits

    # hosted
    hosted = collections.defaultdict(collections.Counter)
    per_book = {}
    for p in sorted((ROOT / 'data/sources').glob('*.json')):
        r = json.loads(p.read_text(encoding='utf-8'))
        if not (r.get('words') and r.get('text') and ('readGate' in r or r.get('kind') == 'ocr-transcription')):
            continue
        rs = T.rescore_record(r, V)
        book = collections.Counter()
        for (lang, form), n in rs['unreadForms'].items():
            book['unread'] += n
            for h in found(form, lang):
                hosted[h][r['id']] += n
            if found(form, lang):
                book['read'] += n
        per_book[r['id']] = dict(book)
    report['hosted'] = {'bySource': {k: sum(v.values()) for k, v in sorted(hosted.items())},
                        'totalUnread': sum(b.get('unread', 0) for b in per_book.values()), 'perBook': per_book}

    # held: no passage context; script forms against that script's lists, Latin-alphabet forms against every list of their kind
    held = collections.defaultdict(collections.Counter)
    for ed, d in held_records().items():
        for form, n in d['unreadForms'].items():
            if T.SCRIPTS['grc'].fullmatch(form):
                kinds = ['grc']
            elif T.SCRIPTS['heb'].fullmatch(form):
                kinds = ['heb']
            elif re.fullmatch(f"[{T.LETTERS}']+", form):
                kinds = ['la', 'fr', 'de', 'it', 'es', 'pt']
            else:
                continue
            held['unread'][ed] += n
            got = {h for k in kinds for h in found(form, k)}
            for h in got:
                held[h][ed] += n
            if got:
                held['anySource'][ed] += n
    report['held'] = {'editions': len(held['unread']), 'totalUnread': sum(held['unread'].values()),
                      'bySource': {k: sum(v.values()) for k, v in sorted(held.items()) if k not in ('unread',)},
                      'perEdition': {e: [held['unread'][e], held['anySource'][e]] for e in held['unread']}}

    # OCR-2 Greek on cached pages
    if a.uocr:
        words = collections.Counter()
        for f in glob.glob(str(Path(a.uocr).expanduser() / '*/*.txt')):
            words.update(T.SCRIPTS['grc'].findall(Path(f).read_text(encoding='utf-8', errors='replace')))
        cover = collections.Counter()
        union = 0
        for w, n in words.items():
            hs = found(w, 'grc')
            if T.norm_word(w) in V:
                hs = hs + ['hosted-texts']
            for h in hs:
                cover[h] += n
            union += n if hs else 0
        tot = sum(words.values())
        report['ocr2Greek'] = {'tokens': tot, 'forms': len(words), 'readByAnySource': union, 'bySource': dict(cover)}
    text = json.dumps(report, ensure_ascii=False, indent=1)
    if a.out:
        Path(a.out).write_text(text + '\n', encoding='utf-8')
    print(text[:6000])


if __name__ == '__main__':
    main()
