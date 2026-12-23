import sys, unittest, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import council_subjects as CS


class CouncilSubjects(unittest.TestCase):
    def test_every_entry_is_in_the_hosted_text(self):
        self.assertEqual(CS.problems(), [])

    def test_oldest_council_first_and_quotes_are_hosted_words(self):
        res, _ = CS.resolve()
        bap = dict((s['id'], rows) for s, rows in res)['baptism']
        self.assertEqual([r['order'][0] for r in bap], sorted(r['order'][0] for r in bap))
        self.assertTrue(any(r['where'].startswith('Council of Trent') for r in bap))
        euch = dict((s['id'], rows) for s, rows in res)['eucharist']
        lat = next(r for r in euch if r['where'].startswith('Fourth Lateran') and r['canons'][0][0] == '1')
        self.assertIn('the bread being changed', lat['canons'][0][1])

    def test_trent_excerpts_end_with_the_condemnation(self):
        res, _ = CS.resolve()
        bap = dict((s['id'], rows) for s, rows in res)['baptism']
        trent = next(r for r in bap if r['where'].startswith('Council of Trent'))
        self.assertTrue(all(c[1].rstrip().endswith('anathema.') for c in trent['canons']), [c[1][-30:] for c in trent['canons']])
        self.assertNotIn('[Page', ' '.join(c[1] for c in trent['canons']))

    def test_sentence_keeps_the_phrase(self):
        s = CS._sentence('One. Two is here with the phrase inside it. Three.', 'the phrase')
        self.assertEqual(s, 'Two is here with the phrase inside it.')

    def test_page_links_exist_as_anchors(self):
        body = CS.body()
        self.assertIn('class="sg-row"', body)
        self.assertIn('/work/council-of-trent/ch/07-seventh-session/#baptism-canon-1', body)
        self.assertIn('Show all 14', body)


if __name__ == '__main__':
    unittest.main()
