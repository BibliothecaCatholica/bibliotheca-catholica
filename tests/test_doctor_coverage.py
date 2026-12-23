"""Tests for the computed 38-Doctor coverage audit (tools/doctor_coverage.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import doctor_coverage as DC  # noqa: E402


class DoctorCoverageTests(unittest.TestCase):
    def test_all_38_doctors_accounted_for(self):
        report = DC.compute_coverage(ROOT)
        s = report['summary']
        rows = report['doctors']
        self.assertEqual(s['totalDoctors'], 38)
        self.assertEqual(len(rows), 38)
        self.assertEqual(s['withHostedWorks'] + s['zeroHostedWorks'], 38)
        self.assertEqual(sum(s['trackCounts'].values()), 38)

    def test_eastern_doctor_tagging_is_exact(self):
        report = DC.compute_coverage(ROOT)
        eastern = {r['id'] for r in report['doctors'] if r['tradition'] == 'eastern'}
        self.assertEqual(eastern, set(DC.EASTERN_DOCTORS))
        self.assertEqual(len(eastern), 9)
        self.assertNotIn('peter-chrysologus', eastern)

    def test_markdown_has_no_em_or_en_dashes(self):
        report = DC.compute_coverage(ROOT)
        md = DC.format_markdown(report)
        self.assertIn('# Doctor of the Church Coverage Audit', md)
        self.assertNotIn('\u2014', md)
        self.assertNotIn('\u2013', md)

    def test_json_serializable_and_matches_library_counts(self):
        report = DC.compute_coverage(ROOT)
        dumped = json.dumps(report)
        reloaded = json.loads(dumped)
        total_from_rows = sum(r['hostedCount'] for r in reloaded['doctors'])
        self.assertEqual(total_from_rows, reloaded['summary']['totalHostedDoctorWorks'])

    def test_queue_dir_matching(self):
        with tempfile.TemporaryDirectory() as td:
            qdir = Path(td)
            (qdir / '2-9001-basil.json').write_text(
                json.dumps({'id': 'gpu-basil-spir', 'title': 'On the Holy Spirit', 'author': 'St. Basil the Great'}),
                encoding='utf-8',
            )
            report = DC.compute_coverage(ROOT, queue_dir=qdir)
            basil = next(r for r in report['doctors'] if r['id'] == 'basil-the-great')
            self.assertEqual(basil['queuedMatches'], ['2-9001-basil.json'])


if __name__ == '__main__':
    unittest.main()
