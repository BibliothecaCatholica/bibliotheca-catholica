#!/usr/bin/env python3
"""Make corrected `-r2` editions of eBible Douay-Rheims books from a ledger of scan-confirmed word slips.

    python3 tools/make_ebible_corrected_edition.py <ledger.json> [--date 2026-12-24] [--dry]

The ledger is {"fixes": [{"book": "kings-3", "line": 1256, "old": "tile", "new": "the", "context": "he drank of tile torrent"}, ...]}.
Each fix is one word the eBible text has wrong and BOTH Internet Archive scans (holybibletransla00denv, 1899, and
holybibletransla00soui, 1912) print the same other way. Hosted bytes never change, so each book with fixes gets a new
edition (`ebible-dra-<book>-r2`, or `-r3` when the live one is already `-r2`), listed first, and the old one is retired
with `replacedBy`. Per book the tool writes data/texts/<id>.txt and data/sources/<id>.json, edits data/library.json, and
renames the edition in the chapter specs, the Latin pairing and the tests, as tools/make_corrected_edition.py does.
"""
import argparse, hashlib, json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_FILES = ['tools/text_pages.py', 'tools/structure_text.py', 'tools/parallel_text.py', 'tests/test_text_pages.py',
              'tests/test_parallel_text.py']
START = '*** START OF THE HOSTED TEXT:'
WORD = re.compile(r"[A-Za-z]+")


def words_after(text, pos, n):
    return [w.lower() for w in WORD.findall(text[pos:pos + 200])][:n]


def apply_fixes(lines, fixes):
    """Apply each fix on its line; the word must be whole and the two words after it must match the context."""
    done = []
    for f in sorted(fixes, key=lambda f: (f['line'], f.get('order', 0))):
        i = f['line'] - 1
        ctx = [w.lower() for w in WORD.findall(f['context'])]
        k = ctx.index(f['old'].lower()) if f['old'].lower() in ctx else 0
        after = ctx[k + 1:k + 3]
        hit = None
        for m in re.finditer(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(f['old']), lines[i]):
            if words_after(lines[i], m.end(), len(after)) == after:
                hit = m
                break
        assert hit, 'no match: %r' % f
        lines[i] = lines[i][:hit.start()] + f['new'] + lines[i][hit.end():]
        done.append(f)
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ledger')
    ap.add_argument('--date', default='2026-12-24')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    fixes = json.loads(Path(a.ledger).read_text())['fixes']
    lib = json.loads((ROOT / 'data/library.json').read_text())
    live = {}
    for w in lib['works']:
        for e in w['editions']:
            if e['id'].startswith('ebible-dra-') and not e.get('retired') and w['editions'][0] is e:
                live[e['id']] = (w, e)
    by = {}
    for f in fixes:
        by.setdefault(f['book'], []).append(f)
    plan = []
    for book, fs in sorted(by.items()):
        cands = [i for i in live if i == 'ebible-dra-' + book or i == 'ebible-dra-%s-r2' % book]
        assert len(cands) == 1, (book, cands)
        plan.append((book, cands[0], fs))
    for book, old_id, fs in plan:
        w, old = live[old_id]
        new_id = old_id + '-r2' if not old_id.endswith('-r2') else old_id[:-3] + '-r3'
        n = len(fs)
        text = (ROOT / old['text']).read_text(encoding='utf-8')
        lines = text.split('\n')
        apply_fixes(lines, fs)
        body_old = text[text.index(START):]
        text2 = '\n'.join(lines)
        nw = '1 word' if n == 1 else '%d words' % n
        note = ('Corrected edition (%s): replaces %s. %s that the eBible.org transcription has wrong (letters misread, such as "tile" for "the") '
                '%s corrected where both Internet Archive scans print the same other word (Benziger Brothers, 1899, holybibletransla00denv; '
                'M. Fitzgibbon, 1912, holybibletransla00soui). No other word differs.\n\n'
                % (a.date, old_id, nw[0].upper() + nw[1:], 'is' if n == 1 else 'are'))
        text2 = text2.replace(START, note + START, 1)
        data = text2.encode('utf-8')
        sha = hashlib.sha256(data).hexdigest()
        tc = [{'old': f['old'], 'new': f['new'], 'place': '%s line %d' % (book, f['line'])} for f in sorted(fs, key=lambda f: (f['line'], f.get('order', 0)))]
        # the logged corrections, in order, must be exactly the word differences (tests/test_import_html_pages.py)
        wa, wb = WORD.findall(body_old), WORD.findall(text2[text2.index(START):])
        assert [(x, y) for x, y in zip(wa, wb) if x != y] == [(c['old'], c['new']) for c in tc], book
        assert len(wa) == len(wb)
        if a.dry:
            print(new_id, n)
            continue
        (ROOT / ('data/texts/%s.txt' % new_id)).write_bytes(data)
        src = json.loads((ROOT / ('data/sources/%s.json' % old_id)).read_text())
        rec = dict(src, id=new_id, text='data/texts/%s.txt' % new_id, sha256=sha, bytes=len(data), checked=a.date)
        rec['correctedFrom'] = old_id
        rec['typoCorrections'] = tc
        rec['typoCorrectionMethod'] = ('Each word was found by matching the words around it in both Internet Archive scans of the Douay-Rheims Bible '
                                       '(holybibletransla00denv, 1899; holybibletransla00soui, 1912); both OCR texts print the same word, which differs from the eBible text. '
                                       'Not checked against the page images. Ledger: data/sources/%s.json (typoCorrections).' % new_id)
        (ROOT / ('data/sources/%s.json' % new_id)).write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n')
        ne = {k: v for k, v in old.items() if k != 'retired'}
        label = re.sub(r', corrected$', '', re.sub(r' \(retired[^)]*\)$', '', old['label']))
        ne.update({'id': new_id, 'label': label + ', corrected', 'checked': a.date, 'text': 'data/texts/%s.txt' % new_id, 'sha256': sha,
                   'note': (old.get('note') or '').strip() + ' Corrected edition (%s): replaces %s; %s the eBible.org text has wrong %s corrected where both Internet Archive scans (1899, 1912) agree.' % (a.date, old_id, nw, 'is' if n == 1 else 'are')})
        old['label'] += ' (retired; replaced by the corrected edition)'
        old['retired'] = {'date': a.date, 'replacedBy': new_id,
                          'reason': 'Replaced by the corrected edition, in which %s misread by the eBible.org transcription %s corrected where both Internet Archive scans agree. Kept so that earlier links and reader notes still open it.' % (nw, 'is' if n == 1 else 'are')}
        w['editions'].insert(0, ne)
        for f in SPEC_FILES:
            p = ROOT / f
            if p.exists():
                s = p.read_text()
                s2 = re.sub(r"(['\"])%s\1" % re.escape(old_id), lambda m: m.group(1) + new_id + m.group(1), s)
                if s2 != s:
                    p.write_text(s2)
        par = ROOT / ('data/parallel/%s.json' % old_id)
        if par.exists():
            subprocess.run(['git', 'mv', str(par), str(ROOT / ('data/parallel/%s.json' % new_id))], check=True, cwd=ROOT)
        lat = ROOT / ('data/parallel/texts/%s-la.txt' % old_id)
        if lat.exists():
            subprocess.run(['git', 'mv', str(lat), str(ROOT / ('data/parallel/texts/%s-la.txt' % new_id))], check=True, cwd=ROOT)
        print(new_id, sha[:12], n)
    if not a.dry:
        (ROOT / 'data/library.json').write_text(json.dumps(lib, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
