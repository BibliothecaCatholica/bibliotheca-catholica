import sys, unittest, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import canon_anchors as CA


class CanonAnchors(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual([CA.to_int(x) for x in ('I', 'IV', 'IX', 'XIV', 'XXIV', '12')], [1, 4, 9, 14, 24, 12])

    def test_trent_groups_and_page_marks(self):
        B = ['DECREE ON THE SACRAMENTS', 'Proem.', 'ON BAPTISM', 'CANON I.-If any one saith, x', '[Page 57] CANON IX.-If any one saith',
             'ON CONFIRMATION', 'CANON I.-If any one saith']
        f = CA.canon_anchors(B, 0, len(B) - 1)
        self.assertEqual({i: v[0] for i, v in f.items()}, {3: 'baptism-canon-1', 4: 'baptism-canon-9', 6: 'confirmation-canon-1'})

    def test_heading_and_first_canon_in_one_block(self):
        B = ['ON THE SACRAMENT OF PENANCE\nCANON I.-If any one saith', 'CANON II.-If any one', 'CHAPTER III.', 'CANON III.-If any']
        f = CA.canon_anchors(B, 0, 3)
        self.assertEqual([v[0] for v in f.values()], ['sacrament-of-penance-canon-1', 'sacrament-of-penance-canon-2', 'sacrament-of-penance-canon-3'])

    def test_numbered_form_and_garbled_numeral(self):
        B = ['ON ORIGINAL SIN', '1. If any one does not confess', '2. If any one asserts', '3. If any one asserts',
             'ON THE EUCHARIST', 'CANON I.-If any', 'CANON 11.-if any one saith', 'CANON III.-If any']
        f = CA.canon_anchors(B, 0, 7)
        self.assertEqual([v[0] for v in f.values()], ['original-sin-canon-1', 'original-sin-canon-2', 'original-sin-canon-3',
                                                     'eucharist-canon-1', 'eucharist-canon-2', 'eucharist-canon-3'])

    def test_long_group_slug_is_cut_at_a_word(self):
        self.assertEqual(CA.slug('ON COMMUNION UNDER BOTH SPECIES, AND ON THE CANON'), 'communion-under-both-species-and')

    def test_council_name_is_not_a_group(self):
        B = ['FOURTH COUNCIL OF CONSTANTINOPLE', 'History. x', 'CANON 1', 'Summary. x', 'CANON 2']
        f = CA.canon_anchors(B, 0, 4)
        self.assertEqual([v[0] for v in f.values()], ['canon-1', 'canon-2'])

    def test_mark_goes_inside_the_paragraph(self):
        self.assertEqual(CA.mark('<p id="reading-p-5" class="x">CANON 1</p>', 'canon-1'),
                         '<p id="reading-p-5" class="x"><span id="canon-1" class="canon-anchor"></span>CANON 1</p>')

    def test_index_needs_three_canons(self):
        self.assertEqual(CA.index_html({1: ('canon-1', 1, ''), 2: ('canon-2', 2, '')}), '')
        self.assertIn('href="#canon-3"', CA.index_html({1: ('canon-1', 1, ''), 2: ('canon-2', 2, ''), 3: ('canon-3', 3, '')}))

    def test_search_title(self):
        f = {1: ('baptism-canon-1', 1, 'ON BAPTISM'), 2: ('baptism-canon-2', 2, 'ON BAPTISM'), 3: ('confirmation-canon-1', 1, 'ON CONFIRMATION')}
        t, d = CA.search_title('Seventh Session', 'council-of-trent', f)
        self.assertEqual(t, 'Council of Trent, Seventh Session: canons on baptism and confirmation')
        self.assertIn('3 canons', d)
        self.assertEqual(CA.search_title('Fourth Lateran Council (1215)', 'x', {1: ('canon-1', 1, '')})[0], 'Fourth Lateran Council (1215): 1 canons')


if __name__ == '__main__':
    unittest.main()
