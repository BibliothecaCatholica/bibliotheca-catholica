"""Build the browser catalog from versioned metadata; no network or credentials."""
import hashlib
import json
import re
from pathlib import Path
from reader_formatting import validate_formatting
from rights_rule import BASES, nonrenewal_problems, pd_by_date

HOSTED_RIGHTS = ('Public domain in the USA.', 'Open license', 'Permission granted')


def scan_ok(edition, source, scan):
    """A scan behind a hosted text: public domain by date for pd-date; for pd-nonrenewal, the very printing the
    evidence names (same identifier and first-publication year), never merely an old printing. A later printing under
    pd-date passes only on the source record's own firstPublicationYear."""
    if edition.get('rightsBasis') == 'pd-nonrenewal':
        nr = source.get('nonRenewal') or {}
        return scan.get('identifier') == nr.get('scan') and scan.get('year') == nr.get('firstPublicationYear')
    first = source.get('firstPublicationYear')
    return pd_by_date(scan.get('year')) or bool(first and pd_by_date(first) and first <= int(scan.get('year') or 0))

# Scan hosts (2026-12-29): the Internet Archive, and the Bavarian State Library's Munich Digitisation Centre for identifiers
# 'mdz-bsb<number>' (the first such edition is Cornaeus, mdz-bsb11207929-ne). Dec 30, 2026: the Herzog August Bibliothek
# Wolfenbüttel digital library (images CC BY-SA 3.0 DE, credit required) for identifiers 'hab-<shelfmark>' (Cusa, hab-413-theol-2f).
SCAN_HOSTS = ('https://archive.org/details/', 'https://www.digitale-sammlungen.de/en/view/bsb', 'https://diglib.hab.de/drucke/')


def scan_url(identifier):
    if identifier.startswith('mdz-bsb'):
        return 'https://www.digitale-sammlungen.de/en/view/' + identifier[len('mdz-'):]
    if identifier.startswith('hab-'):
        return 'https://diglib.hab.de/drucke/' + identifier[len('hab-'):] + '/start.htm'
    return 'https://archive.org/details/' + identifier

ROOT = Path(__file__).resolve().parents[1]


def _name_words(text):
    import unicodedata
    t = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()
    return re.findall(r'[a-z]+', t)


def author_link_gaps(works, hub_authors):
    """(work id, hub author id) for every work with no authorId whose author line names a hub author: the same words, the hub
    name inside a longer credit ("Hermas (translated by ...)"), or the same surname behind bare initials ("A.-D. Sertillanges").
    Without authorId the author page cannot list the book (Sertillanges and Walter Hilton, December 31, 2026)."""
    gaps = []
    for w in works:
        if w.get('authorId'):
            continue
        words = _name_words(w['author'])
        if not words:
            continue
        hits = []
        for a in hub_authors:
            h = _name_words(a['name'])
            if not h:
                continue
            same = words == h or (len(h) > 1 and all(x in words for x in h))
            initials = len(h) > 1 and words[-1] == h[-1] and len(words[0]) <= 2 and words[0][0] == h[0][0] and len(words) <= 3
            if same or initials:
                hits.append(a['id'])
        if len(hits) == 1:  # a credit naming several writers is an anthology: its page is the work page
            gaps.append((w['id'], hits[0]))
    return gaps

