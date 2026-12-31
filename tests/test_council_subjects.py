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

    def test_trinity_page_runs_in_date_order_from_hosted_words(self):
        res, problems = CS.resolve([CS.page_data()])
        self.assertEqual(problems, [])
        tri = res[0][1]
        years = [r['year'] for r in tri]
        self.assertEqual(years, sorted(years))
        self.assertEqual((years[0], years[-1]), (325, 1566))
        self.assertGreaterEqual(len({r['href'] for r in tri}), 5)   # five different parts: the creeds, a Father, a council, a catechism
        self.assertTrue(all('#' in r['canons'][0][2] for r in tri))   # every stop opens at its own passage
        self.assertIn('of one substance', tri[0]['canons'][0][1])
        self.assertIn('three Gods, but one God', next(r for r in tri if r['where'].startswith('Augustine'))['canons'][0][1])
        self.assertIn('AD 325 \u00b7 Council of Nicaea I', CS.page_body())
        self.assertIn('/magisterium/trinity/', CS.body())   # the subject guide links to the page
        self.assertNotIn('consub-stantialem', CS.page_body())

    def test_page_links_exist_as_anchors(self):
        body = CS.body()
        self.assertIn('class="sg-row"', body)
        self.assertIn('/work/council-of-trent/ch/07-seventh-session/#baptism-canon-1', body)
        self.assertIn('Show all 14', body)

    def test_every_church_documents_page_resolves_in_date_order(self):
        self.assertEqual(CS.page_ids(), ['trinity', 'eucharist', 'our-lady', 'papacy'])
        for pg in CS.page_ids():
            res, problems = CS.resolve([CS.page_data(pg)])
            self.assertEqual(problems, [], pg)
            rows = res[0][1]
            self.assertGreaterEqual(len(rows), 5, pg)
            years = [r['year'] for r in rows]
            self.assertEqual(years, sorted(years), pg)
            self.assertTrue(all('#reading-p-' in r['canons'][0][2] for r in rows), pg)   # every stop opens at its own passage
            body = CS.page_body(pg)
            self.assertNotIn('[1', ''.join(r['canons'][0][1] for r in rows), pg)          # no footnote numbers from the scan
            self.assertNotIn('\u2026', ''.join(r['canons'][0][1] for r in rows), pg)      # whole sentences, no cut-off dots
            self.assertIn('class="cd-hero', body)


if __name__ == '__main__':
    unittest.main()
