"""v16 rights badges: data, open datasets, and the /rights and /takedown pages. Not legal advice."""
import csv,json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import build_rights as BR
RD=json.loads((ROOT/'data/rights.json').read_text())
HOST={k for k,v in BR.STATUSES.items() if v['hostable']}
def js(path,var):
    s=(ROOT/path).read_text();return json.loads(s[len('window.%s='%var):].rstrip().rstrip(';'))
def lum(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)];c=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in c];return .2126*c[0]+.7152*c[1]+.0722*c[2]
def ratio(a,b):
    a,b=lum(a),lum(b);return (max(a,b)+.05)/(min(a,b)+.05)
class RightsData(unittest.TestCase):
    def test_five_statuses_and_hostable_set(self):
        self.assertEqual(list(BR.STATUSES),['public_domain_us','open_license','permission_granted','link_only','unknown'])
        self.assertEqual(HOST,{'public_domain_us','open_license','permission_granted'})
    def test_validates_and_covers_every_record(self):
        ids=BR.validate(RD);self.assertEqual(len(ids),6633)
    def test_leads_are_never_public_domain(self):
        for code in ('H1','H2','H3','U1a','U1b','U1c','U2','U2a','U3','U4'):
            self.assertEqual(RD['codes'][code]['status'],'unknown',code)
        for code in ('H1','H2','H3','U1a'):self.assertTrue(RD['codes'][code]['text'].startswith('Lead, not confirmed'),code)
        for code in ('L1','L2','L3','L4','L5','L6'):self.assertEqual(RD['codes'][code]['status'],'link_only',code)
    def test_no_hostable_status_without_evidence(self):
        for i,r in RD['records'].items():
            s=BR.status_of(RD,r)
            if s in HOST:
                self.assertIn(r[0],('P1','M'),i);self.assertGreater(len(r[1]),20,i)
                self.assertRegex(BR.checked_of(RD,r),r'^\d{4}-\d{2}-\d{2}$')
    def test_conservative_counts(self):
        from collections import Counter
        c=Counter(BR.status_of(RD,r) for r in RD['records'].values())
        self.assertLessEqual(c['public_domain_us'],20);self.assertEqual(c['open_license']+c['permission_granted'],len([1 for r in RD['records'].values() if r[0]=='M' and r[3] in('open_license','permission_granted')]))
        self.assertEqual(sum(c.values()),6633)
        self.assertEqual(BR.status_of(RD,RD['records']['6248']),'unknown')  # TAN ISBN edition of Lord of the World: needs a person
class MatchesAndOpenData(unittest.TestCase):
    def test_matches_are_a_plain_id_to_work_map(self):
        im=json.loads((ROOT/'data/isidore-matches.json').read_text())
        self.assertEqual(im,js('data/isidore-matches.js','ISIDORE_MATCHES'))
        for L in im['matches'].values():
            for b in L:self.assertNotIn('r',b)  # the rights status is no longer carried: nothing shows the matches
        self.assertNotIn('rightsChecked',im)

    def test_index_datasets_are_not_published(self):
        for n in ('isidore-index','isidore-folders'):
            for e in ('json','csv'):self.assertFalse((ROOT/('data/open/%s.%s'%(n,e))).exists(),n)
        man=json.loads((ROOT/'data/open/manifest.json').read_text())
        self.assertFalse([d for d in man['datasets'] if d['name'].startswith('isidore')])
        self.assertNotIn('isidore-index',(ROOT/'data/open/README.md').read_text().split('## Changelog')[0])
