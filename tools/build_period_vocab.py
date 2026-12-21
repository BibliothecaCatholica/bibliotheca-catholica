#!/usr/bin/env python3
"""Make the period word lists for non-English originals from public-domain Project Gutenberg books (local; never run in CI).

    python3 tools/build_period_vocab.py --lang es,fr,it,de,pt [--per-lang es=150,...] [--cache DIR] [--out tools/lang] [--eval]

A modern Hunspell dictionary flags the spelling of printings from 1750 to 1930 (Spanish "dió", "fué", "á"; French "ſ" and
"-ant" plurals; Italian "ajuto"; German "Theil", "seyn"; Portuguese "ph", "th"). The list is every word form that stands in
at least `--min-books` of the chosen books, so a one-off OCR or typing slip of one book never enters it.

Books come from the Project Gutenberg catalog (language code as given, one language only, a text, every credited author's
death year 1928 or earlier and birth year 1760 or later). Catholic subjects come first, then the rest, in a fixed order, so a
rerun picks the same books. Every tenth book (by id) is held out and never used in a list: `--eval` measures the share of its
words that Hunspell reads, the list reads, and either reads. Only isolated word forms are kept, never sentences.

Writes OUT/<lang>-period.txt (one folded form a line) and OUT/period-manifest.json (books, forms, the held-out score).
"""
import argparse, collections, csv, io, json, re, sys, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = 'https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv'
TEXT = 'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt'
UA = {'User-Agent': 'BibliothecaCatholica-catalog/1.0 (+https://bibliothecacatholica.com)'}
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
CATHOLIC = re.compile(r'catholic|christian|religio|saint|theolog|sermon|devotion|prayer|bible|church|jesus|mary|monk|jesuit|mystic', re.I)
YEARS = re.compile(r',\s*(\d{4})?\??-(\d{4})?\??')
PER_LANG = {'es': 150, 'it': 150, 'pt': 100, 'fr': 250, 'de': 250}
HOLDOUT_EVERY = 10


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
        return r.read()


def fold(w):
    return unicodedata.normalize('NFC', w).lower().strip("'’")


def author_ok(authors):
    if not authors.strip():
        return False
    for a in authors.split(' ; '):
        m = YEARS.search(a)
        if not m or not m.group(2) or int(m.group(2)) > 1928 or (m.group(1) and int(m.group(1)) < 1760):
            return False
    return True


def choose(catalog_rows, lang, n):
    rows = [r for r in catalog_rows if r['Language'] == lang and r['Type'] == 'Text' and author_ok(r['Authors'])]
    rows.sort(key=lambda r: (not CATHOLIC.search(r['Subjects'] + ' ' + r['Bookshelves']), int(r['Text#'])))
    held = [r for r in rows if int(r['Text#']) % HOLDOUT_EVERY == 0]
    train = [r for r in rows if int(r['Text#']) % HOLDOUT_EVERY != 0][:n]
    return train, held[:max(8, n // 12)]


def body(raw):
    t = raw.decode('utf-8', errors='replace')
    a = re.search(r'\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG.*?\*\*\*', t)
    b = re.search(r'\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG', t)
    return t[a.end():b.start() if b else len(t)] if a else t


def words_of(n, cache):
    f = cache / f'pg{n}.txt'
    if not f.exists():
        try:
            f.write_bytes(get(TEXT.format(n=n)))
        except Exception as e:  # a book that will not download is skipped, not fatal
            print(f'skip {n}: {e}', file=sys.stderr)
            return None
    return collections.Counter(fold(w) for w in WORD.findall(body(f.read_bytes())) if len(w) > 1 or w in 'aeoyàù')


def hunspell(lang, root):
    from spylls.hunspell import Dictionary
    sys.path.insert(0, str(ROOT / 'tools'))
    import transcribe_scan as T
    rel = T.HUNSPELL[lang]
    return Dictionary.from_files(str(Path(root) / rel)).lookup


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--lang', default='es,fr,it,de,pt')
    ap.add_argument('--per-lang', default='')
    ap.add_argument('--cache', default='/tmp/pg-period')
    ap.add_argument('--out', default=str(ROOT / 'tools/lang'))
    ap.add_argument('--min-books', type=int, default=3)
    ap.add_argument('--eval', metavar='HUNSPELL_DIR', help='score the held-out books against Hunspell (needs spylls)')
    a = ap.parse_args()
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    per = dict(PER_LANG); per.update({k: int(v) for k, v in (x.split('=') for x in a.per_lang.split(',') if x)})
    rows = list(csv.DictReader(io.StringIO(get(CATALOG).decode('utf-8'))))
    man_path = out / 'period-manifest.json'
    man = json.loads(man_path.read_text()) if man_path.exists() else {}
    for lang in a.lang.split(','):
        train, held = choose(rows, lang, per[lang])
        with ThreadPoolExecutor(8) as ex:
            counts = [c for c in ex.map(lambda r: words_of(r['Text#'], cache), train) if c]
            hcounts = [c for c in ex.map(lambda r: words_of(r['Text#'], cache), held) if c]
        books = collections.Counter()
        for c in counts:
            books.update(c.keys())
        forms = sorted(w for w, k in books.items() if k >= a.min_books)
        (out / f'{lang}-period.txt').write_text('\n'.join(forms) + '\n', encoding='utf-8')
        entry = {'books': len(counts), 'forms': len(forms), 'minBooks': a.min_books, 'heldOutBooks': len(hcounts),
                 'source': 'Project Gutenberg public-domain books, authors died 1928 or earlier; word forms only'}
        if a.eval:
            hs = hunspell(lang, a.eval)
            S = set(forms)
            tot = h = p = either = 0
            for c in hcounts:
                for w, k in c.items():
                    tot += k
                    ih, ip = bool(hs(w)), w in S
                    h += k * ih; p += k * ip; either += k * (ih or ip)
            entry['heldOut'] = {'tokens': tot, 'hunspell': round(h / tot, 4), 'periodList': round(p / tot, 4), 'either': round(either / tot, 4)}
        print(lang, entry)
        man[lang] = entry
    man_path.write_text(json.dumps(man, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
