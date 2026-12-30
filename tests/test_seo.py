"""v17 SEO checks on the pre-rendered pages (what a crawler sees without JavaScript). See docs/SEO.md."""
import json,re,sys,unittest,collections
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];SITE='https://bibliothecacatholica.com/'
class P(HTMLParser):
    def __init__(s):
        super().__init__();s.stack=[];s.title='';s.h1=0;s.h1t='';s.meta={};s.canon=[];s.ld=[];s.cur=None;s.text=[];s.inmain=0;s.imgs=[]
    def handle_starttag(s,t,a):
        a=dict(a);s.stack.append(t)
        if t=='main':s.inmain+=1
        if t=='h1':s.h1+=1
        if t=='meta' and (a.get('name') or a.get('property')):s.meta.setdefault(a.get('name') or a.get('property'),[]).append(a.get('content') or '')
        if t=='link' and a.get('rel')=='canonical':s.canon.append(a.get('href'))
        if t=='script' and a.get('type')=='application/ld+json':s.cur=''
        if t=='img':s.imgs.append(a)
    def handle_endtag(s,t):
        if t=='script' and s.cur is not None:s.ld.append(s.cur);s.cur=None
        if t=='main':s.inmain-=1
        while s.stack and s.stack.pop()!=t:pass
    def handle_data(s,d):
        if s.cur is not None:s.cur+=d;return
        if 'title' in s.stack:s.title+=d
        if 'h1' in s.stack:s.h1t+=d
        if s.inmain and not any(x in s.stack for x in('script','style','noscript')):s.text.append(d)
def parse(rel):
    p=P();p.feed((ROOT/rel).read_text());return p
