"""tools/draft_text_map.py reproduces hand-made chapter maps from the texts' own headings (agent efficiency)."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import draft_text_map as D  # noqa: E402
import text_pages as TP  # noqa: E402
from build_text_pages import items_for, text_end  # noqa: E402


def heads(parts):
    return [tuple(' '.join(x.split()) for x in (p[3] if isinstance(p[3], tuple) else (p[3],))) for p in parts]


class DraftTextMap(unittest.TestCase):
    def test_drafts_match_hand_maps(self):
        for wid in ('orthodoxy', 'heretics', 'ball-and-cross', 'man-thursday', 'chesterton-francis', 'grammar-assent',
                    'apologia', 'virgin-saints-and-martyrs', 'incredulity-father-brown'):
            spec, items = D.draft(wid)
            self.assertEqual(heads(spec['parts']), heads(TP.WORKS[wid]['parts']), wid)
            self.assertEqual(len(items), len(TP.WORKS[wid]['parts']), wid)

    def test_end_of_book_without_a_gutenberg_marker(self):
        # a scan transcription closes with its own marker; a file with no marker is read to its end
        self.assertEqual(text_end(['a', 'b', '*** END OF THE TRANSCRIPTION ***']), 2)
        self.assertEqual(text_end(['a', 'b']), 2)
        B = ['Front.', 'CHAPTER I', 'First words here.', 'CHAPTER II', 'Last words here.']
        spec = dict(start_after='Front.', parts=[('01-a', '1', 'A', 'CHAPTER I', '', ''), ('02-b', '2', 'B', 'CHAPTER II', '', '')])
        self.assertEqual(items_for('x', spec, B)[-1]['end'], 4)

    def test_repeated_heading_is_written_with_its_occurrence(self):
        B = ['Front.', 'I', 'text', 'I', 'text']
        self.assertEqual(D.which(B, 'I', 3, 0, 5), {'text': 'I', 'occurrence': 2})
        self.assertEqual(D.which(B, 'Front.', 0, -1, 5), 'Front.')

    def test_a_final_line_with_nothing_after_it_is_not_a_heading(self):
        spec, items = D.draft('moore-prayer')  # its index ends in a line that looks like a heading
        self.assertEqual(len(spec['parts']), len(items))

    def test_render_is_a_works_entry(self):
        spec, _ = D.draft('orthodoxy')
        ns = {}
        exec('W={' + D.render('orthodoxy', spec) + '}', ns)
        self.assertEqual(ns['W']['orthodoxy']['edition'], 'pg-130-r2')
        self.assertTrue(all(len(p[0]) <= 60 for p in ns['W']['orthodoxy']['parts']))


if __name__ == '__main__':
    unittest.main()
