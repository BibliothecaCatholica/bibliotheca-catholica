"""Reading paths for the liturgical seasons (tools/seasonal_paths.py, docs/READING-GUIDES.md): the calendar, the five
paths of hosted texts, the books that join a path once they are hosted, and the pre-rendered pages."""
import datetime,json,re,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import seasonal_paths as SP
D=datetime.date
def guide():
    s=(ROOT/'data/guide.js').read_text(encoding='utf-8');return json.loads(s[s.index('=')+1:].rstrip().rstrip(';'))
LIB={w['id']:w for w in json.loads((ROOT/'data/library.json').read_text(encoding='utf-8'))['works']}
SEASONS=[L for L in guide()['lists'] if L.get('season')]
def fake(wid,title,author):return {'id':wid,'title':title,'author':author,'editions':[{'text':'x.txt'}]}
class Calendar(unittest.TestCase):
    def test_known_dates(self):
        self.assertEqual([SP.easter(y) for y in (2026,2027,2028,2030)],[D(2026,4,5),D(2027,3,28),D(2028,4,16),D(2030,4,21)])
        self.assertEqual(SP.first_sunday_of_advent(2026),D(2026,11,29))
        self.assertEqual(SP.first_sunday_of_advent(2027),D(2027,11,28))
        self.assertEqual(SP.first_sunday_of_advent(2022),D(2022,11,27))  # Christmas on a Sunday
        self.assertEqual(SP.baptism_of_the_lord(2027),D(2027,1,10))
        self.assertEqual(SP.spans('lent',2027)[0][::2],(D(2027,2,10),D(2027,3,27)))
        self.assertEqual(SP.spans('easter',2027)[0][::2],(D(2027,3,28),D(2027,5,16)))
    def test_the_seasons_cover_the_year_without_gaps_or_overlaps(self):
        all_spans=sorted((a,b) for s in SP.ORDER for y in SP.YEARS for a,_,b,_ in SP.spans(s,y))
        for (a,b),(c,d) in zip(all_spans,all_spans[1:]):
            self.assertLess(a,b);self.assertEqual(c,b+datetime.timedelta(days=1),(a,b,c,d))
    def test_the_date_table_has_more_than_a_year_left(self):
        for L in SEASONS:
            self.assertGreater(L['when'][-1]['to'],(D.today()+datetime.timedelta(days=366)).isoformat(),'extend YEARS in tools/seasonal_paths.py')
    def test_when_line(self):
        by={L['id']:L for L in SEASONS}
        self.assertEqual(SP.when_line(by['lent'],D(2026,12,20)),'Ash Wednesday, February 10, to Holy Saturday, March 27, 2027.')
        self.assertEqual(SP.when_line(by['lent'],D(2027,3,27)),'Ash Wednesday, February 10, to Holy Saturday, March 27, 2027.')
        self.assertEqual(SP.when_line(by['christmas'],D(2026,12,20)),'Christmas Day, December 25, 2026, to the Baptism of the Lord, January 10, 2027.')
        self.assertEqual(SP.when_line(by['ordinary-time'],D(2027,3,1)),'May 17 to November 27, 2027.')
        self.assertEqual(SP.when_line(by['advent'],D(2099,1,1)),'')
    def test_the_app_writes_the_same_line(self):
        app=(ROOT/'app.js').read_text(encoding='utf-8')
        fn=app[app.index('function seasonSpan('):app.index('window.BCSeasons=')]
        cases=[(L['id'],d) for L in SEASONS for d in ('2026-12-20','2027-03-27','2027-03-28','2029-01-07','2099-01-01')]
        js=fn+';var L='+json.dumps({L['id']:L for L in SEASONS})+';console.log(JSON.stringify('+json.dumps(cases)+'.map(function(c){var p=c[1].split("-");return seasonWhen(L[c[0]],new Date(+p[0],+p[1]-1,+p[2]))})))'
        got=json.loads(subprocess.run(['node','-e',js],capture_output=True,text=True,check=True).stdout)
        by={L['id']:L for L in SEASONS}
        self.assertEqual(got,[SP.when_line(by[i],D.fromisoformat(d)) for i,d in cases])
