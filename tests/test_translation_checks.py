"""tools/translation_checks.py: the scripted checks on a machine-assisted translation (rule 13)."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import translation_checks as TC  # noqa: E402

LA = "Dixit Dominus Domino meo.\n\nVidit Augustinus in capite XII anno 354.\n\nEt Pater misit Filium."
OK = "The Lord said to my Lord.\n\nAugustine saw it in chapter XII in the year 354.\n\nAnd the Father sent the Son."


class TranslationChecks(unittest.TestCase):
    def test_clean_translation_has_no_flags(self):
        self.assertEqual(TC.check(LA, OK), [])

    def test_block_count_is_checked_first(self):
        f = TC.check(LA, OK.rsplit('\n\n', 1)[0])
        self.assertEqual([x['check'] for x in f], ['count'])

    def test_numbers_names_and_length(self):
        bad = OK.replace('354', '345').replace('Augustine', 'He').replace('And the Father sent the Son.', 'And the Father sent the Son and then he told a very long story about it all.')
        kinds = {(x['block'], x['check']) for x in TC.check(LA, bad)}
        self.assertIn((2, 'numbers'), kinds)
        self.assertIn((2, 'names'), kinds)
        self.assertIn((3, 'length'), kinds)

    def test_glossary(self):
        f = TC.check(LA, OK, glossary={'Filium': 'Word'})
        self.assertEqual([(x['block'], x['check']) for x in f], [(3, 'glossary')])


if __name__ == '__main__':
    unittest.main()
