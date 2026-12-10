"""canon_filter in tools/transcribe_scan.py: keep the translated canons, drop the summary, commentary, and notes."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
from transcribe_scan import bounded, canon_filter  # noqa: E402


def lines(*texts, y0=100):
    return [{'text': t, 'y': y0 + 50 * i, 'h': 40} for i, t in enumerate(texts)]


class CanonFilterTest(unittest.TestCase):
    CFG = {'regions': [{'leaves': [1, 3], 'begin': r'^(CANON\b|Text\b)', 'end': r'^(Su\w{1,4}ary\b|Comment\b)',
                        'label': r'^Text\W{0,2}\s*', 'dropNotes': True}]}

    def test_canon_runs_across_a_page_break(self):
        keep = canon_filter(self.CFG)
        a = keep(1, lines('CANON 1', 'Summary. A short gloss.', 'Text. We decree that', 'bishops shall'), 1000)
        b = keep(2, lines('reside in their sees.', 'Comment. Schroeder explains.', '3 Mansi, XX, 1'), 1000)
        self.assertEqual([l['text'] for l in a], ['CANON 1', 'We decree that', 'bishops shall'])
        self.assertEqual([l['text'] for l in b], ['reside in their sees.'])

    def test_misread_summary_label_still_ends_the_canon(self):
        keep = canon_filter(self.CFG)
        out = keep(1, lines('CANON 2', 'Text. Be it so.', 'Sunrmary. Not part.', 'History of it.'), 1000)
        self.assertEqual([l['text'] for l in out], ['CANON 2', 'Be it so.'])

    def test_footnote_block_is_cut(self):
        keep = canon_filter(self.CFG)
        out = keep(1, [{'text': 'CANON 3', 'y': 100, 'h': 40}, {'text': 'Text. Decreed.', 'y': 150, 'h': 40},
                       {'text': '20 That is, the remission', 'y': 800, 'h': 30}, {'text': 'of penalty.', 'y': 850, 'h': 30}], 1000)
        self.assertEqual([l['text'] for l in out], ['CANON 3', 'Decreed.'])

    def test_from_anchor_and_leaf_limits(self):
        keep = canon_filter({'regions': [{'leaves': [5, 6], 'from': r'^Wishing'}]})
        self.assertEqual(keep(4, lines('Wishing early'), 1000), [])
        out = keep(5, lines('History here', 'Wishing to remove', 'we revoke'), 1000)
        self.assertEqual([l['text'] for l in out], ['Wishing to remove', 'we revoke'])
        self.assertEqual([l['text'] for l in keep(6, lines('more decree'), 1000)], ['more decree'])
        self.assertEqual(keep(7, lines('outside'), 1000), [])


class BoundedTest(unittest.TestCase):
    PARAS = [['front', 'matter'], ['DOGMATIC CONSTITUTION'], ['body'], ['the end.'], ['back matter']]

    def test_start_only_runs_to_the_last_paragraph(self):
        self.assertEqual(bounded(self.PARAS, {'startsWith': 'DOGMATIC'}), self.PARAS[1:])

    def test_start_and_end(self):
        self.assertEqual(bounded(self.PARAS, {'startsWith': 'DOGMATIC', 'endsWith': 'the end.'}), self.PARAS[1:4])

    def test_neither_keeps_everything(self):
        self.assertEqual(bounded(self.PARAS, {}), self.PARAS)


if __name__ == '__main__':
    unittest.main()
