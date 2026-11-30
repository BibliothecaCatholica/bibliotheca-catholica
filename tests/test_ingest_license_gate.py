"""The ingestion license gate and its cutoff check (tools/ingest/license_gate.py).

The cutoff is never written here as a fixed year: every comparison goes through rights_rule.pd_last_year() on a
fixed date, so these tests keep passing as the line moves each January 1.
"""
import datetime
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import rights_rule as RR  # noqa: E402
from ingest import license_gate as G  # noqa: E402

SIDECARS = json.loads((ROOT / 'tests/fixtures/ingest/sidecars.json').read_text())
TODAY = datetime.date(2026, 11, 30)
LINE = RR.pd_last_year(TODAY)


def gate(name_or_sidecar, **kw):
    sc = SIDECARS[name_or_sidecar] if isinstance(name_or_sidecar, str) else name_or_sidecar
    return G.gate(sc, today=TODAY, **kw)


def pd(year, **extra):
    return {'license': 'Public Domain', 'credit': {'publication_year': year}, **extra}


class Tiers(unittest.TestCase):
    def test_every_tier_maps_to_one_decision(self):
        self.assertEqual(set(G.DECISION), set(G.TIERS))
        self.assertLessEqual(set(G.DECISION.values()), set(G.DECISIONS))
        self.assertEqual(G.normalize_tier('needs-1931-review'), 'needs-cutoff-review')
        with self.assertRaises(ValueError):
            G.normalize_tier('maybe')

    def test_real_sidecars(self):
        expect = {
            'aquinas_opera_omnia': ('needs-cutoff-review', 'review'),  # owner hold: no named pre-line source edition
            'byzantine_majority': ('PD', 'admit'),            # The Unlicense: a dedication, not a date
            'council_of_trent': ('PD', 'admit'),              # "CC0 if from EEBO-TCP" is conditional: the 1848 date decides
            'catholic_encyclopedia': ('PD', 'admit'),
            'true_devotion': ('PD', 'admit'),                 # "19th century" translation
            'sblgnt': ('CC-BY-4.0', 'admit'),
            'rahlfs_lxx': ('CC-BY-NC-SA', 'link-only'),
            'corpus_corporum': ('NC-other', 'link-only'),
            'cc_hippocratic_per_file': ('NC-other', 'link-only'),
            'csel_dev': ('needs-cutoff-review', 'review'),    # series continues past the line
            'anselm_latin': ('needs-cutoff-review', 'review'),  # "medieval" dates the author, not the edition
            'hymns': ('needs-cutoff-review', 'review'),       # "1000-1900+" is open-ended
            'ebible': ('unverified', 'review'),               # varies per translation
            'divine_office': ('unverified', 'review'),        # "Unclear"
        }
        for name, (tier, decision) in expect.items():
            v = gate(name)
            self.assertEqual((v.tier, v.decision), (tier, decision), f'{name}: {v.reasons}')
            self.assertEqual(v.public_build, decision == 'admit', name)

    def test_dedication_and_date_bases(self):
        self.assertEqual(gate('byzantine_majority').cutoff_basis, 'dedication')
        self.assertEqual(gate('byzantine_majority').rights_basis, 'open-license')
        v = gate('council_of_trent')
        self.assertEqual((v.cutoff_basis, v.rights_basis, v.first_published_year), ('date', 'pd-date', 1848))
        self.assertTrue(v.cutoff_verified)

    def test_flags_report_doubtful_upstream_reasoning(self):
        self.assertIn('later-year-in-rights-details', gate('aquinas_opera_omnia').flags)   # names the 1947 printing
        self.assertIn('upstream-uses-1928-line', gate('aquinas_opera_omnia').flags)
        self.assertIn('upstream-life-plus-70-reasoning', gate('catholic_encyclopedia').flags)
        self.assertIn('boilerplate-rights-claim', gate('cc_hippocratic_per_file').flags)   # "Migne" for a Hakkert text
        self.assertIn('additional-terms', gate('sblgnt').flags)


