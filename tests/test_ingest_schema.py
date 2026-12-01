"""The parallel-text schema, the normalized-text layer, alignments, and the _source.json provenance mapping."""
import copy
import datetime
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from ingest import license_gate as G, normalize as N, provenance as P, schema as S  # noqa: E402

EXAMPLE = json.loads((ROOT / 'tools/ingest/schema/example-john-1.json').read_text())
JSON_SCHEMA = json.loads((ROOT / 'tools/ingest/schema/parallel-text.schema.json').read_text())
SIDECARS = json.loads((ROOT / 'tests/fixtures/ingest/sidecars.json').read_text())
TODAY = datetime.date(2026, 11, 30)


class Normalize(unittest.TestCase):
    def test_latin_orthography(self):
        self.assertEqual(N.normalize('IN PRINCIPIO ERAT VERBVM'), N.normalize('in principio erat uerbum'))
        self.assertEqual(N.normalize('Jesus'), N.normalize('Iesus'))
        self.assertEqual(N.normalize('Cæsar, cœlum.'), 'caesar coelum')
        self.assertEqual(N.normalize('Fīlius, Spīritūs'), 'filius spiritus')

    def test_greek_accents_breathings_iota_subscript_final_sigma(self):
        self.assertEqual(N.normalize('Ἐν ἀρχῇ ἦν ὁ λόγος,'), 'εν αρχη ην ο λογοσ')
        self.assertEqual(N.normalize('τῷ λόγῳ'), N.normalize('ΤΩΙ ΛΟΓΩΙ'.replace('Ι', '')))
        self.assertEqual(N.normalize('ἀπʼ ἀρχῆς'), 'απ αρχησ')
        self.assertEqual(N.normalize('καὶ'), 'και')   # a plain iota survives

    def test_punctuation_case_whitespace_and_idempotence(self):
        self.assertEqual(N.normalize('  “Quid est veritas?”  —  Ioh. 18:38 '), 'quid est ueritas ioh 18 38')
        for t in ('Ἐν ἀρχῇ', 'VERBVM', 'œ ß ł', ''):
            self.assertEqual(N.normalize(N.normalize(t)), N.normalize(t))

    def test_shared_vectors(self):
        vec = json.loads((ROOT / 'tests/fixtures/ingest/normalize-vectors.json').read_text())
        self.assertEqual(vec['normalization'], N.NORMALIZATION_ID)
        for given, want in vec['vectors']:
            self.assertEqual(N.normalize(given), want, given)

    def test_agrees_with_site_search_folds(self):
        js = (ROOT / 'scripts/search.js').read_text()
        for c in 'łøđðþæœßıħ':
            self.assertIn(c, js)
            self.assertIn(c, N._FOLD)


class Schema(unittest.TestCase):
    def test_example_validates(self):
        self.assertEqual(len(EXAMPLE), 3)
        for s in EXAMPLE:
            self.assertEqual(S.problems(s), [], s['witness']['witness_id'])

    def test_json_schema_matches_the_validator(self):
        d = JSON_SCHEMA['$defs']
        self.assertEqual(set(JSON_SCHEMA['required']), set(S.SET_REQUIRED))
        self.assertEqual(set(d['witness']['required']), set(S.WITNESS_REQUIRED))
        self.assertEqual(set(d['passage']['required']), set(S.PASSAGE_REQUIRED))
        self.assertEqual(set(d['alignment']['required']), set(S.ALIGNMENT_REQUIRED))
        self.assertEqual(set(d['provenance']['required']), set(P.REQUIRED))
        self.assertEqual(tuple(d['provenance']['properties']['license_tier']['enum']), G.TIERS)
        self.assertEqual(tuple(d['provenance']['properties']['gate_decision']['enum']), G.DECISIONS)
        self.assertEqual(tuple(d['alignment']['properties']['method']['enum']), S.ALIGN_METHODS)
        self.assertEqual(tuple(d['witness']['properties']['ref_scheme']['enum']), S.REF_SCHEMES)
        self.assertEqual(JSON_SCHEMA['properties']['schema']['const'], S.SCHEMA_ID)
        self.assertEqual(JSON_SCHEMA['properties']['normalization']['const'], N.NORMALIZATION_ID)
        import rights_rule
        self.assertEqual(set(d['provenance']['properties']['rights_basis']['enum']) - {None}, set(rights_rule.BASES))

    def test_tampering_is_caught(self):
        base = EXAMPLE[1]
        cases = {
            'normalized_text is not normalize': lambda s: s['passages'][0].update(normalized_text='x'),
            'sha256 does not match': lambda s: s['passages'][0].update(display_text='Altered.'),
            'passage_id must be': lambda s: s['passages'][0].update(passage_id='other:1.1'),
            'seq must be an increasing': lambda s: s['passages'][1].update(seq=1),
            'repeats': lambda s: s['passages'][1].update(ref='1.1', passage_id=s['passages'][0]['passage_id']),
            'confidence must be 0 to 1': lambda s: s['alignments'][0].update(confidence=1.5),
            'method must be one of': lambda s: s['alignments'][0].update(method='vibes'),
            'license_tier must be one of': lambda s: s['provenance'].update(license_tier='maybe'),
            'carries translation_of': lambda s: s['witness'].pop('translation_of'),
            'BCP 47': lambda s: s['witness'].update(language='Latin'),
            'CC BY 4.0 needs attribution_text': lambda s: s['provenance'].update(license_tier='CC-BY-4.0', attribution_text=None),
            'must have passed the cutoff check': lambda s: s['provenance'].update(cutoff_verified=False),
            'only an admitted file': lambda s: s['provenance'].update(gate_decision='link-only'),
            'held by an owner decision': lambda s: s['provenance'].update(source_path='01_git_repos/AquinasOperaOmnia/a.txt'),
            'SHA-256 of its fetched bytes': lambda s: s['provenance'].update(sha256=None),
        }
        for needle, mutate in cases.items():
            s = copy.deepcopy(base)
            mutate(s)
            self.assertTrue(any(needle in p for p in S.problems(s)), f'{needle}: {S.problems(s)}')


