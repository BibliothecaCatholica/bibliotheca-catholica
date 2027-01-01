#!/usr/bin/env python3
"""Search inside the hosted texts: build the static, sharded word index for /search-texts/ (part of `npm run build`).

The index holds positions, never passages. For each word it lists the paragraphs (blank-line blocks of the hosted TXT,
numbered exactly as `splitText()` in scripts/library.js numbers them, so block N is the reader's `reading-p-N`) that
contain it. The page takes each snippet from the hosted TXT itself (this site's copy under data/texts/, the bytes indexed
here), so the index never becomes a second copy of the texts, and no text byte changes. Cloudflare Pages answers a
byte-range request with the whole file, so the page fetches a book's TXT whole, only for the books it shows snippets from.

Output (generated, ignored by git, rebuilt on deploy like `pagefind/`), under data/search/:
  manifest.json     the editions searched (work, title, author, edition line, TXT path, paragraph count), the shard
                    count, the ignored common words, and a fingerprint of every input
  t/<nnn>.json      word shards: {word: postings}; a word's shard is fnv1a(word) % the manifest's shard count, so a query loads one
                    shard per word. Postings: "<edition>:<block>,<delta>,<delta>;<edition>:..." in base 36.
  h/<edition>.json  the edition's headings: [first block, label, chapter page path, last block of that page]

The build is skipped when the fingerprint (tool version, each hosted TXT's SHA-256, the chapter maps, and the
edition list) matches data/search/manifest.json, so the index regenerates only when the hosted texts change.

    python3 tools/build_text_search.py            build (or skip when nothing changed)
    python3 tools/build_text_search.py --force    rebuild
    python3 tools/build_text_search.py --sizes    print the index sizes (raw and gzip)
    python3 tools/build_text_search.py --query '"the ethics of elfland"'   try a search
"""
import gzip
import hashlib
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/search'
VERSION = 2          # bump when the tokenizer, postings format, or file layout changes
SHARDS = 512         # the fewest word shards; a query loads one per distinct word
SHARD_BYTES = 48_000 # shards double (512, 1024, ...) until the mean shard is under this, so a query's download stays level as the library grows
# Paragraph splitting: the same rule as splitText() in scripts/library.js and split_text() in tools/build_text_pages.py.
SEP = re.compile(r'\n\s*\n')
START = re.compile(r'\*\*\* ?START OF (THE |THIS )?(PROJECT GUTENBERG|HOSTED TEXT|TRANSCRIPTION)', re.I)
END = re.compile(r'\*\*\* ?END OF (THE |THIS )?(PROJECT GUTENBERG|HOSTED TEXT|TRANSCRIPTION)', re.I)
# The reader's fallback headings (read() in scripts/library.js) for editions without a chapter map.
HEAD = re.compile(r'^(BOOK|CHAPTER|CANTO|PART)\s+([IVXLCDM]+|\d+)([. :\n]|$)', re.I)
ITEMS = re.compile(r'\s[IVXLC]+\.\s|\ufffd', re.I)   # a second numbered item after the heading's own: a contents line
CONTENTS = re.compile(r'\.\.|\s\d+\s*$|\n\s*(BOOK|CHAPTER|CANTO|PART)\b', re.I)   # a contents line: leader dots or a page number
# Words too common to index. A query skips them when looking words up; a quoted phrase is still checked word for word
# against the paragraph's own text, so "the city of God" finds that phrase. Mirror: STOP in scripts/text-search.js
# comes from manifest.json, so the list lives here only.
STOP = sorted(set('''
a about above after again against all am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers herself him
himself his how i if in into is it its itself just me more most my myself no nor not now of off on once only or other
our ours ourselves out over own same she should so some such than that the their theirs them themselves then there these
they this those through to too under until up upon very was we were what when where which while who whom why will with
would you your yours yourself yourselves thee thou thy thine ye unto hath doth shall may also
ad cum de est et in non per quae qui quod se sed sunt ut
'''.split()))
FOLD = {'ł': 'l', 'Ł': 'L', 'ø': 'o', 'Ø': 'O', 'đ': 'd', 'Đ': 'D', 'ð': 'd', 'Ð': 'D', 'þ': 'th', 'Þ': 'Th', 'æ': 'ae',
        'Æ': 'Ae', 'œ': 'oe', 'Œ': 'Oe', 'ß': 'ss', 'ı': 'i', 'ħ': 'h', 'Ħ': 'H'}
FOLD_RE = re.compile('[' + ''.join(FOLD) + ']')
WORD = re.compile(r'[^\W_]+')
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'


def norm(s):
    """Fold a string for matching: the letters scripts/search.js folds, then accents dropped, then lower case.
    Mirror: norm() in scripts/text-search.js."""
    s = FOLD_RE.sub(lambda m: FOLD[m.group(0)], s)
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if not unicodedata.category(c).startswith('M')).lower()


def words(s):
    """Index words of a string: runs of letters and digits after norm(), two characters or more."""
    return [w for w in WORD.findall(norm(s)) if len(w) > 1]


