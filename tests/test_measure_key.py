"""measure_key: a job reports the score of its own book, never of another book scored in the same folder."""
import contextlib, io, json, os, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import measure_key as MK  # noqa: E402


def record(edition, rate, third=0):
    return {'edition': edition, 'ia': edition, 'readGate': {
        'readRate': rate, 'lineChoices': {'archive.org': 10},
        'thirdOcr': {'lineChoices': {'unlimited-ocr': third}}}}


class OwnBookOnly(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.measure = self.dir / 'measure'
        self.measure.mkdir()

    def spec(self, *editions):
        p = self.dir / 'spec.json'
        p.write_text(json.dumps([{'edition': e, 'ia': e} for e in editions]))
        return p

    def put(self, edition, rate, third=0, name=None):
        p = self.measure / f'{name or edition}.json'
        p.write_text(json.dumps(record(edition, rate, third)))
        return p

    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = MK.main([str(a) for a in args])
        return rc, out.getvalue().strip(), err.getvalue().strip()

    def test_another_books_lower_score_in_the_same_folder_is_ignored(self):
        # the case of Dec 27 2026: a second run wrote a 62.37% book while this 88.21% book was being scored
        self.put('ia-daniel', 0.8821, third=4055)
        self.put('mdz-other-ne', 0.6237, third=9)
        self.assertEqual(self.run_main(self.spec('ia-daniel'), self.measure), (0, '88.21%\t4055', ''))

    def test_a_multi_part_spec_reports_its_lowest_part_and_all_third_ocr_lines(self):
        self.put('part-1', 0.9961, third=3)
        self.put('part-2', 0.9412, third=4)
        self.put('stranger', 0.5)
        self.assertEqual(self.run_main(self.spec('part-1', 'part-2'), self.measure)[1], '94.12%\t7')
        self.assertEqual(self.run_main(self.spec('part-1', 'part-2'), self.measure, '--edition', 'part-1')[1], '99.61%\t3')

    def test_a_missing_score_file_fails_instead_of_borrowing_one(self):
        self.put('stranger', 0.99)
        rc, out, err = self.run_main(self.spec('ia-daniel'), self.measure)
        self.assertEqual((rc, out), (1, ''))
        self.assertIn('no score file for ia-daniel', err)

    def test_a_file_that_names_a_different_edition_fails(self):
        self.put('mdz-other-ne', 0.6237, name='ia-daniel')
        rc, out, err = self.run_main(self.spec('ia-daniel'), self.measure)
        self.assertEqual((rc, out), (1, ''))
        self.assertIn("names edition 'mdz-other-ne'", err)

    def test_a_score_file_left_from_an_earlier_run_fails_with_newer(self):
        old = self.put('ia-daniel', 0.8821)
        stamp = self.dir / 'stamp'
        stamp.write_text('')
        os.utime(old, (stamp.stat().st_mtime - 60,) * 2)
        rc, out, err = self.run_main(self.spec('ia-daniel'), self.measure, '--newer', stamp)
        self.assertEqual((rc, out), (1, ''))
        self.assertIn('older than this run', err)
        os.utime(old, (stamp.stat().st_mtime + 60,) * 2)
        self.assertEqual(self.run_main(self.spec('ia-daniel'), self.measure, '--newer', stamp)[0], 0)

    def test_an_edition_asked_for_that_the_spec_lacks_fails(self):
        self.put('ia-daniel', 0.8821)
        self.assertEqual(self.run_main(self.spec('ia-daniel'), self.measure, '--edition', 'nope')[0], 1)

    def test_whole_percentages_print_without_a_trailing_zero(self):
        self.put('a', 0.0)
        self.assertEqual(self.run_main(self.spec('a'), self.measure)[1], '0%\t0')


if __name__ == '__main__':
    unittest.main()
