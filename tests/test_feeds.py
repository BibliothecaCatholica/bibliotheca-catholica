"""feed.xml, opds.xml, opensearch.xml, and manifest.webmanifest (tools/build_feeds.py, written at deploy)."""
import json,sys,unittest
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build_feeds as F, assemble_dist as A
ATOM='{http://www.w3.org/2005/Atom}';SITE='https://bibliothecacatholica.com/'
LIB=json.loads((ROOT/'data/library.json').read_text());EPUBS=json.loads((ROOT/'data/epubs.json').read_text())['epubs']

class Feeds(unittest.TestCase):
    def test_atom_feed_lists_newest_hosted_works(self):
        xml,n=F.atom_feed(LIB,set());root=ET.fromstring(xml);entries=root.findall(ATOM+'entry')
        self.assertEqual(len(entries),n);self.assertTrue(0<n<=F.FEED_MAX)
        days=[e.find(ATOM+'updated').text for e in entries];self.assertEqual(days,sorted(days,reverse=True))
        self.assertEqual(root.find(ATOM+'updated').text,days[0])
        ids={w['id'] for w in LIB['works'] if w.get('added') and F.hosted(w)}
        for e in entries:
            url=e.find(ATOM+'id').text;self.assertTrue(url.startswith(SITE+'work/') and url.endswith('/'))
            self.assertIn(url[len(SITE+'work/'):-1],ids);self.assertTrue(e.find(ATOM+'summary').text)

    def test_opds_catalog_lists_every_published_epub_once(self):
        xml,n=F.opds_feed(LIB,EPUBS,set());root=ET.fromstring(xml);entries=root.findall(ATOM+'entry')
        self.assertEqual(n,len(EPUBS));self.assertEqual(len(entries),n)
        hrefs=[]
        for e in entries:
            acq=[l for l in e.findall(ATOM+'link') if l.get('rel')=='http://opds-spec.org/acquisition/open-access' and l.get('type')=='application/epub+zip']
            self.assertEqual(len(acq),1);hrefs.append(acq[0].get('href'));self.assertTrue(acq[0].get('href').startswith('https://'))
            self.assertTrue(e.find(ATOM+'id').text.startswith('urn:sha256:'))
        self.assertEqual(len(set(hrefs)),n)
        self.assertEqual({v.get('url') or SITE+v['path'] for v in EPUBS.values()},set(hrefs))

    def test_flagged_works_stay_out(self):
        wid=next(w['id'] for w in LIB['works'] if w.get('added') and any(e['id'] in EPUBS for e in F.hosted(w)))
        self.assertNotIn('work/'+wid+'/',F.atom_feed(LIB,{wid})[0]);self.assertNotIn('work/'+wid+'/',F.opds_feed(LIB,EPUBS,{wid})[0])

    def test_opensearch_and_manifest(self):
        ET.fromstring(F.opensearch());self.assertIn(SITE+'search/?lookup={searchTerms}',F.opensearch())
        m=json.loads(F.manifest())
        for i in m['icons']:self.assertTrue((ROOT/i['src'].lstrip('/')).is_file(),i['src'])
        self.assertEqual(m['start_url'],'/')

    def test_outputs_ship_and_pages_point_to_them(self):
        for f in F.OUTPUTS:
            self.assertTrue(A.is_public(Path(f),frozenset()),f);self.assertIn(f,A.REQUIRED_DIST_FILES);self.assertIn(f,A.BUILT_ROOT_FILES)
            self.assertIn('/'+f+'\n',(ROOT/'.gitignore').read_text())
        tpl=(ROOT/'tools/templates/index.html').read_text()
        for f in ('feed.xml','opensearch.xml','manifest.webmanifest'):self.assertIn('href="/'+f+'"',tpl)

    def test_offline_worker_ships_and_is_network_first(self):
        self.assertTrue(A.is_public(Path('sw.js'),frozenset()))
        sw=(ROOT/'sw.js').read_text();self.assertIn('fetch(req).then',sw);self.assertNotIn('addAll',sw)  # no precache: online readers always get the server's copy
        self.assertIn("navigator.serviceWorker.register('/sw.js')",(ROOT/'app.js').read_text())

if __name__=='__main__':unittest.main()
