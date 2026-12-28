"""tools/ocr_damage.py (Round 8, Job C3 proposal): the four kinds of damage the read gate misses."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import ocr_damage as D  # noqa: E402
import transcribe_scan as T  # noqa: E402


class Damage(unittest.TestCase):
    def test_kinds(self):
        acc, ver = {'café'}, {'Kraków'}
        self.assertEqual(D.kind('Cloriviére:', acc, ver), 'accent-in-word')
        self.assertEqual(D.kind('“IIX\\ovcuos', acc, ver), 'symbol-in-word')
        self.assertEqual(D.kind('1bid.,', acc, ver), 'digit-glued')
        self.assertEqual(D.kind('Church.*°', acc, ver), 'note-mark')
        for fine in ('café', 'Kraków', '1944', '2nd', '8vo', 'the', 'Œuvres'):
            self.assertIsNone(D.kind(fine, acc, ver), fine)

    def test_the_current_gate_misses_them(self):
        V = T.vocabulary()
        # Scorer version 2 (December 11, 2026) counts a word with an accent as a whole word: an unverified "Cloriviére" is now unread
        # (the first kind this proposal named). Since December 28, 2026 a mark between two letters is unread too (the second kind;
        # 3,806 such tokens stood in 129 hosted editions). The other two kinds are still missed.
        self.assertEqual(T.repair('Cloriviére', V)[1], 'unknown')
        self.assertEqual(T.repair('IIX\\ovcuos', V)[1], 'unknown')
        for tok in ('1bid', '*°'):
            self.assertNotEqual(T.repair(tok, V)[1], 'unknown', tok)  # why this proposal exists


if __name__ == '__main__':
    unittest.main()