class Cutoff(unittest.TestCase):
    def test_line_comes_from_rights_rule(self):
        self.assertEqual(gate(pd('1900')).cutoff_year, LINE)

    def test_on_and_after_the_line(self):
        self.assertEqual(gate(pd(str(LINE))).decision, 'admit')
        v = gate(pd(str(LINE + 1)))
        self.assertEqual((v.tier, v.decision), ('needs-cutoff-review', 'review'))
        self.assertFalse(v.cutoff_verified)

    def test_line_moves_each_january_first(self):
        year = LINE + 1
        self.assertEqual(G.gate(pd(str(year)), today=TODAY).decision, 'review')
        self.assertEqual(G.gate(pd(str(year)), today=RR.pd_enters(year)).decision, 'admit')

    def test_latest_year_of_a_range_decides(self):
        self.assertEqual(gate(pd(f'1911-{LINE + 3}')).decision, 'review')
        self.assertEqual(G.latest_year('1911–1925 (English); 13th century (Latin)'), 1925)
        self.assertEqual(G.latest_year('Original: early 1700s; English translation: 19th century'), 1900)
        self.assertIsNone(G.latest_year('Various (1000-1900+)'))
        self.assertIsNone(G.latest_year('Various'))
        self.assertIsNone(G.latest_year(None))

    def test_no_year_fails_closed(self):
        v = gate({'license': 'Public Domain', 'credit': {}})
        self.assertEqual(v.tier, 'needs-cutoff-review')
        self.assertIn('no edition year', v.reasons[-1])

    def test_post_line_critical_edition_in_a_watch_series(self):
        sc = {**pd('1866-1928'), 'source_name': 'CSEL volumes'}
        self.assertEqual(gate(sc).tier, 'needs-cutoff-review')
        self.assertEqual(gate(sc, file_year=1887).decision, 'admit')          # a per-volume year clears it
        self.assertEqual(gate(sc, file_year=LINE + 20).decision, 'review')    # a later volume does not
        self.assertEqual(gate({**pd('1990'), 'source_name': 'Sources Chrétiennes 1990'}).decision, 'review')

    def test_year_in_the_path(self):
        self.assertEqual(gate(pd('1570'), path=f'14_liturgical_expansion/missale_romanum_{LINE + 32}').decision, 'review')
        self.assertEqual(G.gate(None, path=f'x/missale_{LINE + 32}', today=TODAY).tier, 'needs-cutoff-review')


class FailClosed(unittest.TestCase):
    def test_no_sidecar(self):
        v = G.gate(None, path='13_mystics/therese', collection='13_mystics', today=TODAY)
        self.assertEqual((v.tier, v.decision), ('unverified', 'review'))

    def test_modern_magisterium_excluded_whatever_the_sidecar_says(self):
        v = gate(pd('1900'), collection='17_modern_magisterium')
        self.assertEqual((v.tier, v.decision), ('script-only', 'exclude'))
        self.assertEqual(gate({'license': 'Copyright Libreria Editrice Vaticana'}).tier, 'script-only')
        self.assertEqual(gate({'license': 'All rights reserved'}).decision, 'exclude')

    def test_cc_by_needs_its_attribution(self):
        sc = {**SIDECARS['sblgnt'], 'attribution_text': ''}
        self.assertEqual(gate(sc).tier, 'unverified')
        v = gate('sblgnt')
        self.assertTrue(v.attribution_required)
        self.assertIn('Society of Biblical Literature', v.attribution_text)

    def test_licenses_outside_the_list(self):
        self.assertEqual(gate({'license': 'CC BY-SA 4.0'}).tier, 'unverified')
        self.assertEqual(gate({'license': 'CC BY-NC 4.0'}).tier, 'NC-other')
        self.assertEqual(gate({'license': 'CC BY-NC-SA 4.0'}).decision, 'link-only')
        self.assertEqual(gate({'license': ''}).tier, 'unverified')
        self.assertEqual(gate({'license': 'Freely available'}).tier, 'unverified')


