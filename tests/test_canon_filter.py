"""canon_filter in tools/transcribe_scan.py: keep the translated canons, drop the summary, commentary, and notes."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
from transcribe_scan import canon_filter, leaf_at, leaf_pos  # noqa: E402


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

    def test_summary_label_with_a_stray_quote_or_bar_still_ends_the_canon(self):
        cfg = {'regions': [{'leaves': [1, 1], 'begin': r'^(CANON\b|Text\b)', 'end': r'^[^\w]{0,2}(Su\w{1,4}ary\b|Comment\b)'}]}
        keep = canon_filter(cfg)
        out = keep(1, lines('CANON 5', 'Text. Be it so.', '\u2018Summary. Next canon gloss.', '| Summary. Another.', 'Gloss.'), 1000)
        self.assertEqual([l['text'] for l in out], ['CANON 5', 'Text. Be it so.'])

    def test_vienne_misread_comment_and_symbol_footnotes(self):
        cfg = {'regions': [{'leaves': [1, 3], 'begin': r'^(CANON\b|Text\b)',
                            'end': r'^(Su\w{1,4}ary\b|Co[mnr]{1,3}ent\b|We have thus far considered)', 'dropNotes': True}]}
        keep = canon_filter(cfg)
        a = keep(1, lines('CANON 2', 'Though the city official', 'We do not wish this.', 'Conrment. Neither of the two',
                          '\u00ae2 Principalis officialis episcopi', y0=400), 1000)
        b = keep(2, lines('CANON 3', 'Since it is not in', '\u00b0\u00b0 Third Lateran Council, canon 8', y0=400), 1000)
        c = keep(3, lines('CANON 4', 'Text here.', 'We have thus far considered only those decrees', 'prose'), 1000)
        self.assertEqual([l['text'] for l in a], ['CANON 2', 'Though the city official', 'We do not wish this.'])
        self.assertEqual([l['text'] for l in b], ['CANON 3', 'Since it is not in'])
        self.assertEqual([l['text'] for l in c], ['CANON 4', 'Text here.'])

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


    def test_drop_and_cut_below(self):
        cfg = {'drop': r'^\d{2,3} DECREES OF THE COUNCILS$', 'cutBelow': {'2': 300},
               'regions': [{'leaves': [1, 2], 'begin': r'^CANON\b', 'end': r'^Comment\b'}]}
        keep = canon_filter(cfg)
        a = keep(1, lines('CANON 1', '432 DECREES OF THE COUNCILS', 'We decree.'), 1000)
        b = keep(2, lines('It stands.', 'Also this.', 'Once they were known', 'as such.', y0=200), 1000)
        self.assertEqual([l['text'] for l in a], ['CANON 1', 'We decree.'])
        self.assertEqual([l['text'] for l in b], ['It stands.', 'Also this.'])

    def test_leaf_numbers_follow_leaf_ranges_with_gaps(self):
        # Schroeder's hosting spec: leaves 450 to 459 and others lie between runs, so the page after leaf 449 is leaf 460.
        e = {'edition': 'x', 'firstLeaf': 164, 'lastLeaf': 516, 'leafRanges': [[164, 449], [460, 462], [480, 486], [494, 516]]}
        self.assertEqual([leaf_at(e, k) for k in (0, 285, 286, 288, 289, 295, 296, 318)], [164, 449, 460, 462, 480, 486, 494, 516])
        for leaf in (164, 449, 460, 486, 494, 516):
            self.assertEqual(leaf_at(e, leaf_pos(e, leaf)), leaf)
        one = {'edition': 'y', 'firstLeaf': 10, 'lastLeaf': 20}
        self.assertEqual(leaf_at(one, 3), 13)
        with self.assertRaises(AssertionError):
            leaf_at(e, 319)


if __name__ == '__main__':
    unittest.main()
