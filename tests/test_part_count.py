"""'<Noun> N of M' on chapter pages counts numbered parts only (site sweep, December 22, 2026)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_static as BS  # noqa: E402

TP = json.loads((ROOT / 'data/text-pages.json').read_text())['works']


def counts(wid):
    return {x['num']: BS.part_of(TP[wid], x) for x in TP[wid]['items']}


class PartCountTest(unittest.TestCase):
    def test_front_and_back_matter_is_not_counted(self):
        c = counts('city-of-god')
        self.assertEqual((c['I'], c['XIII'], c['XIV'], c['XXII']), (' of 22',) * 4)
        self.assertEqual([c[n] for n in ('Preface', 'Volume I', 'Volume II', 'Indexes')], [''] * 4)
        self.assertEqual(set(counts('orthodoxy').values()), {' of 9'})

    def test_numbering_that_starts_again_is_counted_book_by_book(self):
        d = TP['dialogues-of-saint-gregory']
        self.assertEqual(BS.part_of(d, next(x for x in d['items'] if x['num'] == 'LX')), ' of 60')

    def test_a_selection_claims_no_total(self):
        self.assertEqual(set(counts('aquinas-prayer-contemplative').values()), {''})


if __name__ == '__main__':
    unittest.main()