def fnv1a(word):
    """32-bit FNV-1a over the word's code points. Mirror: fnv() in scripts/text-search.js."""
    h = 0x811c9dc5
    for c in word:
        h ^= ord(c)
        h = (h * 0x01000193) & 0xffffffff
    return h


def b36(n):
    if n == 0:
        return '0'
    out = ''
    while n:
        n, r = divmod(n, 36)
        out = B36[r] + out
    return out


def split_blocks(data):
    """TXT bytes -> the reader's paragraphs (splitText() in scripts/library.js: carriage returns dropped, blank-line
    blocks, trimmed, empty ones dropped). A byte-order mark is dropped first, as the browser's r.text() does."""
    return [p.strip() for p in SEP.split(data.decode('utf-8-sig').replace('\r', '')) if p.strip()]


def body_range(blocks):
    """Index only the text itself: after a START marker and before an END marker when the file has them."""
    lo, hi = 0, len(blocks)
    for i, b in enumerate(blocks):
        if START.search(b):
            lo = i + 1
        elif END.search(b) and i >= lo:
            hi = i
            break
    return lo, hi


def hosted_editions(lib):
    """Every hosted, current edition, in a stable order (by edition id): retired files are served but not searched."""
    eds = [(w, e) for w in lib['works'] for e in w['editions'] if e.get('text') and not e.get('retired')]
    return sorted(eds, key=lambda we: we[1]['id'])


def chapter_maps():
    """data/text-pages.json: designed editions' chapter or story pages, so a hit links to its chapter page."""
    p = ROOT / 'data/text-pages.json'
    return json.loads(p.read_text(encoding='utf-8'))['works'] if p.exists() else {}


def fingerprint(eds, maps):
    h = hashlib.sha256()
    h.update(json.dumps([VERSION, SHARDS, SHARD_BYTES, STOP], separators=(',', ':')).encode())
    for w, e in eds:
        h.update(json.dumps([w['id'], e['id'], e['text'], e.get('sha256')], separators=(',', ':')).encode())
    for wid in sorted(maps):
        d = maps[wid]
        h.update(json.dumps([wid, d['edition'], d['kind'], [[x['slug'], x['num'], x['title'], x['heading'], x['end']]
                                                           for x in d['items']]], separators=(',', ':')).encode())
    return h.hexdigest()


def part_label(d, x):
    """"Chapter II. The Maniac"; a title that already names its number ("Book I") stands alone. Mirror: partLabel() in
    scripts/cite.js and cite_attrs() in tools/build_static.py."""
    noun, num, title = d.get('noun') or '', x['num'], x['title']
    if re.fullmatch(r'[0-9]+|[IVXLC]+', num):
        lead = noun + ' ' + num
        return title if norm(title).startswith(norm(lead)) else lead + '. ' + title
    return title if num == title or norm(title).startswith(norm(num)) else num + '. ' + title


def edition_heads(w, e, blocks, maps):
    """[(first_block, label, page)] in block order: the chapter map's parts (page = their chapter page path) or, for
    other editions, the reader's own fallback headings."""
    d = maps.get(w['id'])
    if d and d['edition'] == e['id']:
        return [(x['heading'], part_label(d, x), 'work/' + w['id'] + '/' + d['kind'] + '/' + x['slug'] + '/', x['end'])
                for x in d['items']]
    out = []
    for i, b in enumerate(blocks):
        # a heading is one or two short lines; a block of several (a table of contents) is not
        m = HEAD.match(b)
        if m and len(b) < 140 and b.count('\n') < 2 and not CONTENTS.search(b) and not ITEMS.search(b[m.end():]):
            out.append((i, re.sub(r'\s+', ' ', b).rstrip('.'), None, None))
    return out


