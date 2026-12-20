"""tools/latin_gate.py: the read gate for our own Latin transcriptions (owner decision, December 20, 2026)."""
import sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import latin_gate as G  # noqa: E402
import build_latin_forms as B  # noqa: E402
import latin_witness as W  # noqa: E402


class LatinGate(unittest.TestCase):
    def test_known_forms_enclitics_and_numerals_are_read(self):
        for w in ('deus', 'homo', 'monstratur', 'intelligere', 'cuius', 'hominesque', 'potesne', 'xxiv', 'mcm'):
            self.assertTrue(G.is_read(G.fold(w)), w)

    def test_misreadings_and_unlisted_spellings_are_unread_until_checked_on_the_page(self):
        for w in ('onnipotens', 'peccatoem', 'iusticiam', 'xnam'):
            self.assertFalse(G.is_read(G.fold(w)), w)
        self.assertTrue(G.is_read('iusticiam', frozenset({'iusticiam'})))

    def test_score_counts_every_word_and_lists_unread_forms(self):
        r = G.score('Cur Deus homo factus est, et Iusticiam onorem. Æternae vitae.', verified=['Iusticiam'])
        self.assertEqual((r['words'], r['unread'], r['unreadForms'], r['verifiedForms']), (10, 1, {'onorem': 1}, 1))
        self.assertEqual(r['readRate'], 0.9)
        self.assertEqual(r['lists'], ['la-vulgate.txt', 'la-whitaker.txt'])

    def test_a_checked_form_must_be_a_whole_printed_word(self):
        t = 'In abbatis ordinatione illa semper consi-zo. apt\nderetur ratio, ut hic\nstemus ad psallen- (11)\ndum mo-\nnov. nasterio redeat.\n'
        frag = G.fragments(t, ['deretur', 'psallen', 'nasterio', 'ratio'])
        self.assertEqual(sorted(frag), ['deretur', 'nasterio', 'psallen'])
        self.assertEqual(frag['nasterio'], [('mo', 'nasterio', 4)])
        self.assertEqual([w for w, _ in G.unjoined(t)], ['consi', 'psallen', 'mo'])
        clean = 'Obsculta, o fili, praecepta magistri,\net inclina aurem cordis tui.\n'
        self.assertEqual((G.fragments(clean, ['obsculta']), G.unjoined(clean)), ({}, []))
        self.assertEqual(G.edge_only(clean, ['obsculta', 'praecepta']), {'obsculta': 1})

    def test_second_reading_finds_real_words_the_list_cannot_fault(self):
        ours = '=== leaf 26 ===\nlassitudinem, fanem, sitim, verbera\net inter latrones crucem xnam mortemque sustinuisse.\n'
        page = '<html><pre>26 ANSELMI\nlassitudinem, famem, sitim, ver-\nbera et inter latrones crucem nam mortemque sustinuisse. 1) K: et</pre></html>'
        r = W.compare(ours, W.witness_text(page, 'lassitudinem'))
        self.assertEqual([(d[0], d[1], d[3]) for d in r['differences']], [('fanem', 'famem', 2), ('xnam', 'nam', 3)])
        self.assertEqual((r['words'], r['share']), (11, round(9 / 11, 4)))

    def test_sample_is_the_foreign_words_rule_and_reproducible(self):
        forms = ['f%03d' % i for i in range(400)]
        s = G.sample('x-la', forms)
        self.assertEqual((len(s), s), (40, G.sample('x-la', list(reversed(forms)))))
        self.assertEqual(len(G.sample('x-la', forms[:50])), 30)

    def test_forms_are_generated_from_stems_and_endings(self):
        d = ('am' + ' ' * 17 + 'am' + ' ' * 17 + 'amav' + ' ' * 15 + 'amat' + ' ' * 15 + 'V      1 1 TRANS            X X X A O love\n'
             + 'ros' + ' ' * 16 + 'ros' + ' ' * 16 + ' ' * 19 + ' ' * 19 + 'N      1 1 F T          X X X A O rose\n'
             + 'et' + ' ' * 74 + 'CONJ                    X X X A O and\n')
        i = ('V     1 1 PRES  ACTIVE  IND  3 S  2 2 at            X A\nV     0 0 PERF  ACTIVE  IND  3 S  3 2 it  X A\n'
             'N     1 1 GEN P C  2 4 arum         X A\nSUPINE 0 0 ACC S N  4 2 um      X A\n')
        self.assertEqual(B.forms(d, i), ['amat', 'amatum', 'amavit', 'et', 'rosarum'])

    def test_indefinite_pronouns_join_their_particle(self):
        d = 'qu' + ' ' * 17 + 'cu' + ' ' * 17 + ' ' * 19 + ' ' * 19 + 'PRON   1 0 REL              X X X A O who\n'
        i = 'PRON  1 0 NOM S F  1 2 ae       X A\nPRON  1 0 ACC S M  1 2 em       X A\nPRON  1 0 GEN S X  2 3 ius      X A\n'
        got = set(B.forms(d, i))
        for w in ('quae', 'quaedam', 'quaecumque', 'quemlibet', 'quendam', 'cuiusdam', 'cuiusvis', 'quicquam', 'quisquis'):
            self.assertIn(w, got)
        self.assertNotIn('quemdamdam', got)


if __name__ == '__main__':
    unittest.main()
