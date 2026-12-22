#!/usr/bin/env python3
"""Make a Bibliotheca Catholica edition of a Project Gutenberg text, with no Gutenberg references (owner decision,
December 11 and 14, 2026: every hosted text becomes our own edition, credited to a named public-domain printing).

    python3 tools/strip_gutenberg.py pg-204 [pg-223 ...]      # writes the files, prints what changed
    python3 tools/strip_gutenberg.py --check pg-204            # dry run: reports problems only

Needs the home-PC run record docs/research/our-editions-printings-2026-12/<edition>.json (status accepted: the words
agree with a dated scan at 95% or better and the year was read from the page image). For each edition the tool:
  1. writes data/texts/<edition>-r2.txt: a short Bibliotheca Catholica preamble (no Gutenberg name), then the original
     text between the Gutenberg START and END markers, byte for byte, then an END OF THE HOSTED TEXT marker. It refuses
     a text whose body still names Gutenberg or Distributed Proofreaders (those need a hand decision);
  2. writes data/sources/<edition>-r2.json (kind public-domain-text): the scan, the agreement, the SHA-256 of the
     original Gutenberg file, and the pointer to the retained original (data/texts/<edition>.txt, the old edition);
  3. edits data/library.json: a new edition placed before the old one, which is retired with `replacedBy` so earlier
     links and reader notes still open it (the corrected-editions rule, as peo-trent-1848-r2).
It never edits an existing hosted text. Chapter specs (tools/text_pages.py, tools/structure_text.py) are renamed by
`--rename-specs`, then `npm run build` regenerates structure, EPUBs, covers and layout.
"""
import hashlib, json, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / 'docs/research/our-editions-printings-2026-12'
START = re.compile(r'\*\*\* ?START OF THE PROJECT GUTENBERG EBOOK[^\n]*\*\*\*[ \t\r]*\n')
END = re.compile(r'\*\*\* ?END OF THE PROJECT GUTENBERG EBOOK[^\n]*\*\*\*')
BAD = re.compile(r'gutenberg|distributed proofread|pgdp|\bpglaf\b', re.I)


NOTE = ('Bibliotheca Catholica edition. The earlier edition of this text, with its original header, is kept as a retired '
        'edition so that earlier links and reader notes still open it.')
OWN_FIRST_BLOCK = {'pg-12037', 'pg-32167', 'pg-62467', 'pg-62048', 'pg-64074'}  # chapter specs that start at the marker: the first line stays its own block
REMOVED = []  # paragraphs taken out of bodies in this run
TAILS = []  # (removed closing paragraph, the last words of the text that now ends the book)


def short_printing(p):
    """'New York: John Lane Company, 1911.' from the run record's longer note."""
    m = re.match(r'^(.+?, \d{4}(?: to \d{4})?)(?:[.\s(]|$)', p)
    return m.group(1) if m else p.rstrip('.')


