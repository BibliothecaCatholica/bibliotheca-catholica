#!/usr/bin/env python3
"""Check the reference files (data/reference/; design: docs/REFERENCE-FILES.md).

Two modes:

    python3 tools/reference/check_reference.py --source ce1913-wikisource=DIR
        Full check, run on Paladin where the downloaded source is kept (never in this repository). The source file's
        SHA-256 must match the register; then every entry's canonical form and every variant, and every Latin form,
        must occur letter for letter in the text of the page it cites, at the cited revision. Writes
        data/reference/build/check.json with the SHA-256 of each checked file. Any miss fails.

    python3 tools/reference/check_reference.py
        The check CI runs (no network, no source): register, schema, ids, and that build/check.json records a clean
        full check of exactly the committed files.
"""
import csv, hashlib, json, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'data/reference'
FILES = ['persons.json', 'latin/forms.tsv']
NEVER = re.compile(r'catholicsaints|saints-days|newadvent\.org/cathen', re.I)
WORDCH = 'A-Za-zÀ-ÿæœÆŒſ'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def register():
    reg = json.loads((REF / 'sources.json').read_text(encoding='utf-8'))
    out = {}
    for s in reg['sources']:
        for k in ('id', 'title', 'url', 'licence', 'takes', 'domains', 'approved', 'file_sha256'):
            assert s.get(k), (s.get('id'), 'register entry lacks', k)
        assert not NEVER.search(json.dumps(s)), (s['id'], 'a source that is never allowed')
        assert s['approved'].get('by') == 'owner' and s['approved'].get('date'), (s['id'], 'not approved by the owner')
        out[s['id']] = s
    return out


def persons():
    return json.loads((REF / 'persons.json').read_text(encoding='utf-8'))['entries']


def latin():
    with open(REF / 'latin/forms.tsv', encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def structure(reg):
    ps = persons()
    ids = [p['id'] for p in ps]
    assert ids == sorted(ids) and len(ids) == len(set(ids)), 'persons.json ids must be unique and sorted'
    for p in ps:
        assert p['domain'] == 'persons' and p['canonical'].strip(), p['id']
        assert p['sources'] and all(s['src'] in reg and s.get('loc') and s.get('revid') for s in p['sources']), p['id']
        assert 'persons' in reg[p['sources'][0]['src']]['domains'], p['id']
        for v in p['variants']:
            assert v['form'].strip() and v['src'] in reg and v.get('loc') and v.get('revid'), (p['id'], v)
            assert v['type'] in ('spelling', 'language', 'printed', 'abbreviation', 'inflection'), (p['id'], v)
    rows = latin()
    forms = [r['form'] for r in rows]
    assert forms == sorted(forms) and len(forms) == len(set(forms)), 'latin/forms.tsv forms must be unique and sorted'
    for r in rows:
        assert r['source_id'] in reg and 'latin' in reg[r['source_id']]['domains'] and r['locator'] and r['revid'], r
    return ps, rows


def strings(ps, rows):
    """(source id, page, revid, string, whole word?) for everything that must be found in a source."""
    for p in ps:
        s = p['sources'][0]
        yield s['src'], s['loc'].split('#')[0], s['revid'], p['canonical'], False
        if p.get('forenames'):
            yield s['src'], s['loc'].split('#')[0], s['revid'], p['forenames'], False
        for v in p['variants']:
            yield v['src'], v['loc'].split('#')[0], v['revid'], v['form'], False
    for r in rows:
        yield r['source_id'], r['locator'], int(r['revid']), r['form'], True


def full(sources):
    sys.path.insert(0, str(ROOT / 'tools/reference'))
    import ce1913  # noqa: E402
    reg = register()
    ps, rows = structure(reg)
    readers = {'ce1913-wikisource': ce1913}
    texts, files = {}, {}
    for sid, d in sources.items():
        f = Path(d) / reg[sid]['file']
        assert sha(f) == reg[sid]['file_sha256'], (sid, 'downloaded file differs from the register')
        texts[sid] = {p['title']: (p['revid'], readers[sid].page_text(p)) for p in readers[sid].pages(d)
                      if (p.get('quality') or 0) >= readers[sid].MIN_QUALITY}
        t = Path(d) / reg[sid]['titles_file']
        assert sha(t) == reg[sid]['titles_sha256'], (sid, 'title list differs from the register')
        texts[sid].update({r['title']: (r['revid'], r['title']) for r in readers[sid].titles(d)})
    misses, n = [], 0
    for sid, page, revid, s, whole in strings(ps, rows):
        n += 1
        got = texts[sid].get(page)
        if not got or got[0] != revid:
            misses.append((sid, page, revid, s, 'page or revision not in the download')); continue
        found = re.search(f'(?<![{WORDCH}]){re.escape(s)}(?![{WORDCH}])', got[1]) if whole else s in got[1]
        if not found:
            misses.append((sid, page, revid, s, 'not found on the page'))
    rec = {'checked': time.strftime('%Y-%m-%d'), 'strings': n, 'misses': len(misses),
           'sources': {sid: reg[sid]['file_sha256'] for sid in sources},
           'files': {f: sha(REF / f) for f in FILES},
           'persons': len(ps), 'personVariants': sum(len(p['variants']) for p in ps), 'latinForms': len(rows)}
    (REF / 'build').mkdir(exist_ok=True)
    (REF / 'build/check.json').write_text(json.dumps(rec, indent=1) + '\n', encoding='utf-8')
    for m in misses[:20]:
        print('MISS', m)
    print(json.dumps(rec))
    return not misses


def ci():
    reg = register()
    structure(reg)
    rec = json.loads((REF / 'build/check.json').read_text(encoding='utf-8'))
    assert rec['misses'] == 0, 'the last full check had misses'
    for f in FILES:
        assert rec['files'].get(f) == sha(REF / f), (f, 'changed since the last full check: run it again on Paladin')
    for sid, h in rec['sources'].items():
        assert reg[sid]['file_sha256'] == h, (sid, 'register and check disagree on the source file')
    return True


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--source':
        ok = full(dict(a.split('=', 1) for a in args[1:]))
    else:
        ok = ci()
    sys.exit(0 if ok else 1)
