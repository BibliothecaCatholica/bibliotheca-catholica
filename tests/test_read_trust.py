"""read_trust: the second opinion on a finished transcription. No OCR engine runs: a small vocabulary and made-up pages only."""
import sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import read_trust as RT  # noqa: E402

WORDS = ('the manner time lime and also place of his birth was briefly explained for satan is interpreted adversary or contrary '
         'he a little previously did not call him rock understood under stood in word i began to test it that may be go away '
         'into everlasting fire concerning baptism her hermitage returned holy church waits upon teacher day by with as these '
         'were three principal parts passion which we know from gospel when they had come there many who saw them said').split()
V = {w: 300 for w in WORDS}
V.update(lime=3, ina=1, con=5, her=900)

PAGE = ('RUNNING HEAD OF THE PAGE 143 the gospel was briefly explained the manner time and also the place of his birth for satan '
        'is interpreted adversary or contrary he a little previously did not call him the rock that it may be understood go away '
        'into everlasting fire in a word i began to test it when they had come there many who saw them said these were the three '
        'principal parts of the passion which we know from the gospel').split()


def text_with(**swaps):
    words = ' '.join(PAGE[6:])
    for old, new in swaps.items():
        words = words.replace(old.replace('_', ' '), new)
    return 'before the page ' * 3 + words + ' and after the page' * 3


class Compare(unittest.TestCase):
    def kinds(self, hosted, page=PAGE):
        rep = RT.report(hosted, V, {143: page})
        self.assertEqual(rep['pages']['placed'], 1)
        return [(f['kind'], f['text']) for f in rep['found']]

    def test_the_same_reading_finds_nothing(self):
        self.assertEqual(self.kinds(text_with()), [])

    def test_a_wrong_word_that_is_a_word(self):
        self.assertEqual(self.kinds(text_with(manner_time='manner lime')), [('word-against-word', 'lime')])

    def test_a_word_split_at_a_lost_hyphen(self):
        got = self.kinds(text_with(interpreted='inter preted'))
        self.assertIn(('split-word', 'inter preted'), got)

    def test_a_split_of_two_words_needs_a_common_whole(self):
        self.assertIn(('split-word', 'under stood'), self.kinds(text_with(understood='under stood')))
        page = ' '.join(PAGE).replace('in a word', 'ina word').split()  # the second reading's own slip: the text's "in a" stands
        self.assertEqual(self.kinds(text_with(), page), [])

    def test_a_piece_set_into_the_sentence(self):
        got = self.kinds(text_with(little_previously='little pre previously'))
        self.assertIn(('extra-in-text', 'pre'), got)

    def test_the_second_readings_own_slip_is_no_evidence(self):
        page = ' '.join(PAGE).replace('adversary', 'advcrsary').split()
        self.assertEqual(self.kinds(text_with(), page), [])

    def test_text_the_page_has_and_the_text_lacks(self):
        got = self.kinds(text_with(when_they_had_come_there_many_who_saw_them_said=''))
        self.assertEqual([k for k, _ in got], ['missing-from-text'])

    def test_a_page_that_is_not_in_the_text_is_not_placed(self):
        rep = RT.report(text_with(), V, {9: 'quite other words that the text does not have anywhere at all in it'.split()})
        self.assertEqual(rep['pages'], {'given': 1, 'placed': 0, 'words': 0})


class TextAlone(unittest.TestCase):
    def test_marks_doubled_and_split_words_and_stamps(self):
        t = 'he w^as there and tho>e were con concerning baptism and her hermitage and inter preted Digitized by Google mother-pearl'
        got = {(f['kind'], f['text']) for f in RT.text_checks(t, V)}
        self.assertEqual(got, {('mark-in-word', 'w^as'), ('mark-in-word', 'tho>e'), ('doubled-piece', 'con concerning'),
                               ('split-word', 'inter preted'), ('stamp', 'Digitized by Google')})

    def test_second_pages_reads_tsv_and_rejoins_line_ends(self):
        with tempfile.TemporaryDirectory() as d:
            rows = ['level\tpage\tblock\tpar\tline\tword\tl\tt\tw\th\tconf\ttext']
            for line, ws in ((1, ['Satan', 'is', 'inter-']), (2, ['preted', 'adversary'])):
                rows += [f'5\t1\t1\t1\t{line}\t{n}\t0\t0\t9\t9\t90\t{w}' for n, w in enumerate(ws)]
            (Path(d) / 'book_0143-s1.eng.tsv').write_text('\n'.join(rows), encoding='utf-8')
            self.assertEqual(RT.second_pages(d), {143: ['Satan', 'is', 'interpreted', 'adversary']})
            (Path(d) / '0007-s1.txt').write_text('<PAGE><BLOCK>text[115, 65, 939, 370]<FORK>Fides divi-\nna obsequium\n<BLOCK>title[1, 2, 3, 4]<FORK>CAPUT III.', encoding='utf-8')
            self.assertEqual(RT.second_pages(d)[7], ['Fides', 'divina', 'obsequium', 'CAPUT', 'III.'])


class ScorerLeaks(unittest.TestCase):
    """Two ways a text scored better than it read (tools/transcribe_scan.py, December 28, 2026)."""

    def test_an_empty_text_fails(self):
        import transcribe_scan as T
        self.assertEqual(T.read_rate(0, 0), 0.0)  # was 1.0: two reads with no archive text were listed at 100%
        self.assertEqual(T.read_rate(T.MIN_SCORED_WORDS - 1, 0), 0.0)
        self.assertEqual(T.read_rate(1000, 5), 0.995)
        self.assertEqual(T.gate_passes(T.read_rate(0, 0), {}), (False, ['overall']))
        rec = T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 3}, 0, 0, {})
        self.assertEqual((rec['readRate'], rec['tooFewWords']), (0.0, True))
        self.assertNotIn('tooFewWords', T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 3}, 5000, 5, {}))

    def test_a_mark_inside_a_word_is_not_read(self):
        import transcribe_scan as T
        self.assertEqual(T.repair('tho>e', V), ('tho>e', 'unknown'))
        self.assertEqual(T.repair('affe&ion', V), ('affe&ion', 'unknown'))
        self.assertEqual(T.repair('w^as,', V), ('was,', ('w^as,', 'was,')))  # archive.org's caret: a recorded repair when a known word is left
        self.assertEqual(T.repair('x^y', V), ('x^y', 'unknown'))
        for fine in ('mother-pearl', 'and/or', 'so—that', 'https://archive.org/details/x_y', '1848.', '§'):
            self.assertIsNone(T.repair(fine, V)[1], fine)
        self.assertEqual(T.unread('he w^as there tho>e', V), 1)


if __name__ == '__main__':
    unittest.main()