def build(ed, lib, check):
    old = None
    for w in lib['works']:
        for e in w['editions']:
            if e['id'] == ed:
                work, old = w, e
    assert old, ed + ' is not in the library'
    assert not old.get('retired') and old.get('text'), ed + ' is not a live hosted edition'
    run = json.loads((RUNS / (ed + '.json')).read_text())
    assert run['status'] == 'accepted' or ed == 'pg-17611', ed + ' has no accepted printing'
    raw = (ROOT / old['text']).read_bytes()
    t = raw.decode('utf-8').replace('\r\n', '\n')  # line endings only; every word and character is kept
    s, e_ = START.search(t), END.search(t)
    assert s and e_, ed + ': no Gutenberg START or END marker'
    body = t[s.end():e_.start()]
    # Credit and closing lines that name Gutenberg sit in the body of some texts ("Produced by ... Distributed
    # Proofreaders" before the title, "End of Project Gutenberg's ..." after the last line). Only whole paragraphs of
    # those two kinds are removed, and each removed paragraph is recorded in the provenance file.
    removed = []
    blocks = re.split(r'(\n\s*\n)', body)
    while True:
        i = next((k for k in range(0, len(blocks), 2) if blocks[k].strip()), None)
        if i is not None and (re.match(r'\s*Produced by\b', blocks[i]) and BAD.search(blocks[i]) or re.match(r'\s*E-text prepared by\b', blocks[i]) or re.match(r'\s*Note: Project Gutenberg also has an HTML version', blocks[i])):
            removed.append(' '.join(blocks[i].split())); blocks[i:i + 2] = []
            continue
        j = next((k for k in range(len(blocks) - 1, -1, -2) if blocks[k].strip()), None)
        if j is not None and re.match(r'\s*End of (the )?Project Gutenberg', blocks[j]):
            removed.append(' '.join(blocks[j].split())); blocks[max(j - 1, 0):j + 1] = []
            continue
        break
    REMOVED.extend(removed)
    _last = [b for b in blocks if b.strip()]
    for r in removed:
        if r.startswith('End of'):
            TAILS.append((r, ' '.join(_last[-1].split()[-6:])))
    body = ''.join(blocks)
    bad = BAD.findall(body)
    assert not bad, ed + ': the body names ' + ', '.join(sorted(set(b.lower() for b in bad)))
    new = ed + '-r2'
    printing = short_printing(run['editionEvidence']['printing'])
    scan = run['scans'][0]
    title, author = work['title'], work['author']
    T = title.upper()
    first = (json.loads((ROOT / ('data/sources/%s.json' % ed)).read_text()).get('editionEvidence') or {}).get('firstPublished')
    pct = '%.1f%%' % (100 * run['agreement'])
    if run['agreement'] < 0.95 and run.get('wordCoverage'):  # layout differs (footnotes moved, indexes kept): say both figures
        pct = '%s in order and %.1f%% word for word, the footnotes and indexes being placed differently' % (pct, 100 * run['wordCoverage']['sourceWordsFoundInScan'])
    head = [T, '', 'By ' + author, '',
            (('First published %s. ' % first) if first else '') + 'Public domain in the USA.', '',
            'Bibliotheca Catholica edition. The words were compared with the printing (%s) in the Internet Archive scan %s, '
            'which agrees with them at %s; the comparison and the electronic text this edition began from are recorded in '
            'its provenance file.' % (printing, scan['identifier'], pct), '',
            '*** START OF THE HOSTED TEXT: %s ***' % T, '']
    # a proofreader credit that opens the body stays its own block, as in the original (structure specs key on it)
    sep = '\n' if re.match(r'\s*This etext was proofread by', body) or ed in OWN_FIRST_BLOCK else ''
    text = '\n'.join(head) + sep + body.strip('\n') + '\n\n*** END OF THE HOSTED TEXT: %s ***\n' % T
    data = text.encode('utf-8')
    sha = hashlib.sha256(data).hexdigest()
    if check:
        print(new, 'ok', len(body.split()), 'words')
        return
    (ROOT / ('data/texts/%s.txt' % new)).write_bytes(data)
    year = int(re.search(r'(\d{4})', printing).group(1))
    rec = {'id': new, 'kind': 'public-domain-text', 'title': old['sourceTitle'], 'author': author,
           **({'firstPublished': str(first)} if first else {}),
           'rights': 'Public domain in the USA. Outside the U.S., check local copyright rules. Bibliotheca Catholica edition notices retained.',
           'rightsBasis': old.get('rightsBasis', 'pd-date'),
           'sourceName': 'Bibliotheca Catholica edition', 'sourceUrl': scan['url'],
           'sourcePage': 'https://bibliothecacatholica.com/credits/#ed-' + new,
           'derivedFrom': {'edition': ed, 'text': old['text'], 'sha256': old['sha256'],
                           'note': 'The original electronic text with its header, credits and licence, kept unchanged as the retired edition.'},
           'sourceFileSha256': old['sha256'],
           'iaWitness': {'identifier': scan['identifier'], 'url': scan['url'], 'year': year, 'publisher': printing,
                         'ocrSha256': scan['ocrSha256'], 'titlePageLeaf': run.get('titlePageLeaf'),
                         'printingNote': run['editionEvidence']['printing']},
           'collation': {'agreement': run['agreement'], 'agreementHyphensJoined': run.get('agreementHyphensJoined'),
                         'sourceWords': run.get('sourceWords'), 'wordCoverage': run.get('wordCoverage'), 'runRecord': 'docs/research/our-editions-printings-2026-12/%s.json' % ed},
           'sourceNotice': body.strip('\n')[:1500],
           'removedFromBody': removed,
           'sha256': sha, 'bytes': len(data), 'checked': time.strftime('%Y-%m-%d')}
    (ROOT / ('data/sources/%s.json' % new)).write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n')
    ne = {k: v for k, v in old.items() if k not in ('digitalRelease', 'retired')}
    ne.update({'id': new, 'label': 'Bibliotheca Catholica edition (' + printing + ')',
               'source': 'https://bibliothecacatholica.com/credits/#ed-' + new,
               'rights': 'Public domain in the USA. Outside the U.S., check local copyright rules. Bibliotheca Catholica edition notices retained.',
               'checked': time.strftime('%Y-%m-%d'), 'text': 'data/texts/%s.txt' % new, 'sha256': sha,
               'note': ((old.get('note') or '').strip() + ' ' if old.get('note') else '') + NOTE,
               'editionCredit': 'Bibliotheca Catholica edition, checked against the printing (%s)' % printing})
    rf = old.get('readerFormatting')
    if rf:  # scan-verified formatting is keyed by block number and bound to the checksum: shift it and prove the blocks are the same
        split = lambda t: [p.strip() for p in re.split(r'\n\s*\n', t.replace('\r', '')) if p.strip()]
        ob, nb = split((ROOT / old['text']).read_text(encoding='utf-8')), split(text)
        first = rf['proseRanges'][0][0]
        shift = nb.index(ob[first]) - first
        assert all(nb[i + shift] == ob[i] for lo, hi in rf['proseRanges'] for i in range(lo, hi + 1)), ed + ': formatted blocks differ'
        ne['readerFormatting'] = dict(rf, sha256=sha, proseRanges=[[lo + shift, hi + shift] for lo, hi in rf['proseRanges']],
                                      verse=[dict(v, block=v['block'] + shift) for v in rf.get('verse', [])],
                                      emphasis=[dict(x, block=x['block'] + shift) for x in rf.get('emphasis', [])])
    if 'retired' not in old.get('label', ''):
        old['label'] += ' (retired; replaced by our own edition)'
    old['retired'] = {'date': time.strftime('%Y-%m-%d'), 'replacedBy': new,
                      'reason': 'Replaced by our own edition, which carries no Gutenberg header or licence and names the printing it was checked against. Kept so that earlier links and reader notes still open it.'}
    old.pop('editionCredit', None)
    for w in lib['works']:
        if old in w['editions']:
            w['editions'].insert(0, ne)  # the reading pages use the first edition
    print(new, sha[:12], printing)


