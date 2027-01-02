"""Phase A item 2 (2026-11-03): static pages for the 450 authors with no hosted work (tools/author_pages.py).
Intro instead of the Wikipedia excerpt; reading-room works listed link-only;
edition guides with Bookshop.org buttons only for ISBNs in data/guide.js; official links only when checked."""
import json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import author_pages as AP
def jsvar(f):
    s=(ROOT/f).read_text();return json.loads(s[s.index('=')+1:].rstrip().rstrip(';'))
HUB=json.loads((ROOT/'data/catholic-hub.json').read_text());LIB=json.loads((ROOT/'data/library.json').read_text())
FL=json.loads((ROOT/'data/editorial-flags.json').read_text());GUIDE=jsvar('data/guide.js')
HOSTED={w['authorId'] for w in LIB['works'] if w.get('authorId') and any(e.get('text') for e in w['editions'])}
FOLDED=set(json.loads((ROOT/'data/authors-folded.json').read_text())['ids'])  # December 31, 2026: 72 pages folded into /authors/
AUTH=[a for a in HUB['authors'] if a['id'] not in set(FL.get('hubAuthors',[])) and a['id'] not in FOLDED]
NOH=[a for a in AUTH if a['id'] not in HOSTED]
ISBNS={p['isbn'] for e in GUIDE['editions'] for p in e.get('picks') or [] if p.get('isbn')}
def page(id):return (ROOT/'author'/id/'index.html').read_text()
def main(s):return s[s.find('<main'):s.find('</main>')]
class AuthorPages(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(len(NOH),338);self.assertEqual(len(AUTH)-len(NOH),71)  # January 1, 2027: added 5 newly live author pages (Rickaby, Guiney, Lemius, Louismet, Cavalca); December 31, 2026: 72 pages folded into the Authors page and 26 hosted books got their authorId (16 more authors list a hosted work); December 23, 2026: six rebuilt reads hosted (Fulton Sheen's first hosted book moved one author to hosted); December 22, 2026: easy-wins Tier 2 batch A (Newman); December 21, 2026: easy-wins batch 2 (Ambrose, Francis de Sales, Chesterton already hosted) moved two more; Leo XIII and Bonaventure (easy-wins batch 1); Eusebius; December 20: six saints' hosted books gained their author link
    def test_intro_not_wikipedia_excerpt(self):
        for a in NOH:
            m=main(page(a['id']))
            self.assertEqual(m.count('<p class="au-intro">'),1,a['id'])
            self.assertNotIn('class="extract"',m,a['id']);self.assertNotIn('wiki-credit',m,a['id']);self.assertNotIn('CC BY-SA',m,a['id'])
            self.assertNotRegex(m,r'href="https://en\.wikipedia\.org',a['id'])  # December 30, 2026: no outside links on author pages
    def test_hosted_authors_keep_the_credited_excerpt(self):
        for a in AUTH:
            if a['id'] in HOSTED and a.get('extract') and a['extract'] not in (a.get('desc') or a.get('wikiDesc') or ''):
                m=main(page(a['id']));self.assertIn('class="extract"',m);self.assertIn('CC BY-SA 4.0',m)
    def test_works_lists_are_link_only_without_badges(self):  # rule 10 (owner, November 14, 2026): no badges in lists
        n=0
        for a in NOH:
            m=main(page(a['id']))
            self.assertNotIn('Isidore Index',m);self.assertNotIn('/isidore/',m);self.assertNotIn('#/isidore',m)
            for sec in re.findall(r'<h2>In our library \(read at the source\)</h2>.*?</ul>',m):
                for li in re.findall(r'<li>(.*?)</li>',sec):
                    n+=1;self.assertNotIn('rights-badge',li,a['id'])
                    for h in re.findall(r'href="([^"]+)"',li):
                        self.assertRegex(h,r'^(/work/[a-z0-9-]+/|/rights/)$',a['id'])
            self.assertNotRegex(m,r'/get/|calibre/mobile|CalibreLibrary/[^"]|#book_id=|>Download|>Read here<',a['id'])
        self.assertGreater(n,0)  # the Isidore Index book lists (about 900 rows) were removed in December 2026
    def test_flagged_books_never_listed(self):
        ids={k for k in FL['books']};allm=''.join(main(page(a['id'])) for a in NOH)
        for k in ids:self.assertNotIn('legacy/book/%s/CalibreLibrary'%k,allm)
    def test_no_new_bookshop_links_on_author_pages(self):
        # Business, 2026-11-03: no new Bookshop.org links until the owner approves; the ISBN stays as a disabled hook
        self.assertFalse(AP.RESEARCH_BOOKSHOP_BUTTONS);self.assertFalse(AP.AUTHOR_GUIDE_BOOKSHOP_BUTTONS)
        for a in NOH:
            m=main(page(a['id']))
            self.assertNotRegex(m.lower(),r'amazon\.|amzn\.|bookshop\.org',a['id'])
    def test_selected_books_from_research(self):
        R={r['id']:r for r in json.loads((ROOT/'data/modern-authors.json').read_text())['authors']}
        hub={a['id']:a for a in HUB['authors']}
        for id,r in R.items():
            a=hub[id];m=main(page(id))
            self.assertEqual(a['intro'],r['intro'],id)
            want=[b for b in r['books'] if b.get('isbn13_status')=='verified']
            self.assertEqual([b['isbn'] for b in a['books']],[b['isbn13'] for b in want],id)
            lis=re.findall(r'<li data-isbn="(97[89]\d{10})">(.*?)</li>',m)
            self.assertEqual([x[0] for x in lis],[b['isbn'] for b in a['books']],id)
            for isbn,li in lis:
                self.assertIn('rb-link-only',li);self.assertIn('ISBN '+isbn,li)
                for h in re.findall(r'href="([^"]+)"',li):
                    self.assertNotRegex(h,r'amazon|amzn|bookshop|scotthahn\.com',id)
                    if h!='/rights/':self.assertIn(h,AP.CHECKED,id)
            for x in a.get('media') or []:self.assertNotIn('href="%s"'%x['url'],m,id)  # December 30, 2026: no outside links on author pages
        self.assertEqual(len(hub['thomas-e-woods']['books']),4)  # owner, 2026-11-03: list all his books
        self.assertIsNone(hub['trent-horn'].get('born'));self.assertIn('<h1>Trent Horn</h1>',page('trent-horn'))
        sac=next(b for b in hub['thomas-e-woods']['books'] if b['t'].startswith('Sacred Then'));self.assertNotIn('y',sac)
        rep=[b['t'] for b in hub['warren-h-carroll']['books'] if b.get('note')=='ISBN is the 2004 Christendom Press reprint']
        self.assertGreaterEqual(len(rep),4,rep)
        self.assertNotIn('href="https://www.youtube.com/@TheCounselofTrent"',page('trent-horn'));self.assertNotIn('defense4thefaith',page('trent-horn'))
    def test_official_links_checked(self):
        for a in NOH:
            m=main(page(a['id']))
            sec=re.search(r'<h2>Official site, talks, and podcasts</h2><ul>(.*?)</ul>',m)
            if sec:
                for h in re.findall(r'href="([^"]+)"',sec.group(1)):self.assertIn(h.replace('&amp;','&'),AP.CHECKED,a['id'])
    def test_the_four_named_pages(self):
        want={'warren-h-carroll':['/editions/carroll/','https://press.christendom.edu/','https://www.christendom.edu/about/warren-h-carroll/'],'scott-hahn':['/editions/romesweethome/','/editions/lambssupper/','https://stpaulcenter.com/'],
              'trent-horn':['https://www.trenthorn.com/','https://www.catholic.com/audio/cot'],'thomas-e-woods':['https://tomwoods.com/']}  # the Isidore Index book link was removed (December 2026); his official site stays
        for id,hs in want.items():
            s=page(id);m=main(s)
            for h in hs:
                if h.startswith('/'):self.assertIn('href="%s"'%h,m,id)
                else:self.assertNotIn('href="%s"'%h,m,id)  # December 30, 2026: outside links are gone from author pages
            self.assertEqual(s.count('<h1'),1);self.assertIn('<link rel="canonical" href="https://bibliothecacatholica.com/author/%s/">'%id,s)
            self.assertNotIn('—',re.sub(r'<[^>]+>','',m.split('<p class="au-intro">')[1].split('</p>')[0]))
    def test_unique_titles_one_h1(self):
        seen={}
        for a in AUTH:
            s=page(a['id']);t=re.search(r'<title>([^<]*)</title>',s).group(1)
            self.assertNotIn(t,seen,a['id']);seen[t]=a['id'];self.assertEqual(s.count('<h1'),1,a['id'])
    def test_role_words_match_app(self):
        js=re.search(r'var AU_ROLE=(\{[^\n]*\});',(ROOT/'app.js').read_text()).group(1)
        self.assertEqual(dict(re.findall(r"(\w+):'([^']*)'",js)),AP.ROLE)
if __name__=='__main__':unittest.main()
