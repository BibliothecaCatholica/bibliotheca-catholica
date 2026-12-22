"""Profile additions: "In their own words" lines, patronage and facts (docs/SAINTS.md)."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import saints_words,saints_profile
SAINTS=json.loads((ROOT/'data/saints.json').read_text())['saints']
IDS={s['id'] for s in SAINTS}
class Words(unittest.TestCase):
    def test_every_line_is_verbatim_in_the_first_hosted_edition(self):
        self.assertEqual(saints_words.check(saints=IDS),[])
    def test_one_line_per_saint_and_enough_of_them(self):
        D=json.loads((ROOT/'data/saints-words.json').read_text())
        self.assertGreaterEqual(len(D),25)
    def test_reader_link_points_at_the_block_and_its_section(self):
        self.assertEqual(saints_profile.reader_href({'work':'w','edition':'e','block':16}),'#/read/w/e/0/16')
        self.assertEqual(saints_profile.reader_href({'work':'w','edition':'e','block':70}),'#/read/w/e/2/70')
    def test_built_bundle_carries_them(self):
        t=(ROOT/'data/saints.js').read_text()
        self.assertIn('"words":{"work":"confessions"',t)
class Facts(unittest.TestCase):
    def test_parse_splits_labelled_parts(self):
        p=saints_profile.parse('Born: 1 at A. Died: 2 at B. Patronage: x, y, and z. Also called Q.')
        self.assertEqual(saints_profile.patron_list(p['Patronage']),['x','y','z']);self.assertEqual(p['Born'],'1 at A')
    def test_patron_list_drops_counts(self):
        self.assertEqual(saints_profile.patron_list('brewers, 7 dioceses, and 7 cities'),['brewers'])
    def test_disagreement_is_named(self):
        doc=json.loads((ROOT/'data/saints-days.json').read_text())
        f=saints_profile.facts(doc,SAINTS,'peter-of-alexandria');self.assertIn('different days',f['disagree']);self.assertIn('birth',f['disagree'])
        f=saints_profile.facts(doc,SAINTS,'monica');self.assertIn('322',f['disagree']);self.assertIn('Wikidata',f['disagree'])
    def test_no_dashes_or_urls_in_facts(self):
        doc=json.loads((ROOT/'data/saints-days.json').read_text())
        for s in SAINTS:
            f=saints_profile.facts(doc,SAINTS,s['id'])
            if f:
                t=json.dumps(f,ensure_ascii=False)
                self.assertNotIn('\u2014',t);self.assertNotIn('http',t)
    def test_monica_joins_by_name_on_her_own_day(self):
        f=saints_profile.facts(json.loads((ROOT/'data/saints-days.json').read_text()),SAINTS,'monica')
        self.assertIsNotNone(f);self.assertTrue(f.get('died') or f.get('patron'))
    def test_augustine_has_patronage_and_a_note(self):
        f=saints_profile.facts(json.loads((ROOT/'data/saints-days.json').read_text()),SAINTS,'augustine-of-hippo')
        self.assertIn('printers',f['patron']);self.assertIn('disagree',f)
if __name__=='__main__':unittest.main()
