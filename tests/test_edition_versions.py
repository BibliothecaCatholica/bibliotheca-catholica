"""Version, date and corrections log come only from the records; a reviewer line never suggests Church approval."""
import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import edition_versions as EV
import credits_page

LIB = json.loads((ROOT / 'data/library.json').read_text())


class Versions(unittest.TestCase):
    def test_chain(self):
        V = EV.versions(LIB)
        for w in LIB['works']:
            for e in w['editions']:
                r = e.get('retired')
                if r and r.get('replacedBy') in V:
                    new = V[r['replacedBy']]
                    self.assertGreater(new['version'], V[e['id']]['version'])
                    self.assertIn(r['date'], [x['retired'] for x in new['log']])  # the old version says when it was retired
        self.assertTrue(all(v['version'] >= 1 for v in V.values()))

    def test_no_invented_dates(self):
        for eid, v in EV.versions(LIB).items():
            self.assertEqual(bool(v['date']), v['version'] > 1, eid)

    def test_js_colophon_mirrors_python(self):
        js = (ROOT / 'scripts/library.js').read_text()
        self.assertIn("versionLine(e)+' '+esc(b)", js)

    def test_reviewer_line_hidden_until_signed(self):
        self.assertEqual(credits_page.review_line(None), 'Not reviewed by a person.')
        self.assertEqual(credits_page.review_line({'reviewer': 'A. B.', 'date': '2027-01-01'}), 'Not reviewed by a person.')
        s = credits_page.review_line({'reviewer': 'A. B.', 'role': 'Dominican friar', 'date': '1 January 2027', 'scope': 'chapters 1 to 3 against the French'})
        self.assertIn('not an approval by the Church', s)
        self.assertIsNone(re.search(r'\b(approved|authori[sz]ed|official|endorsed)\b', s, re.I))


if __name__ == '__main__':
    unittest.main()


class Wording(unittest.TestCase):
    """The page-image readings are machine readings; no displayed record may suggest a person made them."""
    BAD = ('two readers who agreed', 'corrected by hand', 'blind reader')

    def test_display_sources_do_not_suggest_people(self):
        for rel in ('data/library.json', 'tools/credits_page.py', 'tools/edition_versions.py', 'tools/make_corrected_edition.py',
                    'tools/editions_guide.py'):
            s = (ROOT / rel).read_text()
            for bad in self.BAD:
                if bad == 'corrected by hand' and rel == 'data/library.json':
                    continue  # older hand-pass notes, whose reader is not recorded; not changed without a source
                self.assertNotIn(bad, s, rel)
        for f in (ROOT / 'data/sources').glob('*-r2.json'):
            pc = json.loads(f.read_text()).get('pageCorrections') or {}
            for bad in self.BAD:
                self.assertNotIn(bad, pc.get('method', ''), f.name)
