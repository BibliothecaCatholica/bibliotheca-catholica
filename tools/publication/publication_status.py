#!/usr/bin/env python3
"""Check every hosted edition against docs/PUBLICATION-STANDARD.md and write docs/PUBLICATION-STATUS.md.

    python3 tools/publication/publication_status.py            # write the dated snapshot
    python3 tools/publication/publication_status.py --print    # show the counts only; write nothing

It reads the built data and work pages as they stand (run after `npm run build`). It changes nothing else. The table is
a snapshot, not a CI gate: a new book does not fail the build for being unpolished.
"""
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # in a subfolder: tools/*.py feed the build id, and this is not a build step
OUT = ROOT / 'docs/PUBLICATION-STATUS.md'
READ_GATE = 0.995
ITEMS = [('structure', 'Structured text'), ('map', 'Chapter map'), ('pages', 'Chapter pages'), ('about', 'About note'),
         ('epub', 'EPUB'), ('print', 'Print edition'), ('cover', 'Cover'), ('panel', 'Reading actions'),
         ('badge', 'Rights badge'), ('gate', 'Read gate')]
BADGES = ('Public domain in the USA', 'Open license', 'Permission granted')  # as edition() in scripts/rights.js
NO = '·'


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def read_gate(eid, source):
    """(cell, passed). Proofread e-texts need no read gate; anything read by OCR does."""
    rate = source.get('readRate', (source.get('readGate') or {}).get('readRate'))
    if rate is not None:
        return '%.2f%%%s' % (100 * rate, '' if rate >= READ_GATE else ' FAIL'), rate >= READ_GATE
    if source.get('kind') == 'ocr-transcription' or eid.startswith('ia-') or 'OCR' in str(source.get('method', '')):
        return 'not recorded', False
    return 'n/a', True


def rows():
    lib = load('data/library.json')
    pages = load('data/text-pages.json')['works']
    epubs = load('data/epubs.json')['epubs']
    covers = load('data/covers.json')['covers']
    structured = {}
    for p in sorted((ROOT / 'data/structured').glob('*.json')):
        d = json.loads(p.read_text(encoding='utf-8'))
        structured[d['edition']] = {'map': 'map', 'summa': 'index'}.get(d['gate'].get('mode'), 'HTML')
    out = []
    for w in sorted(lib['works'], key=lambda w: w['title'].lower()):
        page = ROOT / 'work' / w['id'] / 'index.html'
        html = page.read_text(encoding='utf-8') if page.exists() else ''
        for e in w['editions']:
            if not e.get('text') or e.get('retired'):
                continue
            eid = e['id']
            t = pages.get(w['id'])
            t = t if t and t['edition'] == eid else None
            built = bool(t) and all((ROOT / 'work' / w['id'] / ('story' if t['kind'] == 'story' else 'ch') / x['slug'] / 'index.html').exists() for x in t['items'])
            designed = bool(t) and 'partD' in t
            about = designed and bool(t['partD'].get('about'))
            source_file = ROOT / 'data/sources' / (eid + '.json')
            source = json.loads(source_file.read_text(encoding='utf-8')) if source_file.exists() else {}
            gate_cell, gate_ok = read_gate(eid, source)
            badge = bool(e.get('checked')) and str(e.get('rights', '')).startswith(BADGES)
            panel = 'ways-open' in html and '/#/read/%s/%s"' % (w['id'], eid) in html
            yes = lambda b: ('yes' if b else NO, bool(b))
            cells = {'structure': (structured.get(eid, NO), eid in structured), 'map': yes(t), 'pages': yes(built),
                     'about': yes(about) if about or not w.get('about') else ('work only', False), 'epub': yes(eid in epubs),
                     'print': yes(designed), 'cover': yes(eid in covers), 'panel': yes(panel), 'badge': yes(badge),
                     'gate': (gate_cell, gate_ok)}
            out.append((eid, w['title'], cells))
    return out


def render(data, today):
    n = len(data)
    complete = [r for r in data if all(ok for _, ok in r[2].values())]
    lines = ['# Publication status', '',
             'Snapshot of %s, written by `tools/publication/publication_status.py` from the built site. Do not edit by hand; run the script again.' % today,
             'The checklist is [PUBLICATION-STANDARD](PUBLICATION-STANDARD.md).', '',
             '**%d of %d hosted editions pass every item.**' % (len(complete), n), '',
             '| Item | Pass | Missing |', '|---|---|---|']
    for key, name in ITEMS:
        good = sum(1 for r in data if r[2][key][1])
        lines.append('| %s | %d | %d |' % (name, good, n - good))
    lines += ['', '| Edition | Work | ' + ' | '.join(name for _, name in ITEMS) + ' | Gaps |',
              '|---|---|' + '---|' * (len(ITEMS) + 1)]
    for eid, title, cells in data:
        lines.append('| %s | %s | %s | %d |' % (eid, title.replace('|', '/'), ' | '.join(cells[k][0] for k, _ in ITEMS),
                                               sum(1 for _, ok in cells.values() if not ok)))
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    text = render(rows(), datetime.date.today().isoformat())
    if '--print' in sys.argv:
        print(text.split('\n| Edition |')[0])
    else:
        OUT.write_text(text, encoding='utf-8', newline='\n')
        print('wrote', OUT.relative_to(ROOT).as_posix())
