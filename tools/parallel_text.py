#!/usr/bin/env python3
"""Parallel (side-by-side) texts: a hosted English edition paired block by block with its Latin original.

The English TXT in data/texts/ is never touched. For each paired edition this tool:

  * keeps the Latin source's original bytes (gzip, deterministic) in data/parallel/sources/ with a record (URL, retrieval
    date, SHA-256 of the file and of the archive it came from, rights, the exact notice, and what was left out);
  * writes the Latin reading text, data/parallel/texts/<edition>-la.txt, in the same shape as the English TXT (header,
    START and END markers, one block per verse), with these two things, and only these, left out of the verses: the Glossa
    Ordinaria footnotes (\\f ... \\f*) and the square brackets that mark the passages those notes comment on. Both stay in
    the pinned original; the counts are in the record;
  * writes the alignment file, data/parallel/<edition>.json: the English TXT's checksum, the Latin TXT's checksum and
    path, and pairs [english block, latin block] by (chapter, verse). It holds no body text.

`--check` (part of `npm run build`) fails if a checksum differs, the Latin TXT is not exactly what the pinned original
yields, a verse is unpaired or paired twice, or the English verse numbers and the Latin ones differ. Where a book numbers
its verses differently in the two traditions (Ecclesiasticus 29 is one example) a pair needs an explicit entry in the
edition's VMAP, with a stated reason; none is guessed.

  python3 tools/parallel_text.py          # build
  python3 tools/parallel_text.py --check  # verify only
"""
import gzip, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAR = ROOT / 'data/parallel'

EDITIONS = {
    'ebible-dra-wisdom': {
        'work': 'book-of-wisdom-douay-rheims',
        'usfm': 'sources/ebible-latVUC-45-WIS.usfm.gz',
        'en_heading': r'^Wisdom of Solomon (\d+)$',
        'la_title': 'LIBER SAPIENTIÆ SOLOMONIS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'la_chapter': 'SAPIENTIÆ SOLOMONIS',
        'vmap': {},  # (chapter, english verse) -> (chapter, latin verse), each with a reason; none needed for Wisdom
    },
}
def sha(b):
    return hashlib.sha256(b).hexdigest()


def blocks(raw):
    """Same as splitText() in scripts/library.js: blank-line blocks, trimmed, empties dropped."""
    return [p.strip() for p in re.split(r'\n\s*\n', raw.replace('\r', '')) if p.strip()]


def latin_verses(usfm):
    """(chapter, verse) -> text, plus counts of what was left out."""
    chapter, out, notes, brackets = None, {}, 0, 0
    for line in usfm.splitlines():
        m = re.match(r'\\c (\d+)', line)
        if m:
            chapter = int(m.group(1))
            continue
        m = re.match(r'\\v (\d+) (.*)$', line)
        if not m:
            continue
        text = m.group(2)
        text, n = re.subn(r'\\f .*?\\f\*', '', text)
        notes += n
        brackets += text.count('[') + text.count(']')
        text = re.sub(r'[\[\]]', '', text)
        out[(chapter, int(m.group(1)))] = re.sub(r'\s+', ' ', text).strip()
    return out, notes, brackets


def english_verses(raw, heading_re):
    """(chapter, verse) -> block index in the English TXT."""
    chapter, out = None, {}
    for i, b in enumerate(blocks(raw)):
        h = re.match(heading_re, b)
        if h:
            chapter = int(h.group(1))
            continue
        m = re.match(r'(\d+) \S', b)
        if m and chapter:
            key = (chapter, int(m.group(1)))
            if key in out:
                raise SystemExit('English verse repeated: %s:%s' % key)
            out[key] = i
    return out


