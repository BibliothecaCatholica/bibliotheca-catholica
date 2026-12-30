"""A page that is empty, looped or missing from the output fails the read gate whatever the book's average (December 30, 2026)."""
import os, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import transcribe_scan as T  # noqa: E402


def words(n, stem):
    return [f'{stem}{i}' for i in range(n)]


class PageFaults(unittest.TestCase):
    def setUp(self):
        self.pages = {leaf: words(300, f'p{leaf}w') for leaf in range(10, 15)}
        self.e = {'edition': 'x', 'firstLeaf': 10, 'lastLeaf': 14}

    def out(self, leave_out=()):
        return [' '.join(w) for leaf, w in self.pages.items() if leaf not in leave_out]

    def test_a_whole_page_missing_from_the_output_is_a_fault(self):
        arch = list(self.pages.items())
        self.assertEqual(T.page_faults(self.e, {'archive': arch}, self.out()), [])
        f = T.page_faults(self.e, {'archive': arch}, self.out(leave_out=[12]))
        self.assertEqual([(x['leaf'], x['kind'], x['engine']) for x in f], [(12, 'missing', 'archive')])
        # 40 words gone is under the 70-word bar; 80 in a row is over it
        short = self.out()
        short[2] = ' '.join(self.pages[12][:100] + self.pages[12][140:])
        self.assertEqual(T.page_faults(self.e, {'archive': arch}, short), [])
        short[2] = ' '.join(self.pages[12][:100] + self.pages[12][180:])
        self.assertEqual([x['leaf'] for x in T.page_faults(self.e, {'archive': arch}, short)], [12])

    def test_a_looped_reading_is_no_witness_and_only_a_loop_in_the_output_fails(self):
        loop = ['i'] * 3632
        self.assertTrue(T.looping(loop))
        self.assertTrue(T.looping(['s', 'm', 'w', 'k'] * 200))
        self.assertTrue(T.looping(self.pages[10] + ['the', 'first', 'of'] * 30))
        self.assertTrue(T.looping(self.pages[10][:50] + [str(n) for n in range(637, 700)]))  # "637 638 639 ..."
        self.assertFalse(T.looping(self.pages[10]))
        self.assertFalse(T.looping(['amen'] * 20))
        genealogy = [w for n in range(60) for w in ('which', 'was', 'the', 'son', 'of', f'name{n}')]
        self.assertFalse(T.looping(genealogy))  # Luke 3: repetitive, but every name differs
        # the output has the page: a looped or counting reading of it is harmless, whoever else read it
        arch = list(self.pages.items())
        self.assertEqual(T.page_faults(self.e, {'archive': arch, 'ocr2': [(12, loop)]}, self.out()), [])
        self.assertEqual(T.page_faults(self.e, {'ocr2': [(12, loop)]}, self.out()), [])  # a blank page the engine filled
        counting = self.pages[12][:200] + [str(n) for n in range(637, 1337)]
        self.assertEqual(T.page_faults(self.e, {'ocr2': [(12, counting)]}, self.out()), [])
        # the looped reading was used: the output itself loops
        used = self.out() + [' '.join(['the', 'first', 'of'] * 40)]
        f = T.page_faults(self.e, {'archive': arch, 'ocr2': [(12, loop)]}, used)
        self.assertEqual([(x['leaf'], x['kind'], x['engine']) for x in f], [(12, 'loop', 'output')])
        # numbers alone are never a lost passage
        numbers = [(12, self.pages[12][:30] + [str(n) for n in range(100)] + self.pages[12][30:60])]
        self.assertEqual(T.page_faults(self.e, {'ocr2': numbers}, self.out()), [])

    def test_no_fetch_skips_a_scan_that_is_not_cached(self):
        import tempfile
        os.environ['BIB_NO_FETCH'] = '1'
        try:
            with tempfile.TemporaryDirectory() as d:
                with self.assertRaises(T.NotCached):
                    T.fetch('nosuchscan00test', d)
        finally:
            del os.environ['BIB_NO_FETCH']

    def test_explained_leaves_and_cut_texts_are_left_out(self):
        arch = list(self.pages.items())
        self.assertEqual(T.page_faults(dict(self.e, acceptedPageFaults=[12]), {'archive': arch}, self.out(leave_out=[12])), [])
        self.assertEqual(T.page_faults(dict(self.e, blankLeaves=[12]), {'archive': arch}, self.out(leave_out=[12])), [])
        self.assertEqual(T.page_faults(dict(self.e, canonsOnly=True), {'archive': arch}, self.out(leave_out=[12])), [])

    def test_a_fault_fails_the_gate_whatever_the_average(self):
        info = {'pageFaults': [{'leaf': 12, 'kind': 'missing', 'engine': 'archive', 'words': 70}]}
        rg = T.read_gate_record(self.e, 100000, 10, info)
        self.assertEqual((rg['readRate'], rg['wordReadRate'], rg['failedOn']), (0.0, 0.9999, 'pageFaults'))
        self.assertEqual(T.gate_passes(rg['readRate'], {}), (False, ['overall']))
        self.assertEqual(T.read_gate_record(self.e, 100000, 10, {})['readRate'], 0.9999)
        os.environ['BIB_PAGE_FAULTS'] = 'report'
        try:
            rg = T.read_gate_record(self.e, 100000, 10, info)
            self.assertEqual(rg['readRate'], 0.9999)
            self.assertEqual(len(rg['pageFaults']), 1)
        finally:
            del os.environ['BIB_PAGE_FAULTS']


if __name__ == '__main__':
    unittest.main()
