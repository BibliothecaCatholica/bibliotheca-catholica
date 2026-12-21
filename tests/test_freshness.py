"""P0 (November 29, 2026): stated counts agree across pages, the footer date tracks the catalog, the Today line is
never stale in the HTML, and no image alt text is cut off."""
import json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import build_info,hosted_counts,site_copy

def text(path):return re.sub(r'<[^>]+>',' ',(ROOT/path).read_text())

class Counts(unittest.TestCase):
    def test_home_about_and_library_state_the_same_hosted_count(self):
        c=hosted_counts.count()
        # December 21, 2026: /about/ names what each number counts (hosted editions, the works they belong to, catalog records)
        self.assertIn('holds %d hosted editions of '%c['hosted'],text('about/index.html'))
        self.assertIn('a catalog of %d work records and '%c['works'],text('about/index.html'))
        self.assertIn('%d works in the catalog, with %d editions to read on this site.'%(c['works'],c['hosted']),text('library/index.html'))
        lib=(ROOT/'scripts/library.js').read_text()
        self.assertIn("' works in the catalog, with '+h+' editions to read on this site.'",lib)  # the same words in the app
    def test_isidore_totals_come_from_the_catalog(self):
        nb,nl=build_info.books_counts()
        self.assertIn('window.BOOKS_COUNT=%d;window.BOOKS_LANGS=%d'%(nb,nl),(ROOT/'index.html').read_text())
        saints=len(json.loads((ROOT/'data/saints.json').read_text())['saints'])
        self.assertIn('A sourced guide to %d saints'%saints,(ROOT/'saints/index.html').read_text())

class FooterDate(unittest.TestCase):
    def test_footer_date_is_the_newest_catalog_check(self):
        hub=json.loads((ROOT/'data/catholic-hub.json').read_text());lib=json.loads((ROOT/'data/library.json').read_text())
        snap=build_info.snapshot(hub,lib)
        newest=max([hub['generated'],lib['checked']]+[e['checked'] for w in lib['works'] for e in w['editions'] if e.get('checked')])
        self.assertEqual(snap,newest)
        self.assertIn('Catalog checked <span id="gen">'+snap+'</span>',(ROOT/'index.html').read_text())
        self.assertNotIn("$('#gen').textContent",(ROOT/'app.js').read_text())  # the app does not overwrite it with an older date

class Today(unittest.TestCase):
    def test_static_today_line_has_no_date_and_is_visible(self):
        home=(ROOT/'index.html').read_text()
        m=re.search(r'<p class="home-today" id="home-today">(.*?)</p>',home)
        self.assertTrue(m,'the Today line is in the static home page, not hidden')
        self.assertNotRegex(m.group(1),r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b|\b20\d\d\b')
        self.assertIn('href="/prayers/"',m.group(1))
    def test_app_picks_the_day_from_the_prebuilt_calendar(self):
        app=(ROOT/'app.js').read_text();i=app.index('function todayLine(');fn=app[i:app.index('\n}\n',i)]
        self.assertIn("fetch('/data/study/calendar.json')",fn);self.assertIn('/saints/calendar/\''+'+md+',fn)
        cal=json.loads((ROOT/'data/study/calendar.json').read_text())['days']
        self.assertIn('2026-11-29',cal);self.assertIn('2027-12-31',cal)

class Alts(unittest.TestCase):
    """Every non-empty alt is a whole sentence (or a "Cover of" or "Portrait of" label): nothing cut off mid-phrase."""
    def whole(self,alt):return bool(re.search(r'[.!?)]$',alt)) or alt.startswith(('Cover of ','Portrait of '))
    def test_engraving_alts_are_complete(self):
        self.assertTrue(site_copy.HERO_IMG.rstrip().endswith('a vast rose of light ringed with angels.">'))
        for key,(_f,_c,_u,_w,_h,alt) in site_copy.PAGE_ART.items():self.assertTrue(alt.endswith('.'),key)
        self.assertIn('a host of spirits streams across the sky.',site_copy.PAGE_ART['library'][5])
    def test_no_truncated_alt_in_any_built_page(self):
        pages=['index.html']+(ROOT/'docs/static-pages.txt').read_text().split()
        bad=set()
        for f in pages:
            for alt in re.findall(r'\balt="([^"]*)"',(ROOT/f).read_text()):
                if alt and not self.whole(alt):bad.add((f,alt))
        self.assertEqual(sorted(bad)[:5],[])

if __name__=='__main__':unittest.main()
