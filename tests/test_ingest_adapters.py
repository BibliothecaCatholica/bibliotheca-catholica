"""The CatholicCorpus and SCTA adapters and the search prototype, offline, on small local copies of each layout."""
import contextlib
import datetime
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from ingest import adapter as A, catholic_corpus as CC, schema as S, scta_corpus as SC, search_prototype as SP  # noqa: E402

SIDECARS = json.loads((ROOT / 'tests/fixtures/ingest/sidecars.json').read_text())
TODAY = datetime.date(2026, 11, 30)
SBL_README = ('# SBLGNT\n\n## License\n\n[![CC BY 4.0](https://i.creativecommons.org/l/by/4.0/88x31.png)](https://creativecommons.org/licenses/by/4.0/)\n\n'
              'The SBLGNT is licensed under a [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/).\n\n'
              'Copyright 2010 by the [Society of Biblical Literature](https://sbl-site.org/) and [Logos Bible Software](https://www.logos.com/).\n')


def write(root, rel, data):
    f = Path(root) / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data if isinstance(data, bytes) else data.encode('utf-8'))


class Recording(A.LocalClient):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fetched = []

    def fetch(self, path):
        self.fetched.append(path)
        return super().fetch(path)


def catholic_corpus_fixture(tmp):
    text, raw = Path(tmp) / 'text', Path(tmp) / 'raw'
    write(text, '04_direct_downloads/sblgnt/repo/data/sblgnt/text/John.txt',
          'John 1:1\tἘν ἀρχῇ ἦν ὁ λόγος, καὶ ὁ λόγος ἦν πρὸς τὸν θεόν, καὶ θεὸς ἦν ὁ λόγος.\n'
          'John 1:2\tοὗτος ἦν ἐν ἀρχῇ πρὸς τὸν θεόν.\n')
    write(text, '06_catholic_encyclopedia/volumes/vol01.txt',
          'ABBOT\nThe title given to the superior\nof a monastery.\n\nIn principio erat Verbum, et Verbum erat apud Deum.\n')
    write(text, '01_git_repos/LXX-Rahlfs-1935/genesis.txt', 'Ἐν ἀρχῇ ἐποίησεν ὁ θεὸς τὸν οὐρανὸν καὶ τὴν γῆν.\n')
    write(text, '13_mystics/therese/story.txt', 'A text with no sidecar anywhere above it.\n')
    write(text, '01_git_repos/AquinasOperaOmnia/summa/prima_pars.txt', 'Utrum sit necessarium. Whether it is necessary.\n')
    write(text, '17_modern_magisterium/vatican_ii/dei_verbum.txt', 'Copyrighted text that must never be fetched.\n')
    write(text, '08_liturgical_and_hymns/hymns/empty.txt', '')
    write(text, 'README.md', '# card\n')
    for unit, name in (('04_direct_downloads/sblgnt', 'sblgnt'), ('06_catholic_encyclopedia', 'catholic_encyclopedia'),
                       ('01_git_repos/LXX-Rahlfs-1935', 'rahlfs_lxx'), ('08_liturgical_and_hymns/hymns', 'hymns'),
                       ('01_git_repos/AquinasOperaOmnia', 'aquinas_opera_omnia')):
        write(raw, f'{unit}/_source.json', json.dumps(SIDECARS[name]))
    write(raw, '17_modern_magisterium/vatican_ii/dei_verbum.html.source.json', json.dumps({'license': 'Public Domain'}))
    write(raw, '04_direct_downloads/sblgnt/repo/README.md', SBL_README)
    write(raw, '04_direct_downloads/sblgnt/repo/LICENSE', 'Attribution 4.0 International\n\n(license text)\n')
    write(raw, '04_direct_downloads/westcott_hort/_source.json', json.dumps({'license': 'Public Domain'}))
    return Recording(text, CC.TEXT_REPO, 'r1'), Recording(raw, CC.RAW_REPO, 'r2')