class Alignment(unittest.TestCase):
    def test_shared_ref_both_directions(self):
        grc, la, en = EXAMPLE
        self.assertEqual(la['alignments'], S.align_by_shared_ref(grc, la))
        idx = S.index_alignments(la['alignments'] + en['alignments'])
        latin = 'example.vulgate-clementine.john:1.1'
        self.assertEqual({o for o, *_ in idx[latin]}, {'example.sblgnt.john:1.1', 'example.douay-rheims.john:1.1'})
        self.assertIn((latin, 'shared-ref', 1.0), idx['example.douay-rheims.john:1.1'])

    def test_shared_ref_refuses_provisional_paragraphs_and_other_works(self):
        a, b = copy.deepcopy(EXAMPLE[0]), copy.deepcopy(EXAMPLE[1])
        b['witness']['ref_scheme'] = 'provisional-paragraph'
        with self.assertRaises(ValueError):
            S.align_by_shared_ref(a, b)
        b['witness'].update(ref_scheme='canonical', work_id='bible.mark')
        with self.assertRaises(ValueError):
            S.align_by_shared_ref(a, b)


class ProvenanceMapping(unittest.TestCase):
    def test_source_json_maps_to_our_record(self):
        sc = SIDECARS['sblgnt']
        v = G.gate(sc, path='04_direct_downloads/sblgnt', today=TODAY)
        rec = P.from_sidecar(sc, v, source_repo='hf:CatholicCorpus/catholiccorpus-text', source_revision='a' * 40,
                             source_path='04_direct_downloads/sblgnt/x.txt', sha256='b' * 64, size=10,
                             sidecar_path='04_direct_downloads/sblgnt/_source.json', sidecar_bytes=b'{}',
                             extra_flags=['ocr-noise-suspected'], ingested_at='2026-11-30T00:00:00Z')
        self.assertEqual(set(rec), set(P.PROVENANCE_FIELDS))
        self.assertEqual(rec['source_url'], sc['source_url'])
        self.assertEqual(rec['upstream_url'], sc['upstream_url'])
        self.assertEqual(rec['license_claim'], sc['license'])
        self.assertEqual(rec['attribution_text'], sc['attribution_text'])
        self.assertEqual((rec['license_tier'], rec['gate_decision'], rec['public_build']), ('CC-BY-4.0', 'admit', True))
        self.assertEqual(rec['sidecar_sha256'], P.sha256_bytes(b'{}'))
        self.assertEqual(rec['upstream'], sc)                      # the upstream record is kept whole
        self.assertIn('ocr-noise-suspected', rec['quality_flags'])
        self.assertEqual(rec['quality_flags'], sorted(rec['quality_flags']))
        self.assertEqual(P.problems(rec), [])

    def test_rights_fields_come_from_the_gate_not_the_claim(self):
        sc = SIDECARS['anselm_latin']                              # says "Public Domain", gives no edition year
        rec = P.from_sidecar(sc, G.gate(sc, today=TODAY), source_repo='r', source_revision='v', source_path='p')
        self.assertEqual((rec['license_tier'], rec['gate_decision'], rec['cutoff_verified']),
                         ('needs-cutoff-review', 'review', False))
        self.assertFalse(rec['public_build'])

    def test_missing_fields(self):
        self.assertEqual(P.problems(None), ['provenance missing'])
        self.assertIn('provenance.sha256 missing', P.problems({}))


if __name__ == '__main__':
    unittest.main()
