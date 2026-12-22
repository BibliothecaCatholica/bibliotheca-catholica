"""ops #18 review (December 1, 2026): saint statuses, calendar dates, the Andrew split, unofficial titles, life dates, and the Regina Caeli collect."""
import hashlib, json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
def jl(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def saints():return {s['id']:s for s in jl('data/saints.json')['saints']}
def days():return jl('data/saints-days.json')['days']
def entry(md,sub):
    r=[e for e in days()[md] if sub in e['n']];assert len(r)==1,(md,sub,r);return r[0]
def main_of(p):
    h=(ROOT/p).read_text(encoding='utf-8');m=re.search(r'<main\b.*?</main>',h,re.S);return m.group(0)
UNOFFICIAL=('richard-rolle','julian-of-norwich','joachim-of-fiore')
class Ops18(unittest.TestCase):
    def test_eight_statuses_resolved(self):
        S=saints()
        for i in('gregory-of-nyssa','andrew-of-crete','epiphanius-of-salamis','macarius-of-egypt','moses-the-black','dymphna','romanos-the-melodist'):
            st=S[i]['status'];self.assertEqual(st['value'],'saint',i);self.assertNotIn('review',st,i)
            self.assertTrue(st['source_url'].startswith('http') and st.get('source_label'),i)
        self.assertIn('long-standing cult',S['dymphna']['status']['note'])

    def test_unofficial_titles_dropped(self):
        S=saints()
        for i in UNOFFICIAL:
            st=S[i]['status'];self.assertEqual(st['value'],'unknown',i);self.assertNotIn('review',st,i)
            self.assertRegex(st['note'],r'(?i)not formally|never officially',i);self.assertIn('not a decree',st['note'],i)
            for a in S[i]['aliases']:self.assertNotRegex(a,r'^(St\.|Saint|Blessed|Bl\.)\b',i+': '+a)
        self.assertIn('not a feast day',S['richard-rolle']['status']['note'])
        self.assertNotIn('09-29',S['richard-rolle']['feasts']['other_wikidata']['dates'])
        D=days()
        for md,sub,g in(('09-29','Richard Rolle','richard-rolle'),('05-13','Julian of Norwich','julian-of-norwich'),('03-30','Joachim of Fiore','joachim-of-fiore')):
            e=entry(md,sub);self.assertEqual(e['g'],g);self.assertEqual(e['t'],'unknown');self.assertFalse(re.match(r'(St\.|Saint|Blessed|Bl\.)\b',e['n']),e['n'])
            self.assertRegex(e['f'],r'(?i)not formally')
        self.assertEqual(entry('09-29','Richard Rolle')['n'],'Richard Rolle of Hampole')
        self.assertIn('date of his death, not a feast day',entry('09-29','Richard Rolle')['f'])
        for md,L in D.items():
            for e in L:self.assertNotRegex(e['n'],r'(?i)\b(blessed|st\.|saint)\s+(richard rolle|julian of norwich|joachim of fiore)',md)

    def test_unofficial_titles_absent_from_static_and_data(self):
        for p in('saints/calendar/09-29/index.html','saints/calendar/05-13/index.html','saints/calendar/03-30/index.html'):
            m=main_of(p);self.assertNotRegex(m,r'(?i)\b(blessed|st\.|saint)\s+(richard rolle|julian of norwich|joachim of fiore)',p)
        sd=jl('data/saint-of-the-day.json')
        txt=json.dumps(sd)
        self.assertNotRegex(txt,r'(?i)(blessed|st\.|saint) (richard rolle|julian of norwich|joachim of fiore)')
        for i in UNOFFICIAL:
            m=main_of('saints/%s/index.html'%i) if (ROOT/('saints/%s/index.html'%i)).exists() else main_of('author/%s/index.html'%i)
            self.assertNotRegex(m,r'(?i)\b(blessed|st\.)\s+(richard rolle|julian of norwich|joachim of fiore)',i)

    def test_calendar_dates(self):
        D=days()
        self.assertEqual(entry('01-10','Gregory of Nyssa')['g'],'gregory-of-nyssa')
        self.assertFalse([e for e in D['03-09'] if e.get('g')=='gregory-of-nyssa'])
        m=entry('01-19','Macarius of Egypt');self.assertEqual(m['g'],'macarius-of-egypt');self.assertIn('Older Latin calendars keep 15 January.',m['f'])
        self.assertFalse([e for e in D['01-15'] if e.get('g')=='macarius-of-egypt'])
        d=entry('05-30','Dymphna');self.assertEqual(d['g'],'dymphna');self.assertIn('Traditionally also kept on 15 May.',d['f'])
        self.assertEqual(entry('10-01','Romanos the Melodist')['n'],'St. Romanos the Melodist')

    def test_andrew_split(self):
        D=days();S=saints()
        a=entry('07-04','Andrew of Crete');self.assertEqual(a['g'],'andrew-of-crete');self.assertIn('Lesbos',a['f']);self.assertNotIn('in Crete',a['f'].split('Archbishop')[0])
        c=entry('10-20','Andrew the Calybite');self.assertNotIn('g',c);self.assertEqual(c['t'],'saint')
        self.assertFalse([e for e in D['10-20'] if e.get('g')=='andrew-of-crete'])
        self.assertNotIn('andrew-the-calybite',S);self.assertNotIn('763',json.dumps(D['10-20']))
        self.assertNotIn('c.763',(ROOT/'data/saints-days.json').read_text(encoding='utf-8'))
        m=main_of('saints/calendar/10-20/index.html');self.assertNotIn('andrew-of-crete',m);self.assertIn('Andrew the Calybite',m)

    def test_life_dates(self):
        S=saints();H={a['id']:a for a in jl('data/catholic-hub.json')['authors']}
        self.assertEqual(S['moses-the-black']['years_display'],'c. 330 to c. 405');self.assertEqual(H['moses-the-black']['dshow'],'c. 330 to c. 405')
        self.assertEqual((S['moses-the-black']['born']['year'],S['moses-the-black']['died']['year']),(330,405))
        self.assertEqual(S['gregory-of-nyssa']['years_display'],'c. 335 to c. 395');self.assertEqual(H['gregory-of-nyssa']['dshow'],'c. 335 to c. 395')
        self.assertEqual((S['gregory-of-nyssa']['born']['year'],S['gregory-of-nyssa']['died']['year']),(335,395))
        self.assertIn('Born: c.335',entry('01-10','Gregory of Nyssa')['f']);self.assertIn('Died: c.395.',entry('01-10','Gregory of Nyssa')['f'])
        f=entry('08-28','Moses the Black')['f'];self.assertIn('Born: c.330',f);self.assertIn('Died: c.405',f)
        m=main_of('saints/moses-the-black/index.html') if (ROOT/'saints/moses-the-black/index.html').exists() else main_of('author/moses-the-black/index.html')
        self.assertIn('c. 330 to c. 405',m)
        self.assertIn('<h1>Moses the Black (c. 330 to c. 405)</h1>',(ROOT/'author/moses-the-black/index.html').read_text(encoding='utf-8'))
        self.assertIn('<h1>Gregory of Nyssa (c. 335 to c. 395)</h1>',(ROOT/'author/gregory-of-nyssa/index.html').read_text(encoding='utf-8'))

    def test_no_dashes_in_edited_entries(self):
        for md,sub in(('01-10','Gregory of Nyssa'),('01-19','Macarius of Egypt'),('05-30','Dymphna'),('07-04','Andrew of Crete'),('10-20','Andrew the Calybite'),('08-28','Moses the Black'),('09-29','Richard Rolle'),('05-13','Julian of Norwich'),('03-30','Joachim of Fiore')):
            e=entry(md,sub);self.assertNotRegex(e['n']+e.get('f',''),'[\u2013\u2014]',md)
        for i in('gregory-of-nyssa','moses-the-black','richard-rolle','julian-of-norwich','joachim-of-fiore','dymphna'):
            s=saints()[i];self.assertNotRegex(json.dumps(s['status'],ensure_ascii=False)+s.get('years_display',''),'[\u2013\u2014]',i)

    def test_regina_caeli(self):
        js=(ROOT/'data/prayers.js').read_text(encoding='utf-8');reg=re.search(r"\{id:'regina'.*?\}",js).group(0)
        self.assertIn('eius Genetricem Virginem Mariam',reg);self.assertNotIn('Genitricem',reg)
        self.assertIn('didst vouchsafe to give joy to the world;',reg);self.assertNotIn('whole world',reg)
        self.assertIn('thy Son',reg);self.assertRegex(reg,r"note:'[^']*traditional wording, not the current approved translation")


    def test_cache_tokens_bumped(self):
        tok='20261201-ops18'
        html=(ROOT/'tools/templates/index.html').read_text(encoding='utf-8')
        for src in('data/data.js','data/prayers.js'):
            self.assertIn('src="%s?v=%s"'%(src,tok),html,'template '+src)
        for src,v in(('scripts/saints.js','20261220-calm4'),('scripts/timeline.js','20261210-calm8')):  # bumped in the December 10 polish pass 7; saints again December 17 (gallery link names) and December 19 (hagiography shelf covers)
            self.assertIn('src="%s?v=%s"'%(src,v),html,'template '+src)
        import hashlib,re
        m=re.search(r"var VER='([^']*)'",(ROOT/'scripts/saints.js').read_text(encoding='utf-8'))
        self.assertEqual(m.group(1),hashlib.sha256((ROOT/'data/saints.js').read_bytes()).hexdigest()[:10],'run tools/build_saints.py: scripts/saints.js VER must be the hash of data/saints.js')
        # Built pages carry content tokens (content_tokens() in tools/build_static.py, December 20, 2026), and generated
        # pages copy the home page's tokens.
        def ctok(f):return hashlib.sha256((ROOT/f).read_bytes()).hexdigest()[:10]
        for p in('index.html','prayers/index.html'):
            built=(ROOT/p).read_text(encoding='utf-8')
            for src in('data/data.js','data/prayers.js','scripts/saints.js','scripts/timeline.js'):
                self.assertIn('src="%s?v=%s"'%(src,ctok(src)),built,p+' '+src)

if __name__=='__main__':unittest.main()