def build(force=False, out=None, only=None):
    """Build the index into `out` (default data/search/). `only`: a set of edition ids, for tests."""
    out = Path(out) if out else OUT
    lib = json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))
    eds = [we for we in hosted_editions(lib) if only is None or we[1]['id'] in only]
    maps = chapter_maps()
    fp = fingerprint(eds, maps)
    man_path = out / 'manifest.json'
    sys.path.insert(0, str(ROOT / 'tools'))
    import credits_page as CP
    meta = [{'w': w['id'], 'e': e['id'], 't': w['title'], 'a': w.get('author', ''), 'l': CP.display_label(e),
             'c': CP.clean_credit(e.get('editionCredit', '')), 'x': '/' + e['text']} for w, e in eds]
    if not force and man_path.exists():
        old = json.loads(man_path.read_text(encoding='utf-8'))
        if old.get('fp') == fp:
            old['eds'] = [dict(m, n=o['n'], r=o['r']) for m, o in zip(meta, old['eds'])]  # titles may change without a rebuild
            man_path.write_text(json.dumps(old, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
            print('text search: unchanged (%d editions); index kept' % len(eds))
            return old
    if out.exists():
        shutil.rmtree(out)
    (out / 't').mkdir(parents=True)
    (out / 'h').mkdir()
    post = {}   # word -> {edition index: [blocks]}
    for k, (w, e) in enumerate(eds):
        data = (ROOT / e['text']).read_bytes()
        if e.get('sha256') and hashlib.sha256(data).hexdigest() != e['sha256']:
            sys.exit('text search: %s does not match its sha256 in data/library.json' % e['text'])
        blocks = split_blocks(data)
        lo, hi = body_range(blocks)
        meta[k]['n'] = len(blocks)
        meta[k]['r'] = [lo, hi]
        for i in range(lo, hi):
            for word in set(words(blocks[i])):
                if word in STOP_SET:
                    continue
                post.setdefault(word, {}).setdefault(k, []).append(i)
        heads = [[h[0], h[1]] + ([h[2], h[3]] if h[2] else []) for h in edition_heads(w, e, blocks, maps)]
        (out / 'h' / (e['id'] + '.json')).write_text(json.dumps(heads, ensure_ascii=False, separators=(',', ':')),
                                                     encoding='utf-8')
    lines = {}
    for word in sorted(post):
        parts = []
        for k in sorted(post[word]):
            bl = post[word][k]
            parts.append(b36(k) + ':' + ','.join([b36(bl[0])] + [b36(bl[j] - bl[j - 1]) for j in range(1, len(bl))]))
        lines[word] = ';'.join(parts)
    count = shard_count(sum(len(w.encode()) + len(v) + 6 for w, v in lines.items()))
    shards = [{} for _ in range(count)]
    for word, line in lines.items():
        shards[fnv1a(word) % count][word] = line
    for n, sh in enumerate(shards):
        (out / 't' / ('%03d.json' % n)).write_text(json.dumps(sh, ensure_ascii=False, separators=(',', ':')),
                                                   encoding='utf-8')
    man = {'v': VERSION, 'fp': fp, 'shards': count, 'stop': STOP, 'words': len(post), 'eds': meta}
    man_path.write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('text search: indexed %d editions, %d words, %d shards' % (len(eds), len(post), count))
    return man


STOP_SET = frozenset(STOP)


def shard_count(index_bytes):
    """SHARDS, doubled until the mean shard is under SHARD_BYTES. The page reads the count from the manifest."""
    n = SHARDS
    while index_bytes / n > SHARD_BYTES:
        n *= 2
    return n


def sizes(out=None):
    """Raw and gzip bytes: the manifest, the word shards, and the heading lists."""
    root = Path(out) if out else OUT
    def tally(files):
        raw = gz = 0
        big = (0, '')
        for f in files:
            b = f.read_bytes()
            raw += len(b)
            g = len(gzip.compress(b, 9))
            gz += g
            big = max(big, (g, f.relative_to(root).as_posix()))
        return raw, gz, big
    res = {}
    for name, files in (('manifest', [root / 'manifest.json']), ('shards', sorted((root / 't').glob('*.json'))),
                        ('heads', sorted((root / 'h').glob('*.json')))):
        raw, gz, big = tally(files)
        res[name] = {'files': len(files), 'raw': raw, 'gzip': gz, 'largest_gzip': big[0], 'largest': big[1]}
    return res


def unb36(s):
    out, a = [], 0
    for i, x in enumerate(s.split(',')):
        a = int(x, 36) if i == 0 else a + int(x, 36)
        out.append(a)
    return out


def query(q, out=None, limit=None):
    """Run a search against a built index, as scripts/text-search.js does: look up the uncommon words, keep the
    paragraphs that have them all, then check each quoted phrase against the paragraph in the hosted TXT.
    Returns [(edition id, block, paragraph text)] in block order per edition. For tests and the command line."""
    root = Path(out) if out else OUT
    man = json.loads((root / 'manifest.json').read_text(encoding='utf-8'))
    stop = set(man['stop'])
    phrases = [words(m) for m in re.findall(r'["“”]([^"“”]+)["“”]', q) if len(words(m)) > 1]
    look = list(dict.fromkeys(w for w in words(q) if w not in stop))
    if not look:
        return []
    acc = None
    for w in look:
        sh = json.loads((root / 't' / ('%03d.json' % (fnv1a(w) % man['shards']))).read_text(encoding='utf-8'))
        lists = {}
        for part in filter(None, sh.get(w, '').split(';')):
            k, bl = part.split(':')
            lists[int(k, 36)] = unb36(bl)
        acc = lists if acc is None else {k: sorted(set(acc[k]) & set(v)) for k, v in lists.items() if k in acc}
        acc = {k: v for k, v in acc.items() if v}
    hits = []
    for k in sorted(acc, key=lambda k: (-len(acc[k]), k)):
        ed = man['eds'][k]
        blocks = split_blocks((ROOT / ed['x'].lstrip('/')).read_bytes())
        for b in acc[k]:
            text = blocks[b]
            ws = words(text)
            if all(any(ws[i:i + len(p)] == p for i in range(len(ws) - len(p) + 1)) for p in phrases):
                hits.append((ed['e'], b, text))
                if limit and len(hits) >= limit:
                    return hits
    return hits


if __name__ == '__main__':
    if '--sizes' in sys.argv:
        print(json.dumps(sizes(), indent=1))
    elif '--query' in sys.argv:
        for e, b, t in query(sys.argv[sys.argv.index('--query') + 1], limit=10):
            print(e, b, t[:120].replace('\n', ' '))
    else:
        build(force='--force' in sys.argv)
