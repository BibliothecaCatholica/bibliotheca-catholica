"""Pray section audit (November 30, 2026): the static /saints/, /prayers/, and rites output, and saints.json hygiene."""
import json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
MONTHS=r'January|February|March|April|May|June|July|August|September|October|November|December'
def main_of(p):
    h=(ROOT/p).read_text();m=re.search(r'<main\b.*?</main>',h,re.S);return m.group(0)

class PrayAudit(unittest.TestCase):
    def test_static_saints_today_line_is_dateless(self):
        m=main_of('saints/index.html')
        line=re.search(r'<p class="home-today" id="saints-today">.*?</p>',m)
        self.assertTrue(line,'dateless Today line on /saints/')
        self.assertNotRegex(line.group(0),r'\d');self.assertNotRegex(line.group(0),MONTHS)
        self.assertNotRegex(m,r'Today, \d')

    def test_static_saints_sort_and_labels(self):
        import build_static as B
        S=json.loads((ROOT/'data/saints.json').read_text())['saints']
        self.assertEqual([s['name'] for s in S if s['name'].startswith('Saint ')],[])
        rows=re.findall(r'<li class="saint-row">(.*?)</li>',main_of('saints/index.html'))
        names=[re.search(r'<a [^>]*>([^<]+)</a>',r).group(1) for r in rows]
        keys=[B.s_sort({'name':n.replace('&amp;','&')}) for n in names]
        self.assertEqual(keys,sorted(keys),'the static list follows s_sort')
        i=names.index('Mother Teresa of Calcutta');self.assertTrue(keys[i-1][0].startswith('t'))
        mi=next(r for r in rows if '>Michael</a>' in r)
        self.assertEqual(mi.count('Archangel'),1,mi)
        self.assertEqual(B.s_sort({'name':'Mother Teresa of Calcutta'})[0],'teresa of calcutta')

    def test_status_notes_resolved_after_review(self):
        S={s['id']:s for s in json.loads((ROOT/'data/saints.json').read_text())['saints']}
        # ops #18 (December 1, 2026): the owner's calls resolved the flags; tests/test_ops18.py pins each value
        for i in('gregory-of-nyssa','andrew-of-crete','epiphanius-of-salamis','macarius-of-egypt','moses-the-black','dymphna','romanos-the-melodist'):
            self.assertEqual(S[i]['status']['value'],'saint',i)
        for i in('richard-rolle','julian-of-norwich','joachim-of-fiore'):
            self.assertEqual(S[i]['status']['value'],'unknown',i);self.assertTrue(S[i]['status'].get('note'),i)

    def test_static_prayers_grouped_by_category(self):
        m=main_of('prayers/index.html')
        heads=re.findall(r'<h2>([^<]+)</h2>',m)
        for c in('Daily','Prayer collections','Rosary &amp; chaplets','Apps','Find a parish'):self.assertNotIn(c,heads)  # outside lists moved to /resources/ on December 24, 2026
        self.assertIn('href="/resources/"',m)
        hs=[int(x) for x in re.findall(r'<h([1-6])\b',m)]
        self.assertEqual(hs[0],1);self.assertFalse([1 for a,b in zip(hs,hs[1:]) if b>a+1],'no skipped heading levels')

    def test_pray_pages_use_https_and_american_spelling(self):
        for p in ['prayers/index.html','saints/index.html','saints/calendar/index.html','rites/index.html']+sorted(str(x.relative_to(ROOT)) for x in (ROOT/'rites').glob('*/index.html')):
            m=main_of(p)
            self.assertNotRegex(m,r'href="http://',p)
            self.assertNotRegex(m,r'(?i)\bcolour',p)

    def test_regina_caeli_collect(self):
        js=(ROOT/'data/prayers.js').read_text()
        reg=re.search(r"\{id:'regina'.*?\}",js).group(0)
        self.assertIn('Let us pray. O God, who by the resurrection of thy Son',reg)  # the traditional English; see tests/test_ops18.py
        self.assertIn('Oremus. Deus, qui per resurrectionem Filii tui',reg)

if __name__=='__main__':unittest.main()
