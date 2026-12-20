"""EPUB line breaks (December 20, 2026): e-readers collapse a paragraph's line breaks, which ran verse together. A block
whose breaks are the book's own gets class reading-lines (white-space: pre-wrap); wrapped prose keeps flowing."""
import json, re, sys, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_epub as BE  # noqa: E402

M = json.loads((ROOT / 'data/epubs.json').read_text())['epubs']
PROSE = ('The only possible excuse for this book is that it is an answer to a\nchallenge. Even a bad shot is dignified '
         'when he accepts a duel. When\nsome time ago I published a series of hasty but sincere papers, under')
VERSE = 'Midway upon the journey of our life\n    I found myself within a forest dark,\n    For the straightforward pathway had been lost.'


def body(ed):
    z = zipfile.ZipFile(ROOT / M[ed]['path'])
    return ''.join(z.read(n).decode() for n in z.namelist() if re.search(r'OEBPS/ch\d+\.xhtml$', n)), z.read('OEBPS/style.css').decode()


class EpubLines(unittest.TestCase):
    def test_rule(self):
        self.assertFalse(BE.keeps_lines(PROSE, 70))
        self.assertTrue(BE.keeps_lines(VERSE, 70))
        self.assertFalse(BE.keeps_lines('One line only', 70))
        # one early break in a long paragraph is not verse; in a verse book any short or indented line keeps the block
        self.assertFalse(BE.keeps_lines('A short sentence.\n' + PROSE, 70))
        self.assertTrue(BE.keeps_lines('A short sentence.\n' + PROSE, 70, True))
        self.assertFalse(BE.keeps_lines(PROSE, 70, True))

    def test_class_is_added_without_touching_the_text(self):
        self.assertEqual(BE.lines_class('<p>' + VERSE + '</p>', VERSE, 70), '<p class="reading-lines">' + VERSE + '</p>')
        self.assertEqual(BE.lines_class('<p class="reading-heading">' + VERSE + '</p>', VERSE, 70),
                         '<p class="reading-heading reading-lines">' + VERSE + '</p>')
        for kept in ('reading-prose', 'reading-verse', 'reading-contents'):
            f = '<p class="%s">%s</p>' % (kept, VERSE)
            self.assertEqual(BE.lines_class(f, VERSE, 70), f)
        self.assertEqual(BE.lines_class('<p>' + PROSE + '</p>', PROSE, 70), '<p>' + PROSE + '</p>')

    def test_published_verse_keeps_its_lines_and_prose_flows(self):
        for ed, low in (('pg-1004-r2', 0.99), ('pg-1719-r2', 0.95), ('pg-12037-r2', 0.95)):  # Divine Comedy, White Horse, Wild Knight
            text, css = body(ed)
            self.assertIn('.reading-lines{white-space:pre-wrap}', css)
            multi = [c for c, b in re.findall(r'<p(?: class="([^"]*)")?>(.*?)</p>', text, flags=re.S) if '\n' in b]
            self.assertGreaterEqual(sum('reading-lines' in c for c in multi) / len(multi), low, ed)
        text, _ = body('pg-130-r2')  # Orthodoxy: prose
        multi = [c for c, b in re.findall(r'<p(?: class="([^"]*)")?>(.*?)</p>', text, flags=re.S) if '\n' in b]
        self.assertLess(sum('reading-lines' in c for c in multi) / len(multi), 0.05)


if __name__ == '__main__':
    unittest.main()