def validate(catalog):
    assert catalog['schemaVersion'] == 1
    archive = catalog.get('textArchive')
    if archive:
        assert archive['baseUrl'] == 'https://texts.bibliothecacatholica.com/texts/'
        assert isinstance(archive['enabled'], bool)
    ids, editions = set(), set()
    by_id = {work['id']: work for work in catalog['works']}
    authors = {a['id'] for a in json.loads((ROOT / 'data/catholic-hub.json').read_text())['authors']}
    hub_authors = json.loads((ROOT / 'data/catholic-hub.json').read_text())['authors']
    unlinked = author_link_gaps(catalog['works'], hub_authors)
    assert not unlinked, ('These works name a Catholic Authors writer but have no authorId, so the author page cannot list them. '
                          'Add "authorId" to each in data/library.json: ' + ', '.join('%s (%s)' % (w, a) for w, a in unlinked))
    for work in catalog['works']:
        assert work['id'] not in ids, f"Duplicate work: {work['id']}"
        ids.add(work['id'])
        assert work['title'] and work['author'] and work['category'] and work['tradition']
        assert not work.get('authorId') or work['authorId'] in authors
        assert work['description'].strip(), f"Missing description: {work['id']}"
        about = work.get('about')
        if about is not None:
            assert isinstance(about, list) and about, work['id']
            assert all(isinstance(p, str) and p.strip() and '\u2014' not in p for p in about), work['id']
        contents = work.get('contents')
        if contents is not None:
            assert isinstance(contents, list) and contents, work['id']
            assert all(isinstance(p, str) and p.strip() and '\u2014' not in p for p in contents), work['id']
        excerpt = work.get('excerpt')
        if excerpt is not None:
            assert isinstance(excerpt, dict) and excerpt.get('text') and excerpt.get('note'), work['id']
            assert '\u2014' not in excerpt['note'], work['id']
            extra = set(excerpt) - {'editionId', 'text', 'note', 'lang', 'verse'}
            assert not extra, (work['id'], extra)
            hosted = {e['id']: e for e in work['editions'] if e.get('text')}
            eid = excerpt.get('editionId')
            assert eid in hosted, (work['id'], eid)
            raw = (ROOT / hosted[eid]['text']).read_text(encoding='utf-8')
            norm = lambda s: re.sub(r'\s+', ' ', s)
            body = norm(raw)
            for para in re.split(r'\n\s*\n', excerpt['text'].strip()):
                assert para.strip() and norm(para) in body, (work['id'], para[:80])
        assert work.get('status') in (None, 'not-yet-available'), work['id']
        if work.get('status') == 'not-yet-available':  # listed only: no online copy found yet, so no editions or samples
            assert not work['editions'] and not work.get('readingLinks') and not work.get('added'), work['id']
            continue
        if all(e['access']=='reference' for e in work['editions']):
            assert work.get('readingLinks'), f"Reference-only work needs a reading sample: {work['id']}"
        for item in work.get('readingLinks', []):
            assert item['kind'] in ['excerpt', 'preview'], work['id']
            assert item['url'].startswith('https://')
            assert item['label'] and item['note'] and item['checked']
        assert work['editions'], work['id']
        # Corrected editions (owner decision, November 17, 2026): a faulty hosted transcription is never overwritten. The
        # corrected text is a new edition listed before the old one, which keeps its file and record and is marked retired.
        ids_here = [e['id'] for e in work['editions']]
        for e in work['editions']:
            r = e.get('retired')
            if r:
                assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', r.get('date', '')) and len(r.get('reason', '')) > 20, e['id']
                new = next((x for x in work['editions'] if x['id'] == r.get('replacedBy')), None)
                assert new and new.get('text') and not new.get('retired'), (e['id'], 'replacedBy must be a live hosted edition of this work')
                assert ids_here.index(new['id']) < ids_here.index(e['id']), (e['id'], 'the replacement is listed first')
                assert e.get('text'), (e['id'], 'a retired edition keeps its file')
        for edition in work['editions']:
            assert edition['id'] not in editions, edition['id']
            editions.add(edition['id'])
            assert edition['source'].startswith('https://')
            assert edition['rights'] and edition['checked'] and edition['access'] in ['full-text', 'reference']
            for contributor in edition.get('contributors', []):
                assert contributor['role'] and contributor['name']
            if 'translationYear' in edition:
                # Optional (2026-11-15): the year the named translation was first published, only when the record states it
                # (for example Benham 1874 vs 1886); used by the EPUB title page. Never inferred from a file or a translator's dates.
                assert isinstance(edition['translationYear'], int) and not isinstance(edition['translationYear'], bool), edition['id']
                assert 1400 <= edition['translationYear'] <= 2100, edition['id']
            if edition.get('rightsBasis'):
                # Hosting rule (2026-11-15): a basis other than date needs its written evidence on the record
                assert edition['rightsBasis'] in BASES, edition['id']
                assert edition['rightsBasis'] == 'pd-date' or len(edition.get('rightsEvidence', '')) > 40, edition['id']
                if edition['rightsBasis'] == 'pd-nonrenewal':  # structured evidence in the source record (Part 1)
                    nr = json.loads((ROOT / ('data/sources/' + edition['id'] + '.json')).read_text()).get('nonRenewal')
                    assert not nonrenewal_problems(nr), (edition['id'], nonrenewal_problems(nr))
                    assert edition['rights'].startswith('Public domain in the USA.'), edition['id']
            if edition.get('text'):
                assert edition['rights'].startswith(HOSTED_RIGHTS), edition['id']
                path = (ROOT / edition['text']).resolve()
                assert path.is_relative_to(ROOT / 'data/texts')
                raw = path.read_bytes()
                assert hashlib.sha256(raw).hexdigest() == edition['sha256'], edition['id']
                validate_formatting(edition, [p.strip() for p in re.split(r'\n\s*\n', raw.decode('utf-8').replace('\r', '')) if p.strip()])
                source = json.loads((ROOT / ('data/sources/' + edition['id'] + '.json')).read_text())
                if source.get('kind') == 'ocr-transcription':
                    # Supplement to the Summa (2026-11-09): our transcription of Internet Archive scans of printings
                    # public domain in the US by date; the source record names every scan, its imprint year, and its OCR file's SHA-256
                    assert edition['source'].startswith(SCAN_HOSTS), edition['id']
                    assert b'*** END OF THE TRANSCRIPTION ***' in raw and source['sha256'] == edition['sha256'], edition['id']
                    assert source['title'] == edition['sourceTitle'] and edition['rights'].startswith('Public domain in the USA.')
                    scans = source['volumes'] + ([source['substitutePages']] if source.get('substitutePages') else [])
                    assert edition['source'] in [v['url'] for v in scans], edition['id']
                    for v in scans:
                        assert v['url'] == scan_url(v['identifier']), v['identifier']
                        assert scan_ok(edition, source, v), v['identifier']
                        assert re.fullmatch(r'[0-9a-f]{64}', v['ocrSha256']), v['identifier']
                    continue
                if source.get('kind') == 'collation':
                    # Jerome, Isaiah prologue (2026-11-21): Corpus Corporum / Migne PL 24 Latin text,
                    # collated against the 1845 scan; not a Gutenberg ebook and not the English word gate.
                    assert source['sha256'] == edition['sha256'], edition['id']
                    assert source['title'] == edition['sourceTitle'], edition['id']
                    assert edition['rights'].startswith(HOSTED_RIGHTS), edition['id']
                    assert b'*** END OF THE HOSTED TEXT' in raw, edition['id']
                    assert 'mlat.uzh.ch' in edition['source'], edition['id']
                    assert edition.get('language') == 'Latin', edition['id']
                    assert source.get('collation', {}).get('agreement') == 1.0, edition['id']
                    continue
                if source.get('kind') == 'machine-translation':
                    # Our own machine-assisted translation of a hosted non-English original (docs/PROJECT-RULES.md, rule 13;
                    # first: Jerome, Isaiah prologue, 2026-12-20). The original is a live hosted edition of the same work,
                    # listed first; the record names the model, the original's checksum, and the checks, and the text carries
                    # the label until a named person has reviewed it. tools/parallel_text.py pairs the two and runs the checks.
                    tr = source['translation']
                    orig = next(x for x in work['editions'] if x['id'] == tr['original'])
                    assert ids_here.index(orig['id']) < ids_here.index(edition['id']), edition['id']
                    assert orig.get('text') and (edition.get('retired') or not orig.get('retired')) and orig['sha256'] == tr['originalSha256'], edition['id']  # a retired translation may name the retired original it was made from
                    assert orig.get('language') and orig['language'] != 'English' and edition.get('language') == 'English', edition['id']
                    assert source['sha256'] == edition['sha256'] and source['title'] == edition['sourceTitle'], edition['id']
                    assert edition.get('rightsBasis') == 'open-license' and edition['rights'].startswith('Open license: CC BY 4.0'), edition['id']
                    assert b'*** END OF THE HOSTED TEXT' in raw, edition['id']
                    assert tr['model'] and tr['checks']['flags'] == [] and tr['backTranslation']['sample'] and tr['sampleRead']['findings'] is not None, edition['id']
                    assert edition.get('translation') == {'of': orig['id'], 'model': tr['model'].split(' (')[0], 'humanReviewed': bool(tr.get('humanReview'))}, edition['id']
                    assert edition['editionCredit'] == tr['credit'] and 'machine-assisted' in tr['credit'], edition['id']
                    if tr.get('humanReview'):
                        assert tr['humanReview'].get('reviewer') and tr['humanReview'].get('date'), edition['id']
                    else:  # the label is in the text's header and leads the edition note
                        assert tr['label'].encode() in raw and edition['note'].startswith(tr['label']), edition['id']
                    continue
                if source.get('kind') == 'open-access-book':
                    # A modern book under its own open license (2026-12-30; first: Mbuinga, Vatican II, Peter Lang 2024, CC BY 4.0).
                    # Never our public-domain edition and never a transcription: the text is the publisher's own digital file,
                    # pinned by checksum; the license, its URL and the evidence from the book are on the record.
                    assert source['sha256'] == edition['sha256'] and source['title'] == edition['sourceTitle'], edition['id']
                    assert edition.get('rightsBasis') == 'open-license' and edition['rights'].startswith('Open license: CC BY'), edition['id']
                    assert source['license'].startswith('CC BY') and source['licenseUrl'].startswith('https://creativecommons.org/licenses/'), edition['id']
                    assert source['rights'] == edition['rights'] and source['rightsBasis'] == 'open-license', edition['id']
                    assert re.fullmatch(r'[0-9a-f]{64}', source.get('sourceFileSha256', '')), edition['id']
                    assert source.get('sourceUrl', '').startswith('https://') and edition['source'] == source['sourcePage'], edition['id']
                    assert b'*** END OF THE HOSTED TEXT' in raw, edition['id']
                    assert edition['editionCredit'].startswith('Open-access edition'), edition['id']
                    continue
                if source.get('kind') == 'public-domain-text':
                    # On Christian Doctrine (2026-11-09): Shaw translation from CCEL NPNF1-02 Public Domain plain text
                    # (no Gutenberg ebook). Print witness public domain by date; New Advent stays link-only.
                    assert source['sha256'] == edition['sha256'], edition['id']
                    assert source['title'] == edition['sourceTitle'], edition['id']
                    assert edition['rights'].startswith(HOSTED_RIGHTS), edition['id']
                    assert b'*** END OF THE HOSTED TEXT' in raw, edition['id']
                    assert 'gutenberg.org' not in edition['source'], edition['id']
                    assert source.get('sourceUrl', '').startswith('https://'), edition['id']
                    assert re.fullmatch(r'[0-9a-f]{64}', source.get('sourceFileSha256', '')), edition['id']
                    ia = source.get('iaWitness') or {}
                    if ia:
                        assert ia['url'] == 'https://archive.org/details/' + ia['identifier'] and scan_ok(edition, source, ia), ia
                        assert re.fullmatch(r'[0-9a-f]{64}', ia.get('ocrSha256', '')), ia
                    continue
                assert b'END OF THE PROJECT GUTENBERG' in raw.upper()
                assert source['metadata']['Copyright'] == ['Public domain in the USA.']
                assert source['metadata']['Title'][0] == edition['sourceTitle']
    # Deep-link gaps (2026-11-09): a series lists its books in order. A book not public domain by date is a work
    # here only when one of its editions records another basis (hosting rule, 2026-11-15)
    # Guided shelves (owner, December 30, 2026): the strongest reading lists, hosted books only, in reading order.
    hosted_ids = {w['id'] for w in catalog['works'] if any(e.get('text') and not e.get('retired') for e in w['editions'])}
    for shelf in catalog.get('guided', []):
        assert shelf['id'] and shelf['title'] and shelf['workIds'], shelf
        assert all(i in hosted_ids for i in shelf['workIds']), shelf['id']
        assert all(a <= b for a, b in shelf.get('ranges', [])), shelf['id']
        assert '\u2014' not in shelf['title'] and '\u2013' not in shelf['title'], shelf['id']
    for series in catalog.get('series', []):
        assert series['id'] and series['title'] and series['items'], series
        years = [item['year'] for item in series['items']]
        assert years == sorted(years), series['id']
        for item in series['items']:
            assert item['title'] and isinstance(item['year'], int)
            if item['workId']:
                assert item['workId'] in ids, item
                assert pd_by_date(item['year']) or any(e.get('rightsBasis', 'pd-date') != 'pd-date'
                                                       for e in by_id[item['workId']]['editions']), item
            else:
                assert item.get('note'), item
    # Deep-link gaps (2026-11-09): author pages for writers outside the Catholic communion whose books are in the
    # reading room (Research: deep-link-gaps-2026-11-09.json). They are not hub authors and never Catholic Authors.
    seen = set()
    for author in catalog.get('relatedAuthors', []):
        assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', author['id']) and author['id'] not in authors and author['id'] not in seen, author['id']
        seen.add(author['id'])
        assert author['name'] and isinstance(author['born'], int) and isinstance(author['died'], int)
        assert author['badge'] == 'Non-Catholic Christian' and author['tradition'] and author['evidence'] and author['bio'] and 120 <= len(author['desc']) <= 160
        assert author['workIds'] and all(w in ids for w in author['workIds']), author['id']
        surname = author['name'].split()[-1]
        assert all(surname in by_id[w]['author'] and not by_id[w].get('authorId') for w in author['workIds']), author['id']
        assert set(author.get('noteWorks', [])) <= set(author['workIds']) and (not author.get('noteWorks') or author.get('note'))
        assert all(w in ids for w in author.get('readAlso', [])), author['id']
        assert all(x['url'].startswith('https://') for x in author.get('otherWorks', []) + author['sources'])
        assert '\u2014' not in json.dumps(author, ensure_ascii=False), author['id']  # no em-dashes in site text
    return catalog

def main():
    data = validate(json.loads((ROOT / 'data/library.json').read_text()))
    (ROOT / 'data/library.js').write_text('window.LIBRARY_DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    print(f"Validated and built {len(data['works'])} works.")

if __name__ == '__main__':
    main()