def build_latin_txt(eid, cfg, verses, rec):
    lines = [cfg['la_title'], '',
             'Latin original of the Douay-Rheims book (Clementine Vulgate)', '',
             'Source: %s (%s), reproduced below with its own notices. Glossa Ordinaria footnotes and the brackets around the passages '
             'they comment on are left out of the reading text; both remain in the pinned original (data/parallel/sources/). '
             'No words were changed. %s' % (rec['sourceName'], rec['sourcePage'], rec['sourceNotice']), '',
             '*** START OF THE HOSTED TEXT: %s ***' % cfg['la_title'], cfg['la_title'], '']
    cur = None
    for (c, v), t in sorted(verses.items()):
        if c != cur:
            cur = c
            lines += ['%s %d' % (cfg['la_chapter'], c), '']
        lines += ['%d %s' % (v, t), '']
    lines += ['*** END OF THE HOSTED TEXT: %s ***' % cfg['la_title'], '']
    return '\n'.join(lines)


def pairs_for(cfg, en, la):
    vmap = cfg['vmap']
    pairs, used = [], set()
    for key, eb in sorted(en.items()):
        lkey = vmap.get(key, key)
        if lkey not in la:
            raise SystemExit('No Latin verse for English %d:%d' % key)
        if lkey in used:
            raise SystemExit('Latin verse used twice: %d:%d' % lkey)
        used.add(lkey)
        pairs.append([eb, la[lkey], key[0], key[1]])
    extra = set(la) - used
    if extra:
        raise SystemExit('Latin verses with no English pair: %s' % sorted(extra)[:10])
    return pairs


def run(check):
    bad = []
    for eid, cfg in EDITIONS.items():
        en_raw = (ROOT / 'data/texts' / (eid + '.txt')).read_bytes()
        usfm_gz = (PAR / cfg['usfm']).read_bytes()
        usfm = gzip.decompress(usfm_gz)
        recp = PAR / cfg['usfm'].replace('.usfm.gz', '.json')
        rec = json.loads(recp.read_text())
        if rec['sha256'] != sha(usfm):
            bad.append('%s: pinned original does not match its record' % eid)
            continue
        verses, notes, brackets = latin_verses(usfm.decode('utf-8-sig'))
        en = english_verses(en_raw.decode('utf-8-sig'), cfg['en_heading'])
        txt = build_latin_txt(eid, cfg, verses, rec)
        txt_b = txt.encode('utf-8')
        lp = PAR / 'texts' / (eid + '-la.txt')
        order = [i for i, b in enumerate(blocks(txt)) if re.match(r'\d+ \S', b)]
        if len(order) != len(verses):
            bad.append('%s: Latin verse blocks do not match the verse count' % eid)
            continue
        idx = dict(zip(sorted(verses), order))
        pairs = pairs_for(cfg, en, idx)
        out = {
            'v': 1, 'edition': eid, 'work': cfg['work'], 'sha256': sha(en_raw),
            'latin': {'path': '/data/parallel/texts/%s-la.txt' % eid, 'sha256': sha(txt_b), 'label': cfg['la_label'],
                      'lang': 'la', 'source': rec['source'], 'rights': rec['rights'], 'rightsBasis': rec['rightsBasis'],
                      'record': '/data/parallel/sources/' + recp.name, 'glossaNotesLeftOut': notes, 'bracketsLeftOut': brackets},
            'pairs': [[a, b] for a, b, _, _ in pairs],
            'refs': [[c, v] for _, _, c, v in pairs],
        }
        out_s = json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n'
        ap = PAR / (eid + '.json')
        if check:
            if not lp.exists() or lp.read_bytes() != txt_b:
                bad.append('%s: Latin TXT is not what the pinned original yields (run tools/parallel_text.py)' % eid)
            if not ap.exists() or ap.read_text() != out_s:
                bad.append('%s: alignment file is out of date (English TXT or Latin TXT changed)' % eid)
        else:
            lp.parent.mkdir(parents=True, exist_ok=True)
            lp.write_bytes(txt_b)
            ap.write_text(out_s)
            print('%s: %d verses paired; %d Glossa notes and %d brackets left out of the Latin text' % (eid, len(pairs), notes, brackets))
    if bad:
        print('\n'.join(bad))
        sys.exit(1)
    if check:
        print('parallel texts OK (%d editions)' % len(EDITIONS))


if __name__ == '__main__':
    run('--check' in sys.argv)
