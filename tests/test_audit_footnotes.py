"""tools/audit_footnotes.py: read-only footnote audit; each signal on a small fixture."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import audit_footnotes as A  # noqa: E402


def signals(text):
    return {s for _, s, _ in A.audit_text(text)}


class AuditFootnotes(unittest.TestCase):
    def test_note_paragraph(self):
        self.assertIn('note', signals('Body text.\n\n[Note: * A printed footnote.]\n\nMore text.'))

    def test_page_number_debris(self):
        self.assertIn('pagenum', signals('Body text.\n\n[ 68 J\n\nMore text.'))

    def test_marker_paragraph_and_inline_mark(self):
        self.assertIn('marker', signals('Body text.\n\n* A note at the foot.'))
        self.assertIn('inline', signals('He said so* and went on.'))

    def test_note_splitting_a_sentence(self):
        found = A.audit_text('The argument runs on and\n\n* Cf. the earlier chapter.\n\nand then concludes.')
        self.assertIn((1, 'split', '* Cf. the earlier chapter.'), found)

    def test_clean_text_and_transcription_fences(self):
        self.assertEqual(A.audit_text('*** START OF THE TRANSCRIPTION ***\nTitle\n\nA clean paragraph.\n\nAnother one.'), [])

    def test_reads_nothing_it_may_change(self):
        self.assertFalse(hasattr(A, 'write_text'))


if __name__ == '__main__':
    unittest.main()
