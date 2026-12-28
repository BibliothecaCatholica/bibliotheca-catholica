import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import align_sentences as A
import latin_words as W


class SentenceSpans(unittest.TestCase):
    def cut(self, t, clauses=False):
        return [t[s:e] for s, e in A.sentence_spans(t, clauses)]

    def test_cuts_at_sentence_ends_and_leaves_the_paragraph_number_out(self):
        t = '10. Et per annos ferme novem. Quid est ? Sed tamen sine me loqui.'
        self.assertEqual(self.cut(t), ['Et per annos ferme novem.', 'Quid est ?', 'Sed tamen sine me loqui.'])

    def test_does_not_cut_after_numbers_or_abbreviations(self):
        t = 'See Ps. 73. and St. Paul. Then he spoke.'
        self.assertEqual(len(self.cut(t)), 2)

    def test_quote_marks_stay_with_the_sentence(self):
        t = 'He said, "Come here." Then they went.'
        self.assertEqual(self.cut(t), ['He said, "Come here."', 'Then they went.'])

    def test_a_lower_case_word_after_a_question_mark_does_not_cut(self):
        self.assertEqual(len(self.cut('Who is it? and who is he? So it was.')), 2)

    def test_clauses_option_also_cuts_at_semicolons(self):
        self.assertEqual(len(self.cut('Amas, nec aestuas; zelas, et securus es.', True)), 2)
        self.assertEqual(len(self.cut('Amas, nec aestuas; zelas, et securus es.')), 1)

    def test_spans_are_offsets_into_the_unchanged_text(self):
        t = 'One.\n\nTwo three.   Four?'
        for s, e in A.sentence_spans(t):
            self.assertEqual(t[s:e], t[s:e].strip())


class Alignment(unittest.TestCase):
    def test_monotone_alignment_pairs_units_in_order(self):
        import numpy as np
        e = np.eye(4, dtype='float32')
        out = A.align(e[:3], e[:3], [40, 40, 40], [35, 35, 35])
        self.assertEqual([(a, b) for a, b, _ in out], [([0], [0]), ([1], [1]), ([2], [2])])

    def test_two_units_that_translate_one_are_joined(self):
        import numpy as np
        en = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype='float32')
        la = np.array([[0.7, 0.7, 0], [0, 0, 1]], dtype='float32')
        la /= np.linalg.norm(la, axis=1, keepdims=True)
        out = A.align(en, la, [30, 30, 60], [50, 52])
        self.assertEqual([(a, b) for a, b, _ in out], [([0, 1], [0]), ([2], [1])])


class LatinWords(unittest.TestCase):
    def test_norm(self):
        self.assertEqual(W.norm('Cœlum'), 'coelum')
        self.assertEqual(W.norm('Jesus vivit'), 'iesus uiuit')

    def test_forms_of_to_be_are_written_out(self):
        self.assertIn('est', W.SUM_FORMS)
        self.assertTrue(any('3rd singular' in x for x in W.SUM_FORMS['est']))

    def test_short_gloss(self):
        self.assertTrue(len(W.short_gloss('x; ' * 100)) < 140)


if __name__ == '__main__':
    unittest.main()