def main(args):
    check = '--check' in args
    eds = [a for a in args if a.startswith('pg-')]
    lib = json.loads((ROOT / 'data/library.json').read_text())
    done = []
    for ed in eds:
        try:
            build(ed, lib, check)
            done.append(ed)
        except AssertionError as ex:
            print('SKIP', ed, ex)
    if not check and done:
        (ROOT / 'data/library.json').write_text(json.dumps(lib, indent=2, ensure_ascii=False) + '\n')
    if '--rename-specs' in args:
        for f in ('tools/text_pages.py', 'tools/structure_text.py', 'tests/test_text_pages.py'):
            p = ROOT / f
            s = p.read_text()
            for ed in done:
                s = re.sub(r"'%s'" % re.escape(ed), "'%s-r2'" % ed, s)
            p.write_text(s)
        p = ROOT / 'tools/text_pages.py'
        s = p.read_text()
        for r in REMOVED:  # a chapter spec that ended before a removed closing line now runs to the end of the text
            s = re.sub(r'^[ \t]*end_before=(["\'])' + re.escape(r.split(' by ')[0][:40]) + r'.*?\1,[ \t]*\n', '', s, flags=re.M)
        for r, last in TAILS:  # a part that ended with the removed closing line now ends with the text's last words
            for k in range(len(r) - 1, 11, -1):
                suffix = r[-k:]
                if suffix.count(' ') >= 3 and ('"%s"' % suffix in s or "'%s'" % suffix in s):
                    s = s.replace("'%s'" % suffix, repr(last)).replace('"%s"' % suffix, repr(last))
                    break
        p.write_text(s)
        print('renamed %d specs' % len(done))


if __name__ == '__main__':
    main(sys.argv[1:])