class CatholicCorpusAdapter(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.text, self.raw = catholic_corpus_fixture(self.tmp.name)
        self.cc = CC.CatholicCorpus(self.text, self.raw, today=TODAY)
        self.entries = {e.unit: e for e in self.cc.audit()}

    def tearDown(self):
        self.tmp.cleanup()

    def test_audit_categorizes_every_unit_without_fetching_text(self):
        got = {u: (e.verdict['tier'], e.verdict['decision']) for u, e in self.entries.items()}
        self.assertEqual(got, {
            '04_direct_downloads/sblgnt': ('CC-BY-4.0', 'admit'),
            '06_catholic_encyclopedia': ('PD', 'admit'),
            '01_git_repos/LXX-Rahlfs-1935': ('CC-BY-NC-SA', 'link-only'),
            '01_git_repos/AquinasOperaOmnia': ('needs-cutoff-review', 'review'),
            '13_mystics/therese': ('unverified', 'review'),
            '17_modern_magisterium/vatican_ii': ('script-only', 'exclude'),
            '08_liturgical_and_hymns/hymns': ('needs-cutoff-review', 'review'),
        })
        self.assertEqual(self.text.fetched, [])                        # an audit reads listings and sidecars only
        self.assertEqual(self.entries['08_liturgical_and_hymns/hymns'].empty_files, 1)

    def test_sblgnt_attribution_is_the_upstream_string(self):
        v = self.entries['04_direct_downloads/sblgnt'].verdict
        self.assertEqual(v['attribution_text'],
                         'The SBLGNT is licensed under a Creative Commons Attribution 4.0 International License. '
                         'Copyright 2010 by the Society of Biblical Literature and Logos Bible Software.')
        self.assertEqual(v['upstream_notice']['license_first_line'], 'Attribution 4.0 International')
        self.assertTrue(any('plain CC BY 4.0' in n for n in self.entries['04_direct_downloads/sblgnt'].notes))

    def test_manifest_and_known_gaps(self):
        m = self.cc.manifest(list(self.entries.values()))
        self.assertEqual(m['summary']['files_by_decision'], {'admit': 2, 'exclude': 1, 'link-only': 1, 'review': 3})
        gaps = {g['kind']: g for g in m['known_gaps']}
        self.assertEqual(gaps['sidecar-without-text-layer']['items'], ['04_direct_downloads/westcott_hort'])
        self.assertEqual(gaps['collection-without-sidecars']['items'], ['13_mystics'])
        self.assertIn('oversized-pdf-not-extracted', gaps)

    def test_outputs_route_by_decision(self):
        with tempfile.TemporaryDirectory() as out:
            written = self.cc.write_outputs(list(self.entries.values()), out)
            names = sorted(f.relative_to(out).as_posix() for f in written)
            self.assertEqual([n.split('/')[0] for n in names], ['public', 'public'])
            for f in written:
                ps = json.loads(f.read_text())
                self.assertEqual(S.problems(ps), [])
                self.assertEqual(len(ps['provenance']['sha256']), 64)
                self.assertEqual(ps['provenance']['source_revision'], 'r1')
                self.assertEqual(ps['provenance']['sidecar_revision'], 'r2')
            self.assertNotIn('17_modern_magisterium/vatican_ii/dei_verbum.txt', self.text.fetched)
            self.assertNotIn('13_mystics/therese/story.txt', self.text.fetched)
            self.assertNotIn('01_git_repos/LXX-Rahlfs-1935/genesis.txt', self.text.fetched)
            self.assertFalse(any('AquinasOperaOmnia' in p for p in self.text.fetched))
            self.assertEqual(sorted(p.name for p in Path(out).iterdir()), ['public'])

    def test_no_non_public_build_path(self):
        with self.assertRaises(TypeError):                              # the old switch is gone
            self.cc.write_outputs(list(self.entries.values()), '.', include_quarantine=True)
        for unit in ('01_git_repos/LXX-Rahlfs-1935', '01_git_repos/AquinasOperaOmnia', '17_modern_magisterium/vatican_ii'):
            with self.assertRaises(PermissionError, msg=unit):
                next(self.cc.passage_sets(self.entries[unit]))
        self.assertEqual(self.text.fetched, [])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            CC.main(['--local-text', str(self.text.root), '--include-quarantine'])

    def test_held_unit_cannot_be_written_even_with_a_forged_admit(self):
        e = self.entries['01_git_repos/AquinasOperaOmnia']
        forged = A.AuditEntry(**{**e.as_dict(), 'verdict': {**e.verdict, 'tier': 'PD', 'decision': 'admit', 'hold': None}})
        with tempfile.TemporaryDirectory() as out:
            with self.assertRaisesRegex(PermissionError, 'owner hold'):
                self.cc.write_outputs([forged], out)
            self.assertFalse((Path(out) / 'public').exists())
        self.assertEqual(self.text.fetched, [])                        # re-gated before any text was fetched

    def test_verse_files_get_canonical_refs(self):
        ps = next(self.cc.passage_sets(self.entries['04_direct_downloads/sblgnt']))
        self.assertEqual((ps['witness']['work_id'], ps['witness']['ref_scheme']), ('bible.john', 'canonical'))
        self.assertEqual([p['ref'] for p in ps['passages']], ['1.1', '1.2'])
        self.assertIn('Society of Biblical Literature', ps['provenance']['attribution_text'])

    def test_plain_files_get_provisional_paragraphs(self):
        ps = next(self.cc.passage_sets(self.entries['06_catholic_encyclopedia']))
        self.assertEqual(ps['witness']['ref_scheme'], 'provisional-paragraph')
        self.assertEqual([p['display_text'] for p in ps['passages']],
                         ['ABBOT The title given to the superior of a monastery.',
                          'In principio erat Verbum, et Verbum erat apud Deum.'])

    def test_ingest_halts_on_review_items(self):
        args = ['--local-text', str(self.text.root), '--local-raw', str(self.raw.root), '--revision', 'r1']
        with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(CC.main(args + ['--out', out]), 2)
            self.assertIn('halted', err.getvalue())
            self.assertFalse((Path(out) / 'public').exists())
            self.assertEqual(CC.main(args + ['--out', out, '--audit-only']), 0)
            self.assertEqual(CC.main(args + ['--out', out, '--audit-only', '--fail-on-review']), 2)
            self.assertEqual(CC.main(args + ['--out', out, '--collection', '06_catholic_encyclopedia']), 0)
            self.assertEqual(len(list((Path(out) / 'public').glob('*.json'))), 1)
            self.assertEqual(CC.main(args + ['--out', out, '--collection', '01_git_repos']), 2)   # the Aquinas hold
            self.assertEqual(CC.main(args + ['--out', out, '--skip-review']), 0)
            self.assertTrue((Path(out) / 'audit-manifest.json').is_file())
            names = sorted(f.name for f in (Path(out) / 'public').glob('*.json'))
            self.assertEqual(len(names), 2)
            self.assertFalse(any('aquinas' in n for n in names), names)
            self.assertFalse((Path(out) / 'quarantine').exists())

    def test_default_output_stays_out_of_data(self):
        self.assertIn('.ingest/', (ROOT / '.gitignore').read_text().split())


def scta_fixture(tmp, tamper=False, license='cc-by-nc-sa-4.0'):
    root = Path(tmp) / 'scta'
    files = {
        'data/texts/Tst001.csv': 'id,text,topLevel\nTst001-a1-d1, In principio erat Verbum , Tst001\ntmp:Tst001:p2, Et Verbum erat apud Deum , Tst001\n',
        'data/ancestors/Tst001_pid_level_ancestor_map.csv': (
            'pid,blockOrder,structureItem,itemOrder,ancestor,order,structureType,level,longTitle,author,authorTitle\n'
            'Tst001-a1-d1,0001,Tst001-a1,0001,Tst001,nan,structureCollection,1,Commentarius,Auct,Auctor Testis\n'
            'Tst001-a1-d1,0001,Tst001-a1,0001,Tst001-a1,0001,structureItem,2,"Liber 1, Prologus",Auct,Auctor Testis\n'
            'Tst001-a1-d1,0001,Tst001-a1,0001,Tst001-a1-d1,0001,structureBlock,3,", Liber 1, Prologus, Paragraph 1",Auct,Auctor Testis\n'),
        'data/expressionTypes/Tst001_expressionTypes_map.csv': 'pid,order,structureItem,itemOrder,expressionType,containerId\n',
        'data_lemmatized/texts/Tst001.csv': 'id,text,topLevel\nTst001-a1-d1, in principium sum uerbum , Tst001\n',
        'data/texts/Empty1.csv': 'id,text,topLevel\n',
    }
    kinds = {'data/texts/': 'texts', 'data/ancestors/': 'ancestors', 'data/expressionTypes/': 'expressionTypes',
             'data_lemmatized/texts/': 'texts'}
    manifest = {'name': 'scta-corpus', 'version': 'test', 'license': license, 'files': {}}
    for rel, body in files.items():
        b = body.encode()
        write(root, rel, b + (b'x' if tamper and rel == 'data/texts/Tst001.csv' else b''))
        top = rel.rsplit('/', 1)[1].split('_')[0].split('.')[0]
        manifest['files'][rel] = {'kind': next(v for k, v in kinds.items() if rel.startswith(k)), 'toplevel': top,
                                  'size': len(b), 'sha256': hashlib.sha256(b).hexdigest()}
    write(root, 'manifest.json', json.dumps(manifest))
    return Recording(root, SC.REPO, 'r3')


# The SCTA release is CC BY-NC-SA 4.0, so it is link-only. The mapping is tested on a hypothetical CC BY 4.0 release.
ADMITTED = 'cc-by-4.0'


class SCTAAdapter(unittest.TestCase):
    def test_audit_makes_everything_link_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            client = scta_fixture(tmp)
            scta = SC.SCTA(client, today=TODAY)
            entries = {e.unit: e for e in scta.audit()}
            self.assertEqual(set(entries), {'Tst001', 'Empty1'})
            with self.assertRaises(PermissionError):
                next(scta.passage_sets(entries['Tst001']))
            self.assertEqual(client.fetched, ['manifest.json'])          # no text was read
            for e in entries.values():
                self.assertEqual((e.verdict['tier'], e.verdict['decision']), ('CC-BY-NC-SA', 'link-only'))
                self.assertIn('scta.info', e.verdict['attribution_text'])
            self.assertEqual(entries['Empty1'].notes, ['no paragraph text in this release'])

    def test_mapping_to_passages(self):
        with tempfile.TemporaryDirectory() as tmp:
            scta = SC.SCTA(scta_fixture(tmp, license=ADMITTED), today=TODAY)
            e = next(x for x in scta.audit() if x.unit == 'Tst001')
            self.assertEqual(e.verdict['decision'], 'admit')
            ps = next(scta.passage_sets(e))
            self.assertEqual(S.problems(ps), [])
            w, p = ps['witness'], ps['passages']
            self.assertEqual((w['witness_id'], w['ref_scheme'], w['title'], w['author']),
                             ('scta.tst001', 'scta-pid', 'Commentarius', 'Auctor Testis'))
            self.assertEqual(p[0]['display_text'], 'In principio erat Verbum')            # the paragraph text, not the lemmas
            self.assertEqual(p[0]['source_uri'], 'https://scta.info/resource/Tst001-a1-d1')
            self.assertEqual(p[0]['label'], 'Liber 1, Prologus')
            self.assertEqual([s['type'] for s in p[0]['structure']], ['structureCollection', 'structureItem', 'structureBlock'])
            self.assertEqual((p[1]['ref'], p[1]['source_id'], p[1].get('source_uri')), ('tmp~Tst001~p2', 'tmp:Tst001:p2', None))
            prov = ps['provenance']
            self.assertEqual(prov['sha256'], prov['manifest_sha256'])
            self.assertIn('scta-temporary-ids', prov['quality_flags'])
            self.assertIn('punctuation-stripped-upstream', prov['quality_flags'])
            self.assertIn('lemmatized', prov['structure_files'])

    def test_checksum_mismatch_stops_ingestion(self):
        with tempfile.TemporaryDirectory() as tmp:
            scta = SC.SCTA(scta_fixture(tmp, tamper=True, license=ADMITTED), today=TODAY)
            e = next(x for x in scta.audit() if x.unit == 'Tst001')
            with self.assertRaisesRegex(ValueError, 'does not match the release manifest'):
                next(scta.passage_sets(e))

    def test_cli_writes_no_text_and_has_no_quarantine_switch(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as out, \
                contextlib.redirect_stdout(io.StringIO()) as so, contextlib.redirect_stderr(io.StringIO()):
            client = scta_fixture(tmp)
            self.assertEqual(SC.main(['--local', str(client.root), '--out', out]), 0)
            self.assertIn('link-only', so.getvalue())
            self.assertEqual(sorted(p.name for p in Path(out).iterdir()), ['audit-manifest.json'])
            with self.assertRaises(SystemExit):
                SC.main(['--local', str(client.root), '--out', out, '--include-quarantine'])
            self.assertEqual(sorted(p.name for p in Path(out).iterdir()), ['audit-manifest.json'])


class SearchPrototype(unittest.TestCase):
    SETS = json.loads((ROOT / 'tools/ingest/schema/example-john-1.json').read_text())

    def test_exact_phrase_over_normalized_text(self):
        hits = SP.exact_phrase(self.SETS, 'IN PRINCIPIO ERAT VERBVM')
        self.assertEqual([h['passage_id'] for h in hits], ['example.vulgate-clementine.john:1.1'])
        self.assertEqual([h['passage_id'] for h in SP.exact_phrase(self.SETS, 'ἐν ἀρχῇ ἦν')], ['example.sblgnt.john:1.1'])
        self.assertEqual(SP.exact_phrase(self.SETS, 'principio erat deum'), [])         # words, not a phrase
        self.assertEqual(SP.exact_phrase(self.SETS, 'princip'), [])                     # whole words only

    def test_filters(self):
        self.assertEqual(len(SP.exact_phrase(self.SETS, 'the word', {'language': 'en'})), 1)
        self.assertEqual(SP.exact_phrase(self.SETS, 'the word', {'language': 'la'}), [])
        hits = SP.exact_phrase(self.SETS, 'λογοσ', {'license_tier': ['CC-BY-4.0']})
        self.assertEqual(len(hits), 1)
        self.assertIn('Society of Biblical Literature', hits[0]['attribution'])

    def test_only_admitted_sets_are_indexed(self):
        sets = json.loads(json.dumps(self.SETS))
        sets[1]['provenance']['gate_decision'] = 'link-only'
        recs = SP.pagefind_records(sets)
        self.assertEqual({r['meta']['passage_id'].split(':')[0] for r in recs},
                         {'example.sblgnt.john', 'example.douay-rheims.john'})
        with self.assertRaises(TypeError):                              # no switch admits non-commercial sets
            SP.pagefind_records(sets, include_quarantine=True)
        r = recs[0]
        self.assertEqual(r['content'], self.SETS[0]['passages'][0]['normalized_text'])
        self.assertEqual(set(r['filters']), set(SP.FILTER_KEYS) - {'author'})
        emb = list(SP.embedding_records(sets))
        self.assertEqual(len(emb), 4)
        self.assertEqual(emb[0]['payload']['work_id'], 'bible.john')

    def test_held_sets_are_never_indexed_even_if_marked_admit(self):
        sets = json.loads(json.dumps(self.SETS))
        sets[2]['provenance']['source_path'] = '01_git_repos/AquinasOperaOmnia/summa/prima_pars.txt'
        self.assertEqual(sets[2]['provenance']['gate_decision'], 'admit')   # a set written before the hold
        ids = {r['meta']['passage_id'].split(':')[0] for r in SP.pagefind_records(sets)}
        self.assertNotIn(sets[2]['witness']['witness_id'], ids)
        self.assertEqual(len(ids), 2)
        self.assertEqual(SP.exact_phrase(sets, 'the word', {'language': 'en'}), [])
        self.assertNotIn(sets[2]['witness']['witness_id'], {r['payload']['witness_id'] for r in SP.embedding_records(sets)})


if __name__ == '__main__':
    unittest.main()