class OwnerDecisions(unittest.TestCase):
    """The owner's rulings on the open-corpora edge cases: Aquinas Opera Omnia held, SBLGNT approved with its
    extra-license note still flagged, and non-commercial sources link-only with no non-public build."""
    AQ = '01_git_repos/AquinasOperaOmnia'

    def test_aquinas_opera_omnia_is_held_not_admitted(self):
        v = gate('aquinas_opera_omnia', path=self.AQ, collection='01_git_repos')
        self.assertEqual((v.tier, v.decision, v.hold), ('needs-cutoff-review', 'review', 'aquinas-opera-omnia'))
        self.assertFalse(v.public_build)
        self.assertFalse(v.cutoff_verified)
        self.assertIsNone(v.rights_basis)
        self.assertIn('owner-hold', v.flags)
        self.assertIn('later-year-in-rights-details', v.flags)       # the 1947 printing is still reported
        self.assertTrue(any('named source edition' in r for r in v.reasons), v.reasons)

    def test_aquinas_hold_matches_by_unit_file_or_source_url(self):
        self.assertEqual(G.hold_for(self.AQ), 'aquinas-opera-omnia')
        self.assertEqual(G.hold_for(f'{self.AQ}/summa/prima_pars.txt'), 'aquinas-opera-omnia')
        self.assertEqual(G.hold_for('', SIDECARS['aquinas_opera_omnia']), 'aquinas-opera-omnia')
        self.assertIsNone(G.hold_for('01_git_repos/AquinasOperaOmniaX'))
        self.assertIsNone(G.hold_for('05_ccel/summa_theologiae', SIDECARS['catholic_encyclopedia']))
        # Without the sidecar's URL, the unit path alone holds it; without a sidecar at all, it is still held.
        bare = {k: v for k, v in SIDECARS['aquinas_opera_omnia'].items() if k not in ('source_url', 'upstream_url')}
        self.assertEqual(gate(bare, path=self.AQ).hold, 'aquinas-opera-omnia')
        v = G.gate(None, path=self.AQ, today=TODAY)
        self.assertEqual((v.decision, v.hold), ('review', 'aquinas-opera-omnia'))

    def test_aquinas_hold_survives_a_per_file_year_and_a_later_line(self):
        self.assertEqual(gate('aquinas_opera_omnia', path=self.AQ, file_year=1911).decision, 'review')
        later = RR.pd_enters(1947)                                     # even once the 1947 printing is public domain
        self.assertEqual(G.gate(SIDECARS['aquinas_opera_omnia'], path=self.AQ, today=later).decision, 'review')

    def test_sblgnt_stays_admitted_with_its_extra_license_note_flagged(self):
        v = gate('sblgnt', path='04_direct_downloads/sblgnt')
        self.assertEqual((v.tier, v.decision, v.rights_basis, v.hold), ('CC-BY-4.0', 'admit', 'open-license', None))
        self.assertTrue(v.public_build)
        self.assertTrue(v.attribution_required)
        self.assertIn('additional-terms', v.flags)

    def test_non_commercial_sources_are_link_only(self):
        self.assertEqual(G.DECISION['CC-BY-NC-SA'], 'link-only')
        self.assertEqual(G.DECISION['NC-other'], 'link-only')
        self.assertNotIn('quarantine', G.DECISIONS)                  # no decision leads to a non-public build
        for name in ('rahlfs_lxx', 'corpus_corporum', 'cc_hippocratic_per_file'):
            v = gate(name)
            self.assertEqual(v.decision, 'link-only', name)
            self.assertFalse(v.public_build, name)


if __name__ == '__main__':
    unittest.main()
