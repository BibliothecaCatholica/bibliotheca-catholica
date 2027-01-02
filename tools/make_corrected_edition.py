#!/usr/bin/env python3
"""Make a corrected edition (`<id>-r2`) of one of our own scan transcriptions, from a text corrected against page images.

    python3 tools/make_corrected_edition.py <edition> <corrected.txt> <count> [--date 2026-12-23] [--reader-note TEXT]

Rule 12 (loosened December 22, 2026) lets a corrected word be read off the page image under the checks in
docs/PROJECT-RULES.md; hosted bytes never change, so the corrected text is a new edition listed first in its work and the
old edition is kept, retired, with `replacedBy`. The tool:
  1. writes data/texts/<edition>-r2.txt (the corrected text, with one added header paragraph naming what it corrects);
  2. writes data/sources/<edition>-r2.json (the old record, plus `correctedFrom` and `pageCorrections`);
  3. edits data/library.json: the new edition first, the old one retired;
  4. renames the edition in the chapter specs, the Latin pairing and the tests, and moves a painted cover's art and
     listing (data/owner-cover-art.json, assets/cover-art/) to the new id.
Then `python3 tools/covers.py --build` and `npm run build` regenerate structure, covers, layout, EPUB and text pages.
"""
import re, argparse, hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_FILES = ['tools/text_pages.py', 'tools/structure_text.py', 'tools/parallel_text.py', 'tests/test_text_pages.py',
              'tests/test_parallel_text.py']
START = '*** START OF THE TRANSCRIPTION ***'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('edition')
    ap.add_argument('corrected')
    ap.add_argument('count', type=int)
    ap.add_argument('--date', default='2026-12-23')
    ap.add_argument('--how', help='one sentence saying truthfully how the changes were decided; replaces the default wording in the header, the edition note and the record')
    a = ap.parse_args()
    old_id = a.edition
    new_id = old_id[:-3] + '-r%d' % (int(old_id[-1]) + 1) if re.search(r'-r\d$', old_id) else old_id + '-r2'  # a second correction of an -r2 edition is -r3
    nw = '1 word was' if a.count == 1 else '%d words and marks were' % a.count
    lib = json.loads((ROOT / 'data/library.json').read_text())
    old = work = None
    for w in lib['works']:
        for e in w['editions']:
            if e['id'] == old_id:
                work, old = w, e
    assert old and not old.get('retired'), old_id + ' is not a live edition'
    place = work['editions'].index(old)  # normally 0; a work whose first edition is another text keeps that order
    text = Path(a.corrected).read_text(encoding='utf-8')
    start = START if START in text else next((l for l in text.split('\n') if l.startswith('*** START OF THE HOSTED TEXT')), None)  # Gutenberg-derived texts carry this marker instead
    assert start, old_id + ': no start marker'
    note = ('Corrected edition (%s): replaces %s. %s corrected against the page images of the same scan, '
            'each confirmed because a Tesseract reading and an AI reading of the page image agreed, or two separate AI readings agreed, and the earlier edition is kept as a retired edition so that earlier links and '
            'reader notes still open it. Not a manual proofread.\n\n' % (a.date, old_id, nw))
    if a.how:
        note = ('Corrected edition (%s): replaces %s. %s The earlier edition is kept as a retired edition so that earlier links and '
                'reader notes still open it. Not a manual proofread.\n\n' % (a.date, old_id, a.how))
    text = text.replace(start, note + start, 1)
    data = text.encode('utf-8')
    sha = hashlib.sha256(data).hexdigest()
    (ROOT / ('data/texts/%s.txt' % new_id)).write_bytes(data)
    src = json.loads((ROOT / ('data/sources/%s.json' % old_id)).read_text())
    rec = dict(src, id=new_id, text='data/texts/%s.txt' % new_id, sha256=sha, bytes=len(data), checked=a.date)
    rec['correctedFrom'] = {'edition': old_id, 'text': old['text'], 'sha256': old['sha256'],
                            'note': 'The earlier edition, kept unchanged as the retired edition.'}
    rec['pageCorrections'] = {'count': a.count, 'date': a.date,
                              'method': 'Words read off the page images of the same scan (rule 12, loosened December 22, 2026): Tesseract and an AI reader, or two separate AI readers, agreed; where they did not, the printed text stands. Ledger: docs/research/page-corrections-2026-12-24/%s.json.' % old_id}
    if a.how:
        rec['pageCorrections']['method'] = a.how
    (ROOT / ('data/sources/%s.json' % new_id)).write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n')
    ne = {k: v for k, v in old.items() if k not in ('retired',)}
    label = re.sub(r'(?:, corrected)+$', '', re.sub(r' \(retired[^)]*\)$', '', old['label']))
    ne.update({'id': new_id, 'label': label + ', corrected', 'checked': a.date, 'text': 'data/texts/%s.txt' % new_id, 'sha256': sha,
               'note': (old.get('note') or '').strip() + ' Corrected edition (%s): replaces %s; %s corrected against the page images of the same scan (a Tesseract reading and an AI reading of the page image agreed, or two separate AI readings agreed).' % (a.date, old_id, nw.replace(' were', '').replace(' was', ''))})
    if a.how:
        ne['note'] = (old.get('note') or '').strip() + ' Corrected edition (%s): replaces %s. %s' % (a.date, old_id, a.how)
    if old.get('editionCredit'):
        ne['editionCredit'] = re.sub(r'(?: and corrected)+$', '', old['editionCredit']) + ' and corrected'
    old['label'] += ' (retired; replaced by the corrected edition)'
    old['retired'] = {'date': a.date, 'replacedBy': new_id,
                      'reason': 'Replaced by the corrected edition, checked against the page images of the same scan. Kept so that earlier links and reader notes still open it.'}
    old.pop('editionCredit', None)
    work['editions'].insert(place, ne)
    (ROOT / 'data/library.json').write_text(json.dumps(lib, indent=2, ensure_ascii=False) + '\n')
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
    oa = ROOT / 'data/owner-cover-art.json'
    d = json.loads(oa.read_text())
    if old_id in d['editions']:
        d['editions'][new_id] = d['editions'][old_id]
        oa.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
        shutil.copy(ROOT / ('assets/cover-art/%s.jpg' % old_id), ROOT / ('assets/cover-art/%s.jpg' % new_id))
    sw = ROOT / 'data/saints-words.json'
    s = sw.read_text()
    s2 = s.replace('"edition": "%s"' % old_id, '"edition": "%s"' % new_id)
    if s2 != s:
        sw.write_text(s2)
    print(new_id, sha[:12], a.count)


if __name__ == '__main__':
    main()
