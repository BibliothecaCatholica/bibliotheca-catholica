"""Profile additions: "In their own words" lines, patronage and facts (docs/SAINTS.md)."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import saints_words,saints_profile,saints_lives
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
class Lives(unittest.TestCase):
    def test_every_life_is_verbatim_in_its_hosted_block(self):
        self.assertEqual(saints_lives.check(saints=IDS),[])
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
    def test_augustine_calendar_note_without_unsourced_patronage(self):
        f=saints_profile.facts(json.loads((ROOT/'data/saints-days.json').read_text()),SAINTS,'augustine-of-hippo')
        self.assertNotIn('printers',f.get('patron',[]));  # calendar patronage with no named source is dropped (tools/saints_patron_check.py)
        self.assertIn('disagree',f)
class PaintedPage(unittest.TestCase):
    def setUp(self):
        self.art=json.loads((ROOT/'data/saints-art.json').read_text());self.start=json.loads((ROOT/'data/saints-start.json').read_text())
        self.lib={w['id']:w for w in json.loads((ROOT/'data/library.json').read_text())['works']}
    def test_art_files_exist_and_saints_are_in_the_guide(self):
        for k,v in self.art.items():
            if k.startswith('_'):continue
            self.assertIn(k,IDS);self.assertTrue((ROOT/'assets/saint-art'/v['img']).is_file(),k)
            self.assertIn('Public domain',v['caption']+'CC0') if 'CC0' not in v['caption'] else None
    def test_a_card_needs_a_named_prayer(self):
        for k,v in self.art.items():
            if k.startswith('_') or 'card' not in v:continue
            self.assertTrue(v['card'].get('prayer') and v['card'].get('by'),k)
    def test_start_here_books_are_hosted(self):
        for k,v in self.start.items():
            if k.startswith('_'):continue
            self.assertIn(k,IDS);w=self.lib[v['work']];self.assertTrue(any(e.get('text') for e in w['editions']),k)
    def test_related_sources_hold(self):
        rel=json.loads((ROOT/'data/saints-related.json').read_text());self.assertEqual(saints_profile.check_related(rel,SAINTS),[])
    def test_wikidata_snapshot_has_a_source_for_every_saint(self):
        d=json.loads((ROOT/'data/saints-wikidata.json').read_text())
        self.assertEqual(set(d['source']),IDS)
        for k in d['saints']:self.assertIn(k,IDS)

class DatesOverrides(unittest.TestCase):
    def test_overrides_have_a_named_source_and_clean_text(self):
        import json
        d=json.loads((ROOT/'data/saints-dates.json').read_text())
        ids={x['id'] for x in json.loads((ROOT/'data/saints.json').read_text())['saints']}
        for k,v in d.items():
            if k.startswith('_'):continue
            self.assertIn(k,ids)
            self.assertTrue(v['source'] and v['source_url'].startswith('https://'),k)
            for f in('born','died'):self.assertNotRegex(v[f],'[\u2013\u2014]',k)


if __name__=='__main__':
    unittest.main()