PAGES=['index.html']+(ROOT/'docs/static-pages.txt').read_text().split()
PARSED={r:parse(r) for r in PAGES}
class SEO(unittest.TestCase):
    def test_unique_titles_and_descriptions(self):
        t=collections.Counter(p.title.strip() for p in PARSED.values());d=collections.Counter(p.meta['description'][0] for p in PARSED.values())
        self.assertEqual([k for k,v in t.items() if v>1],[]);self.assertEqual([k for k,v in d.items() if v>1],[])
    def test_titles_name_the_site(self):
        for r,p in PARSED.items():self.assertIn('Bibliotheca Catholica',p.title,r)
    def test_description_length(self):
        for r,p in PARSED.items():
            self.assertEqual(len(p.meta['description']),1,r);self.assertTrue(120<=len(p.meta['description'][0])<=160,(r,len(p.meta['description'][0])))
        self.assertTrue(150<=len(PARSED['index.html'].meta['description'][0])<=160)
    def test_one_h1_canonical_og_twitter(self):
        for r,p in PARSED.items():
            self.assertEqual(p.h1,1,r);self.assertEqual(len(p.canon),1,r)
            route=r[:-len('index.html')]
            self.assertEqual(p.canon[0],SITE+route,r);self.assertEqual(p.meta['og:url'],[SITE+route],r)
            for k in('og:title','og:description','og:image','twitter:card','twitter:title','twitter:description','twitter:image'):self.assertEqual(len(p.meta.get(k,[])),1,(r,k))
            # a hosted work's pages use its cover (design C); every other page the site image
            self.assertRegex(p.meta['og:image'][0],r'^'+re.escape(SITE)+r'assets/(og-image\.png|covers/[A-Za-z0-9_-]+-og\.jpg)$',r)
            if 'covers/' in p.meta['og:image'][0]:self.assertTrue(r.startswith('work/'),r);self.assertTrue((ROOT/p.meta['og:image'][0][len(SITE):]).exists(),r)
            self.assertEqual(p.meta['og:image'][0].replace('og:',''),p.meta['twitter:image'][0],r)
            self.assertEqual(p.meta['robots'],['index,follow'],r)
    def test_home_is_a_real_landing_page(self):
        p=PARSED['index.html'];self.assertIn('Bibliotheca Catholica',p.h1t)
        # Design part 2 (owner's brief, November 12, 2026): a short home (two sentences about the library, at most 25 links
        # before the footer). Every section is still linked from the home page, through the main content or the footer.
        words=len(' '.join(p.text).split());self.assertGreaterEqual(words,120)
        s=(ROOT/'index.html').read_text();main=s[s.index('<main'):s.index('</main>')];page=main+s[s.index('<footer'):]
        self.assertNotIn('class="loading"',main)
        for href in('/library/','/authors/'):self.assertIn('href="'+href+'"',main,href)  # December 9, 2026: Saints and About are reached through the header and footer
        for href in('/editions/','/policy/#privacy','/rights/','/takedown/','/support/','/timeline/','/doctors/','/data/','/about/'):self.assertIn('href="'+href+'"',page,href)
        self.assertIn('href="/saints/"',s[s.index('<header'):s.index('</header>')])
    def test_home_never_features_flagged_titles(self):
        flags=json.loads((ROOT/'data/editorial-flags.json').read_text())
        s=(ROOT/'index.html').read_text()+(ROOT/'data/site-copy.js').read_text()
        for k in flags['books']:self.assertNotIn('isidore/book/'+k+'"',s)
        self.assertNotIn('href="/isidore/"',s)
    def test_jsonld_parses_and_is_accurate(self):
        hub={a['id']:a for a in json.loads((ROOT/'data/catholic-hub.json').read_text())['authors']}
        hub.update({a['id']:a for a in json.loads((ROOT/'data/library.json').read_text()).get('relatedAuthors',[])})  # deep-link gaps: related authors' pages
        for r,p in PARSED.items():
            self.assertTrue(p.ld,r)
            for x in p.ld:
                j=json.loads(x);self.assertEqual(j['@context'],'https://schema.org',r)
                if j['@type']=='BreadcrumbList':
                    self.assertEqual(j['itemListElement'][0]['item'],SITE);self.assertEqual(j['itemListElement'][-1]['item'],p.canon[0],r)
                if j['@type']=='Person' and r.startswith('saints/'):continue  # checked against data/saints.json in the saint test below
                if j['@type']=='Person':
                    a=hub[r.split('/')[1]];self.assertEqual(j['name'],a['name'])
                    if 'birthDate' in j:self.assertEqual(int(j['birthDate']),a['born'])
                    if 'deathDate' in j:self.assertEqual(int(j['deathDate']),a['died'])
        home=[json.loads(x) for x in PARSED['index.html'].ld];types=[j['@type'] for j in home]
        self.assertEqual(sorted(types),['Organization','WebSite'])
        self.assertFalse(any('potentialAction' in j for j in home))  # no SearchAction: the site search is a hash route
        org=[j for j in home if j['@type']=='Organization'][0]
        self.assertEqual(org['sameAs'],['https://github.com/BibliothecaCatholica','https://x.com/BiblioCatholica','https://bibliothecacatholica.substack.com'])
        self.assertEqual((ROOT/'.well-known/atproto-did').read_text().strip(),'did:plc:phhtp6omv2vh4nua6bkmzaww')
    def test_no_review_or_faq_schema(self):
        faq_guides={'guides/magisterium-ai-vs-chatgpt-catholic-research/index.html','guides/verify-church-father-quotes-with-ai/index.html'}
        for r,p in PARSED.items():
            pat=r'"(Review|AggregateRating)"' if r in faq_guides else r'"(Review|AggregateRating|FAQPage)"'
            for x in p.ld:self.assertNotRegex(x,pat,r)
    def test_index_pages_have_intro_text(self):
        for k in('authors','library','editions','saints','doctors','timeline'):
            s=(ROOT/k/'index.html').read_text();self.assertIn('class="section-intro"',s,k)
    def test_about_page(self):
        s=(ROOT/'about/index.html').read_text();main=s[s.index('<main'):s.index('</main>')]
        sys.path.insert(0,str(ROOT/'tools'));import rights_rule
        for k in('href="/rights/"','href="/takedown/"','href="/policy/"','href="/support/"','href="/credits/"','how we make our editions'.capitalize()):self.assertIn(k,main)
        rp=(ROOT/'rights/index.html').read_text();lp=(ROOT/'licensing/index.html').read_text()  # the notes that left About live on their own pages (December 30, 2026)
        self.assertIn('first published in %d or earlier'%rights_rule.pd_last_year(),rp);self.assertIn('SHA-256',lp);self.assertIn('rights badges',rp.lower().replace('the five badges','rights badges'))
        self.assertIn(SITE+'about/',(ROOT/'sitemap.xml').read_text());self.assertIn('href="/about/"',(ROOT/'index.html').read_text())
        app=(ROOT/'app.js').read_text();self.assertIn("case 'about':",app);self.assertRegex(app,r"STATIC_SECTIONS=\[[^\]]*'about'")
    def test_nav_links_are_crawlable_paths(self):
        s=(ROOT/'index.html').read_text();nav=s[s.index('<header'):s.index('</header>')]+s[s.index('<footer'):s.index('</footer>')]
        self.assertNotRegex(nav,r'href="#/');self.assertIn('href="/authors/"',nav)
    def test_site_copy_matches_static_home(self):
        js=(ROOT/'data/site-copy.js').read_text();c=json.loads(js[len('window.SITE_COPY='):].rstrip().rstrip(';'))
        sys.path.insert(0,str(ROOT/'tools'));import site_copy;sea=site_copy.apply_season  # seasonal blocks are pruned for the build date in the pages, not in site-copy.js (December 21, 2026)
        s=(ROOT/'index.html').read_text();self.assertIn(sea(c['hero']),s);self.assertIn(sea(c['paths']),s);self.assertIn(sea(c['studyAsks']['home']),s);self.assertIn('<title>'+c['homeTitle']+'</title>',s)
        self.assertIn(sea(c['about']),(ROOT/'about/index.html').read_text().replace(' has-art plain-band',''))  # the static about page opens on the plain band
    def test_copy_rules(self):
        for f in('index.html','about/index.html','data/site-copy.js','tools/site_copy.py'):
            t=(ROOT/f).read_text().lower();self.assertNotIn('tax-deductible',t);self.assertNotIn('tax deductible',t);self.assertNotIn('amazon.',t)
    def test_images_have_alt(self):
        for r,p in PARSED.items():
            for i in p.imgs:self.assertIn('alt',i,r)
    def test_static_author_pages_skip_raw_isidore_folders(self):
        for r in PAGES:
            if r.startswith('author/'):
                s=(ROOT/r).read_text();self.assertNotRegex(s[s.index('<main'):s.index('</main>')],r'isidore\.co/CalibreLibrary/')
    # --- December 22, 2026: titles and descriptions fixed at the source (tools/build_static.py; app.js keeps them at runtime) ---
    def test_work_descriptions_do_not_repeat_the_author(self):
        # the live defect was "Augustine of Hippo Augustine looks back ...": the author link's text glued to the summary by app.js
        p=PARSED['work/confessions/index.html'];d=p.meta['description'][0]
        self.assertTrue(d.startswith('Confessions by Augustine of Hippo: Augustine looks back'),d)
        self.assertNotIn('Augustine of Hippo Augustine',d)
        for r,q in PARSED.items():
            if r.startswith('work/') and r.count('/')==2:self.assertNotRegex(q.meta['description'][0],r'^(.{4,40}?) \1\b',r)
    def test_library_description_is_a_clean_sentence(self):
        d=PARSED['library/index.html'].meta['description'][0]
        self.assertNotIn('Choose a reading path',d);self.assertRegex(d,r'[.!?]$')
    def test_saint_pages_describe_from_structured_fields_and_carry_person_jsonld(self):
        sd={x['id']:x for x in json.loads((ROOT/'data/saints.json').read_text())['saints']}
        pages=[r for r in PAGES if re.fullmatch(r'saints/[a-z0-9-]+/index\.html',r) and r.split('/')[1] in sd and sd[r.split('/')[1]]['tier']>1]
        self.assertGreaterEqual(len(pages),40)
        for r in pages:
            x=sd[r.split('/')[1]];p=PARSED[r];d=p.meta['description'][0]
            for bad in('From the title on Vatican News','Roman Martyrology','Saint of the day'):self.assertNotIn(bad,d,r)
            self.assertTrue(d.startswith(x['name']),r);self.assertNotRegex(d,'[\u2013\u2014]',r);self.assertRegex(d,r'[.!?]$',r)
            for v in x['feasts']['vatican_news']:self.assertIn(str(int(v['date'][3:])),d,r)
            j=[json.loads(t) for t in p.ld];types=[y['@type'] for y in j]
            self.assertIn('BreadcrumbList',types,r)
            if x['kind']!='person':self.assertNotIn('Person',types,r);continue
            per=j[types.index('Person')];self.assertEqual(per['name'],x['name']);self.assertEqual(per['url'],SITE+'saints/'+x['id']+'/')
            self.assertEqual(per['sameAs'],[x['wikidata']])
            if 'birthDate' in per:  # only when the record holds both years and the saint carries no tradition flag
                self.assertEqual((int(per['birthDate']),int(per['deathDate'])),(x['born']['year'],x['died']['year']));self.assertFalse(x['historicity'] and x['historicity'].get('flag'))
        agnes=[json.loads(t) for t in PARSED['saints/agnes-of-rome/index.html'].ld]
        self.assertEqual([y for y in agnes if y['@type']=='Person'][0]['birthDate'],'0291')
        self.assertEqual([y['@type'] for y in [json.loads(t) for t in PARSED['saints/barbara/index.html'].ld] if y['@type']!='Organization'],['Person','BreadcrumbList'])
        self.assertNotIn('birthDate',[y for y in [json.loads(t) for t in PARSED['saints/barbara/index.html'].ld] if y['@type']=='Person'][0])  # tradition: no life dates in the data
    def test_author_pages_use_name_forms_dates_and_offers(self):
        a=PARSED['author/heinrich-denzinger/index.html'].meta['description'][0]
        self.assertIn('1819 to 1883',a);self.assertIn('Enchiridion',a);self.assertIn('Heinrich Joseph Dominicus Denzinger',a);self.assertGreaterEqual(len(a),120)
        s=PARSED['author/antonin-dalmace-sertillanges/index.html']
        self.assertIn('Antonin Sertillanges',s.title);self.assertIn('Antonin-Dalmace Sertillanges',s.title)
        d=s.meta['description'][0];self.assertIn('1863 to 1948',d);self.assertIn('Also known as Antonin Sertillanges',d);self.assertNotIn('Isidore Index',d)
        t=PARSED['author/thomas-aquinas/index.html'].meta['description'][0];self.assertIn('Read here: Summa Theologiae',t)  # a hosted work, by title
    def test_chapter_titles_do_not_repeat_themselves(self):
        self.assertEqual(PARSED['work/confessions/ch/01-book-i/index.html'].title,'Confessions, Book I · Bibliotheca Catholica')
        n=0
        for r,q in PARSED.items():
            if re.fullmatch(r'work/[^/]+/(ch|part|sec)[^/]*/[^/]+/index\.html',r) or r.count('/')==4 and r.startswith('work/'):
                n+=1;t=q.title.replace(' · Bibliotheca Catholica','')
                m=re.fullmatch(r'(.+) \((.+), (.+)\)',t)
                if m:self.assertNotEqual(m.group(1).lower(),m.group(3).lower(),r)  # "Book I (Confessions, book I)"
        self.assertGreater(n,1000)
if __name__=='__main__':unittest.main()
