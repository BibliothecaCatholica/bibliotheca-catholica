"""The hosting rule is stated once, in tools/rights_rule.py (owner rule change, November 15, 2026)."""
import datetime, re, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import rights_rule as RR  # noqa: E402


class RightsRule(unittest.TestCase):
    def test_line_moves_each_january_first(self):
        self.assertEqual(RR.pd_last_year(datetime.date(2026, 1, 1)), 1930)
        self.assertEqual(RR.pd_last_year(datetime.date(2026, 12, 31)), 1930)
        self.assertEqual(RR.pd_last_year(datetime.date(2027, 1, 1)), 1931)
        self.assertTrue(RR.pd_by_date(1930, datetime.date(2026, 6, 1)))
        self.assertFalse(RR.pd_by_date(1931, datetime.date(2026, 6, 1)))
        self.assertFalse(RR.pd_by_date(None))
        self.assertEqual(RR.pd_enters(1935), datetime.date(2031, 1, 1))

    def test_sentence_names_the_year_and_fails_closed(self):
        s = RR.rule_sentence(datetime.date(2026, 11, 15))
        self.assertIn('in 2026, that means first published in 1930 or earlier', s)
        self.assertIn('moves forward one year each January 1', s)
        self.assertIn('When we cannot confirm a book’s rights, we do not host it', s)
        self.assertNotIn('—', s)

    def test_no_hard_coded_cutoff_in_rule_copy(self):
        # The rule's wording lives in rights_rule.py; these sources must not restate a fixed year as the rule.
        for path in ('AGENTS.md', 'README.md', 'docs/PROJECT-RULES.md', 'docs/RIGHTS.md', 'CONTRIBUTING.md',
                     'tools/rights_pages.py', 'tools/site_copy.py', 'tools/build_text_archive.py', 'scripts/rights.js'):
            text = (ROOT / path).read_text()
            self.assertIsNone(re.search(r'(?i)pre-1931 (selection )?rule|1931 rule|published before 1931 and', text), path)

    def _base_intake(self):
        return {
            'imprintYear': 1910,
            'copyrightYears': [1910],
            'claimant': 'Burns and Oates',
            'renewalNotice': 'n',
            'nullReason': None,
            'underlyingWork': {
                'present': 'present',
                'status': 'pd_us',
                'year': 1900,
                'evidence': 'First published 1900.',
            },
            'translationLayer': {
                'present': 'present',
                'status': 'pd_us',
                'year': 1910,
                'evidence': 'Title page imprint 1910.',
            },
            'editorialApparatus': {
                'present': 'absent',
            },
        }

    def test_intake_blocks_modern_translation_of_pd_original(self):
        rec = self._base_intake()
        rec['translationLayer'] = {
            'present': 'present',
            'status': 'in_copyright',
            'year': 1965,
            'evidence': 'Copyright 1965 by modern translator.',
        }
        res = RR.evaluate_intake(rec, datetime.date(2026, 12, 23))
        self.assertFalse(res['hostable'])
        self.assertEqual(res['blockingLayers'], ['translationLayer'])
        self.assertIsNone(res['basis'])

    def test_intake_allows_all_pd_layers(self):
        rec = self._base_intake()
        res = RR.evaluate_intake(rec, datetime.date(2026, 12, 23))
        self.assertTrue(res['hostable'])
        self.assertEqual(res['basis'], 'pd-date')
        self.assertEqual(res['blockingLayers'], [])
        self.assertEqual(res['problems'], [])

    def test_intake_forbids_prose_verdict_key(self):
        rec = self._base_intake()
        rec['verdict'] = 'probably public domain'
        probs = RR.intake_problems(rec)
        self.assertTrue(any('verdict field forbidden' in p for p in probs))
        res = RR.evaluate_intake(rec, datetime.date(2026, 12, 23))
        self.assertFalse(res['hostable'])

    def test_intake_requires_null_reason_when_imprint_year_missing(self):
        rec = self._base_intake()
        rec['imprintYear'] = None
        rec['nullReason'] = None
        probs = RR.intake_problems(rec)
        self.assertTrue(any('nullReason' in p for p in probs))

    def test_intake_fails_closed_on_unknown_and_pd_foreign(self):
        rec = self._base_intake()
        rec['editorialApparatus'] = {'present': 'unknown'}
        res = RR.evaluate_intake(rec, datetime.date(2026, 12, 23))
        self.assertFalse(res['hostable'])
        self.assertEqual(res['blockingLayers'], ['editorialApparatus'])

        rec2 = self._base_intake()
        rec2['translationLayer'] = {
            'present': 'present',
            'status': 'pd_foreign',
            'year': 1940,
            'evidence': 'Public domain in France only.',
        }
        res2 = RR.evaluate_intake(rec2, datetime.date(2026, 12, 23))
        self.assertFalse(res2['hostable'])
        self.assertEqual(res2['blockingLayers'], ['translationLayer'])


if __name__ == '__main__':
    unittest.main()
