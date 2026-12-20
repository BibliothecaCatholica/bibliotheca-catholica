"""tools/auto_map.py drafts chapter maps from a text's own heading blocks and says how far to trust each draft."""
import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import auto_map as A  # noqa: E402
import text_pages as TP  # noqa: E402
from build_text_pages import items_for  # noqa: E402


def starts(wid):
    d = A.draft(wid, TP.WORKS[wid]['edition'])
    return d, [x['start'] for x in d.items], [x['start'] for x in items_for(wid, TP.WORKS[wid], d.B)]


class AutoMap(unittest.TestCase):
    def test_numbers_and_shapes(self):
        self.assertEqual([A.number(x) for x in ('XIV.', '12', 'Twenty-three', 'THIRTEENTH', 'first', 'PAGE')], [14, 12, 23, 13, 1, None])
        self.assertEqual(A.shape('CHAPTER IV.'), ('kw:chapter', 4, ''))
        self.assertEqual(A.shape('BOOK THE SECOND'), ('kw:book', 2, ''))
        self.assertEqual(A.shape('Chapter Twenty-three: of the Abbot'), ('kw:chapter', 23, 'of the Abbot'))
        self.assertEqual(A.shape('DISCOURSE XII.1'), ('kw:discourse', 12, ''))          # a footnote mark against the numeral
        self.assertEqual(A.shape('BOOK ly.'), ('kw:book', None, ''))                      # a numeral the OCR broke
        self.assertEqual(A.shape('IV. THE RETURN OF THE GODS'), ('roman-title', 4, 'THE RETURN OF THE GODS'))
        self.assertEqual(A.shape('Ruth 3'), ('name:ruth', 3, ''))
        self.assertEqual(A.shape('THE SCEPTIC AS A CRITIC')[0], 'caps')
        self.assertIsNone(A.shape('CHAPTER PAGE'))                                        # the column heads of a contents list
        self.assertIsNone(A.shape('The Hat and the Halo . . . . 210'))                    # a contents line
        self.assertIsNone(A.shape('He went out, and it was night. ' * 12))

    def test_drafts_divide_these_books_as_the_hand_made_maps_do(self):
        # scan transcriptions from the home PC, Gutenberg-derived editions, books under several Books, a book of the Bible
        for wid in ('of-the-love-of-god', 'moore-prayer', 'haas-rights-and-wrongs-in-industry', 'generally-speaking', 'resurrection-of-rome',
                    'furfey-mystery-of-iniquity', 'twelve-types', 'orthodoxy', 'story-of-a-soul', 'wisdom-father-brown', 'tales-long-bow',
                    'book-of-ruth-douay-rheims'):
            d, got, want = starts(wid)
            self.assertEqual(got, want, wid)
            if wid != 'story-of-a-soul':  # its last chapter runs into the back matter: the draft says so, a person sets end_before
                self.assertEqual(d.confidence, 'high', (wid, d.checks))

    def test_books_and_divisions_come_from_the_headings_above_a_restart(self):
        d, got, want = starts('of-the-love-of-god')
        self.assertEqual(len(d.spec['books']), 12)
        self.assertGreaterEqual(sum(lab.startswith('Book ') for slug, lab in d.spec['books']), 10)  # one "BOOK" line is lost in the scan text
        self.assertEqual(d.spec['books'][1][1], 'Book II: The Origin of Divine Love')
        self.assertTrue(all(len(p[0]) <= 60 and p[0][3] == 'b' for p in d.spec['parts']))   # slugs past 99 parts: NN-bK-title
        self.assertEqual(len({p[0] for p in d.spec['parts']}), len(d.spec['parts']))

    def test_a_doubtful_draft_says_so(self):
        d, got, want = starts('introduction-to-the-devout-life')    # one chapter of a few lines: kept, and all 119 found
        self.assertEqual(got, want)
        d = A.draft('mirror-of-perfection')                          # chapter numerals the OCR lost: the gaps are named, confidence drops
        self.assertNotEqual(d.confidence, 'high')
        self.assertTrue(any('missing' in c for c in d.checks))
        d = A.draft('the-thing')                                      # essay titles in capitals, an OCR contents list that names only some
        self.assertNotEqual(d.confidence, 'high')

    def test_every_heading_is_a_block_of_the_file(self):
        d = A.draft('moore-prayer')
        blocks = set(d.B)
        for p in d.spec['parts']:
            head = p[3]['text'] if isinstance(p[3], dict) else p[3]
            for h in (head if isinstance(head, tuple) else (head,)):
                self.assertIn(h, blocks)

    def test_render_is_a_works_entry(self):
        d = A.draft('orthodoxy')
        ns = {}
        exec('W={' + d.render() + '}', ns)
        self.assertEqual(ns['W']['orthodoxy']['edition'], TP.WORKS['orthodoxy']['edition'])
        self.assertEqual(len(items_for('orthodoxy', ns['W']['orthodoxy'], d.B)), len(d.items))

    def test_write_edits_the_four_files_and_only_when_every_anchor_is_found(self):
        files = ['tools/text_pages.py', 'tools/build_text_pages.py', 'tools/structure_text.py', 'tests/test_part_d.py']
        with tempfile.TemporaryDirectory() as tmp:
            for f in files:
                (Path(tmp) / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / f, Path(tmp) / f)
            # the same draft under a new work id, written into a copy of the files
            d = A.draft('moore-prayer')
            d.work = dict(d.work, id='moore-prayer-copy')
            real = A.ROOT
            A.ROOT = Path(tmp)
            try:
                self.assertEqual(A.write(d, 'An about line.'), sorted(files))
            finally:
                A.ROOT = real
            for f in files:
                self.assertIn("'moore-prayer-copy'", (Path(tmp) / f).read_text(), f)
            self.assertEqual(subprocess.run([sys.executable, '-c', 'import ast,sys;[ast.parse(open(f).read()) for f in sys.argv[1:]]']
                                            + [str(Path(tmp) / f) for f in files]).returncode, 0)


if __name__ == '__main__':
    unittest.main()