class Pages(unittest.TestCase):
    def test_static_pages(self):
        for k in ('rights','takedown'):
            s=(ROOT/k/'index.html').read_text()
            self.assertIn('This is not legal advice.',s,k)
            self.assertEqual(s.count('googletagmanager.com/gtag/js'),1,k);self.assertIn("'send_page_view': false",s)
            self.assertIn("window.BC_BOOT=\"%s\""%k,s)
            self.assertNotRegex(s.lower(),r'tax[- ]deductible|amazon\.|amzn\.')
            self.assertIn('<loc>https://bibliothecacatholica.com/%s/</loc>'%k,(ROOT/'sitemap.xml').read_text())
            self.assertIn('%s/index.html'%k,(ROOT/'docs/static-pages.txt').read_text())
    def test_takedown_contact_is_the_owners_email_and_nothing_invented(self):
        # The takedown contact is the support email. Name and postal address: not decided.
        s=(ROOT/'takedown/index.html').read_text();body=s[s.index('<main'):s.index('</main>')]
        self.assertNotIn('PLACEHOLDER',body)
        self.assertIn('<a href="mailto:micahwatson@bibliothecacatholica.com">micahwatson@bibliothecacatholica.com</a>',body)
        self.assertEqual(re.findall(r'mailto:([^"]+)',body),['micahwatson@bibliothecacatholica.com'])
        self.assertNotRegex(body,r'(?i)designated agent:|postal address:')
        for k in ('512(c)(3)','512(g)(3)','penalty of perjury','good faith'):self.assertIn(k,body)
    def test_rights_page_explains(self):
        s=(ROOT/'rights/index.html').read_text()
        sys.path.insert(0,str(ROOT/'tools'));import rights_rule
        for k in ('Public domain (US)','Open license','Permission granted','Link only','Unknown','first published in %d or earlier'%rights_rule.pd_last_year(),'When we cannot confirm a book’s rights, we do not host it','href="/policy/"','checked','may not be in the public domain in your country'):self.assertIn(k,s)
    def test_app_routes_and_footer(self):
        app=(ROOT/'app.js').read_text();html=(ROOT/'index.html').read_text()
        self.assertIn("case 'rights':case 'takedown':case 'licensing':rightsPage(p[0])",app)
        self.assertRegex(app,r"STATIC_SECTIONS=\[[^\]]*'rights','takedown'")
        # v17: footer links are real paths (app.js routes them as hashes on the home page)
        self.assertIn('href="/rights/">Rights &amp; Permissions</a>',html);self.assertIn('href="/takedown/">Takedown requests</a>',html)
        self.assertLess(html.index('scripts/rights.js'),html.index('scripts/library.js'))
        P=js('data/rights-pages.js','RIGHTS_PAGES')
        # Phase A: the static copy writes hash links that have a static page as real paths (build_static.py unhash())
        unhash=lambda h:re.sub(r'href="/?#/([a-z0-9/-]+?)/?"',lambda m:'href="/'+m.group(1)+'/"' if (ROOT/m.group(1)/'index.html').exists() else m.group(0),h)
        for k in ('rights','takedown'):self.assertIn(unhash(P[k]),(ROOT/k/'index.html').read_text().replace(' has-art plain-band',''))  # the static page adds the plain band class (build_static PLAIN_BAND_ROUTES); the browser adds it in render()
    def test_badge_contrast_aa_light_and_dark(self):
        css=(ROOT/'styles.css').read_text()
        pairs=re.findall(r'(\[data-theme=dark\] )?\.rb-([a-z-]+)\{color:(#[0-9a-f]{6});background:(#[0-9a-f]{6})',css)
        self.assertEqual(len(pairs),10)
        for dark,k,fg,bg in pairs:self.assertGreaterEqual(ratio(fg,bg),4.5,(k,dark))
        for _,k,fg,_ in [p for p in pairs if not p[0]]:self.assertGreaterEqual(ratio(fg,'#fffaf0'),4.5,k)
        for _,k,fg,_ in [p for p in pairs if p[0]]:self.assertGreaterEqual(ratio(fg,'#24201c'),4.5,k)
    def test_gutenberg_urls_use_https(self):
        for rel in ('data/rights.json',):
            s=(ROOT/rel).read_text(encoding='utf-8')
            self.assertNotRegex(s,r'http://(www\.)?gutenberg\.org',rel)
    def test_catalog_bundles_are_not_shipped(self):
        for f in ('data/books.js','data/rights.js','data/isidore-authors.js','scripts/isidore-subjects.js'):self.assertFalse((ROOT/f).exists(),f)
        for f in ('data/books.json','data/rights.json'):self.assertTrue((ROOT/f).exists(),f)  # maintenance sources stay
if __name__=='__main__':unittest.main()
