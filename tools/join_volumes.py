#!/usr/bin/env python3
"""Join the volumes of one work, hosted as separate Bibliotheca Catholica editions, into one edition (December 20, 2026).

    python3 tools/join_volumes.py            # writes the files, prints what changed
    python3 tools/join_volumes.py --check    # dry run

The City of God was hosted as two editions of one work (volume I, volume II), and every reader of the chapter maps
(work page, chapter pages, search, EPUB) follows one mapped edition per work, so the second volume could have no
chapter map and each volume had its own EPUB. The joined edition holds both volumes in one file: a short preamble, then
the text of each volume between its START and END markers, byte for byte and in order, then one END marker. No word is
added, removed or changed. The volumes stay as retired editions (the corrected-editions rule), so earlier links and
reader notes still open them, and the joined source record names each volume's file, checksum, printing and comparison.
"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = re.compile(r'\*\*\* START OF THE HOSTED TEXT: [^\n]*\*\*\*[ \t]*\n')
END = re.compile(r'\n*\*\*\* END OF THE HOSTED TEXT: [^\n]*\*\*\*')
JOINS = {
    'city-of-god': dict(new='pg-45304-45305-r2', volumes=['pg-45304-r2', 'pg-45305-r2'], date='2026-12-20',
                        label='Bibliotheca Catholica edition, both volumes (Edinburgh: T. & T. Clark, 1871; volume I from the 1913 reprint)',
                        source_title='The City of God'),
}


def build(work_id, spec, lib, check):
    work = next(w for w in lib['works'] if w['id'] == work_id)
    eds = {e['id']: e for e in work['editions']}
    new = spec['new']
    assert new not in eds, new + ' is already in the library'
    vols, bodies = [], []
    for vid in spec['volumes']:
        e = eds[vid]
        assert e.get('text') and not e.get('retired'), vid + ' is not a live hosted edition'
        raw = (ROOT / e['text']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == e['sha256'], vid + ': text changed'
        t = raw.decode('utf-8')
        s, x = START.search(t), END.search(t)
        assert s and x and s.end() < x.start(), vid + ': no START or END marker'
        body = t[s.end():x.start()].strip('\n')
        src = json.loads((ROOT / ('data/sources/%s.json' % vid)).read_text())
        vols.append(dict(edition=vid, text=e['text'], sha256=e['sha256'], bodySha256=hashlib.sha256(body.encode('utf-8')).hexdigest(),
                         words=len(body.split()), printing=src['iaWitness']['publisher'], iaWitness=src['iaWitness'],
                         collation=src['collation'], derivedFrom=src['derivedFrom']))
        bodies.append(body)
    title, author = work['title'], work['author']
    T = title.upper()
    names = ['volume %s with the printing (%s) in the Internet Archive scan %s, which agrees with them at %.1f%%'
             % ('I' * (k + 1), v['printing'], v['iaWitness']['identifier'], 100 * v['collation']['agreement']) for k, v in enumerate(vols)]
    head = [T, '', 'By ' + author, '', 'Public domain in the USA.', '',
            'Bibliotheca Catholica edition, both volumes in one text. The words were compared, ' + '; '.join(names)
            + '. The comparisons and the electronic texts this edition began from are recorded in its provenance file.', '',
            '*** START OF THE HOSTED TEXT: %s ***' % T, '']
    text = '\n'.join(head) + '\n\n\n\n'.join(bodies) + '\n\n*** END OF THE HOSTED TEXT: %s ***\n' % T
    data = text.encode('utf-8')
    sha = hashlib.sha256(data).hexdigest()
    # every character of each volume is in the joined text, in order
    at = 0
    for b in bodies:
        at = text.index(b, at) + len(b)
    if check:
        print(new, 'ok', sum(v['words'] for v in vols), 'words from', len(vols), 'volumes')
        return
    (ROOT / ('data/texts/%s.txt' % new)).write_bytes(data)
    first = eds[spec['volumes'][0]]
    record = {
        'id': new, 'kind': 'public-domain-text', 'title': spec['source_title'], 'author': author, 'rights': first['rights'],
        'rightsBasis': 'pd-date', 'sourceName': 'Bibliotheca Catholica edition', 'sourceUrl': vols[0]['iaWitness']['url'],
        'sourcePage': 'https://bibliothecacatholica.com/credits/#ed-' + new,
        'sourceFileSha256': hashlib.sha256(''.join(v['sha256'] for v in vols).encode()).hexdigest(),
        'sourceFileNote': 'sourceFileSha256 is the SHA-256 of the volumes\' text checksums joined in order; each volume is pinned in `volumes`.',
        'joinedFrom': 'tools/join_volumes.py: the text of each volume between its START and END markers, byte for byte and in order.',
        'volumes': vols,
        'collation': {'agreement': round(sum(v['collation']['agreement'] * v['words'] for v in vols) / sum(v['words'] for v in vols), 4),
                      'sourceWords': sum(v['collation']['sourceWords'] for v in vols),
                      'note': 'Word-weighted mean of the volumes\' own comparisons; each volume\'s figures and scan are in `volumes`.'},
        'iaWitness': vols[0]['iaWitness'],
        'sourceNotice': json.loads((ROOT / ('data/sources/%s.json' % spec['volumes'][0])).read_text())['sourceNotice'],  # the first volume's own title pages, which open the joined text
        'sha256': sha, 'bytes': len(data), 'checked': spec['date'],
    }
    (ROOT / ('data/sources/%s.json' % new)).write_text(json.dumps(record, indent=1, ensure_ascii=False) + '\n')
    entry = {k: v for k, v in first.items() if k not in ('id', 'label', 'note', 'sourceTitle', 'text', 'sha256', 'checked', 'editionCredit', 'source')}
    entry = dict({'id': new, 'label': spec['label']}, **entry)
    entry.update({
        'source': 'https://bibliothecacatholica.com/credits/#ed-' + new, 'checked': spec['date'],
        'note': 'Both volumes (Books I–XXII) of the Edinburgh T. & T. Clark translation, 1871, in one text. Bibliotheca Catholica edition. '
                'The two volumes were hosted as separate editions; they are joined here without changing a word, and both are kept as '
                'retired editions so that earlier links and reader notes still open them.',
        'sourceTitle': spec['source_title'], 'text': 'data/texts/%s.txt' % new, 'sha256': sha,
        'editionCredit': 'Bibliotheca Catholica edition, checked against the printings (' + '; '.join(v['printing'] for v in vols) + ')',
    })
    for e in work['editions']:
        if e['id'] in spec['volumes']:
            e['label'] += ' (retired; joined into the edition with both volumes)'
            e['retired'] = {'date': spec['date'], 'replacedBy': new,
                            'reason': 'The two volumes are now one edition, so the whole work has one chapter map and one EPUB. Kept so that earlier links and reader notes still open it.'}
        elif e.get('retired') and e['retired'].get('replacedBy') in spec['volumes']:
            e['retired']['replacedBy'] = new
    work['editions'].insert(0, entry)
    print(new, sha[:12], len(data), 'bytes')


def main(args):
    check = '--check' in args
    p = ROOT / 'data/library.json'
    lib = json.loads(p.read_text())
    for work_id, spec in JOINS.items():
        build(work_id, spec, lib, check)
    if not check:
        p.write_text(json.dumps(lib, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