class Paths(unittest.TestCase):
    def test_five_seasons_in_calendar_order_of_hosted_texts_only(self):
        self.assertEqual([L['id'] for L in SEASONS],['advent','christmas','lent','easter','ordinary-time'])
        for L in SEASONS:
            self.assertGreaterEqual(len(L['items']),6,L['id'])
            ids=[i['workIds'][0] for i in L['items']];self.assertEqual(len(ids),len(set(ids)),L['id'])
            for i in L['items']:
                w=LIB[i['workIds'][0]]
                self.assertTrue(any(e.get('text') and not e.get('retired') for e in w['editions']),w['id']+' is not hosted')
                self.assertTrue(i['b'].strip())
    def test_generated_lists_match_the_module(self):
        self.assertEqual(SEASONS,json.loads(json.dumps(SP.build())))
    def test_our_copy_has_no_dashes(self):
        for L in SEASONS:
            for t in [L['t'],L['sub'],L['start'],L['audience']]+[i['b'] for i in L['items']]+[x['b'] for x in SP.PATHS[L['id']]['items']]:
                self.assertNotRegex(t,'[\u2013\u2014]')
    def test_a_coming_book_joins_its_path_at_its_place_once_hosted(self):
        base=SP.hosted_works()
        before=[i['workIds'][0] for i in next(L for L in SP.build(base) if L['id']=='lent')['items']]
        self.assertNotIn('liguori-passion-and-death',before)
        new=base+[fake('liguori-passion-and-death','The Passion and the Death of Jesus Christ','Alphonsus Liguori'),
                  fake('emmerich-dolorous-passion','The Dolorous Passion of Our Lord Jesus Christ: From the Meditations of Anne Catherine Emmerich','Anne Catherine Emmerich'),
                  fake('other','The Passion and the Death of Jesus Christ','Someone Else')]
        after=[i['workIds'][0] for i in next(L for L in SP.build(new) if L['id']=='lent')['items']]
        self.assertEqual([x for x in after if x in before],before)
        self.assertEqual(after.index('liguori-passion-and-death'),after.index('seven-words-bellarmine')+1)
        self.assertLess(after.index('emmerich-dolorous-passion'),after.index('dark-night-of-the-soul'))
        self.assertNotIn('other',after)
        self.assertNotIn(('lent','The Passion and the Death of Jesus Christ','Liguori'),SP.coming(new))
    def test_two_matches_fail_the_build(self):
        twice=[fake('a','Lent and Holy Week','Herbert Thurston'),fake('b','Lent and Holy Week','Herbert Thurston')]
        with self.assertRaises(AssertionError):SP.build(SP.hosted_works()+twice)
class Pages(unittest.TestCase):
    def test_each_season_has_a_page_in_the_sitemap_linked_from_reading_lists(self):
        sm=(ROOT/'sitemap.xml').read_text();index=(ROOT/'reading/index.html').read_text(encoding='utf-8')
        titles=set()
        for L in SEASONS:
            h=(ROOT/'reading'/L['id']/'index.html').read_text(encoding='utf-8');m=h[h.find('<main'):h.find('</main>')]
            self.assertIn('<loc>https://bibliothecacatholica.com/reading/%s/</loc>'%L['id'],sm)
            self.assertIn('href="/reading/%s/"'%L['id'],index)
            self.assertIn('<h1>'+L['t']+'</h1>',m);self.assertIn('class="season-when"',m)
            for i in L['items']:self.assertIn('href="/work/%s/"'%i['workIds'][0],m)
            for o in SEASONS:
                if o is not L:self.assertIn('href="/reading/%s/"'%o['id'],m)
            titles.add(re.search(r'<title>(.*?)</title>',h).group(1))
            self.assertLessEqual(len(re.search(r'<meta name="description" content="([^"]*)"',h).group(1)),160)
        self.assertEqual(len(titles),5)
    def test_work_pages_link_back_to_their_season(self):
        self.assertIn('href="/reading/lent/"',(ROOT/'work/spiritual-combat/index.html').read_text(encoding='utf-8'))
if __name__=='__main__':unittest.main()
