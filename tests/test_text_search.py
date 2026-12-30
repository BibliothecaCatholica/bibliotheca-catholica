"""Search inside the hosted texts (tools/build_text_search.py, scripts/text-search.js) and paragraph anchors.

The index must number paragraphs exactly as the reader does (block N is reading-p-N), hold positions rather than
passages, stay in small shards, and find a known phrase in a known edition. A small index of three editions is built
in a temporary folder; the full index (data/search/, built by `npm run build` before the tests in CI) is size-checked
when present.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_text_search as TS  # noqa: E402
from build_text_pages import split_text  # noqa: E402

ORTHODOXY = 'pg-130-r2'                       # Chesterton, Orthodoxy (designed edition with chapter pages)
SAMPLE = {ORTHODOXY, 'pg-3296', 'pg-1653-r2'}    # plus Confessions and The Imitation of Christ
LIB = json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))
EDS = {e['id']: (w, e) for w, e in TS.hosted_editions(LIB)}


class Blocks(unittest.TestCase):
    def test_blocks_are_the_readers_paragraphs(self):
        """Block N in the index is the reader's paragraph N (splitText()), so reading-p-N anchors never shift."""
        for eid in sorted(SAMPLE) + ['ia-summa-supplement']:
            data = (ROOT / EDS[eid][1]['text']).read_bytes()
            self.assertEqual(TS.split_blocks(data), split_text(data.decode('utf-8-sig')), eid)

    def test_crlf_and_byte_order_mark(self):
        data = '\ufeffTitle\r\n\r\nFirst para\r\nline two\r\n\r\n\r\n  Second “para”\r\n'.encode('utf-8')
        self.assertEqual(TS.split_blocks(data), ['Title', 'First para\nline two', 'Second “para”'])

    def test_gutenberg_header_and_licence_are_not_indexed(self):
        blocks = ['x', '*** START OF THE PROJECT GUTENBERG EBOOK X ***', 'a', 'b',
                  '*** END OF THE PROJECT GUTENBERG EBOOK X ***', 'licence']
        self.assertEqual(TS.body_range(blocks), (2, 4))

    def test_words(self):
        self.assertEqual(TS.words('Œuvres de Saint-Augustin: “Tolle, lege!” Æthelred’s ßtraße, 1908'),
                         ['oeuvres', 'de', 'saint', 'augustin', 'tolle', 'lege', 'aethelred', 'sstrasse', '1908'])
        self.assertEqual(TS.words('ἐν ἀρχῇ ἦν ὁ λόγος'), ['εν', 'αρχη', 'ην', 'λογος'])


class SmallIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.out = Path(cls.dir.name) / 'search'
        cls.man = TS.build(force=True, out=cls.out, only=SAMPLE)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_known_phrase_in_a_known_edition(self):
        hits = TS.query('"thoroughly worldly people never understand even the world"', out=self.out)
        self.assertEqual([(e, b) for e, b, _ in hits], [(ORTHODOXY, 24)])
        # paragraph 24 opens chapter II, "The Maniac", on its chapter page
        T = json.loads((ROOT / 'data/text-pages.json').read_text(encoding='utf-8'))['works']['orthodoxy']
        maniac = next(x for x in T['items'] if x['slug'] == '02-the-maniac')
        self.assertTrue(maniac['heading'] <= 24 <= maniac['end'])
        heads = json.loads((self.out / 'h' / (ORTHODOXY + '.json')).read_text(encoding='utf-8'))
        self.assertIn([23, 'Chapter II. The Maniac', 'work/orthodoxy/ch/02-the-maniac/', 43], heads)

    def test_common_words_need_the_paragraph_text(self):
        # "the" and "of" are not indexed, yet a quoted phrase with them is matched word for word
        self.assertIn('the', self.man['stop'])
        hits = TS.query('"the ethics of elfland"', out=self.out)
        self.assertIn(ORTHODOXY, {e for e, _, _ in hits})
        self.assertEqual(TS.query('the of and', out=self.out), [])

    def test_all_words_must_be_in_the_paragraph(self):
        for _, _, text in TS.query('maniac imagination', out=self.out):
            ws = set(TS.words(text))
            self.assertTrue({'maniac', 'imagination'} <= ws)

    def test_positions_not_passages(self):
        """No shard or heading list holds a run of the text: only words (sorted), numbers, and headings."""
        data = (ROOT / EDS[ORTHODOXY][1]['text']).read_text(encoding='utf-8')
        probe = 'Thoroughly worldly people never understand'
        for f in list(self.out.rglob('*.json')):
            s = f.read_text(encoding='utf-8')
            self.assertNotIn(probe, s, f)
            self.assertNotIn('never understand', s, f)
        sizes = TS.sizes(self.out)
        self.assertLess(sizes['shards']['raw'] + sizes['heads']['raw'], len(data.encode()) * 2)

    def test_sharded_and_deterministic(self):
        self.assertEqual(len(list((self.out / 't').glob('*.json'))), TS.SHARDS)
        for w in ('maniac', 'elfland', 'imagination'):
            sh = json.loads((self.out / 't' / ('%03d.json' % (TS.fnv1a(w) % TS.SHARDS))).read_text(encoding='utf-8'))
            self.assertIn(w, sh)

        def digest(d):
            h = hashlib.sha256()
            for f in sorted(Path(d).rglob('*.json')):
                if f.name != 'manifest.json':
                    h.update(f.relative_to(d).as_posix().encode() + f.read_bytes())
            return h.hexdigest()
        with tempfile.TemporaryDirectory() as d2:
            again = TS.build(force=True, out=Path(d2) / 'search', only=SAMPLE)
            self.assertEqual(digest(self.out), digest(Path(d2) / 'search'))
            self.assertEqual(again['fp'], self.man['fp'])

    def test_skipped_when_nothing_changed(self):
        before = (self.out / 't' / '000.json').stat().st_mtime_ns
        TS.build(out=self.out, only=SAMPLE)
        self.assertEqual((self.out / 't' / '000.json').stat().st_mtime_ns, before)


class FullIndex(unittest.TestCase):
    """The deployed index (data/search/, from `npm run build`): small pieces, every hosted edition."""
    def setUp(self):
        if not (TS.OUT / 'manifest.json').exists():
            self.skipTest('data/search/ is built by npm run build')
        self.man = json.loads((TS.OUT / 'manifest.json').read_text(encoding='utf-8'))

    def test_every_hosted_edition_is_searched(self):
        self.assertEqual(sorted(m['e'] for m in self.man['eds']), sorted(EDS))

    def test_shard_sizes(self):
        s = TS.sizes()
        self.assertEqual(s['shards']['files'], self.man['shards'])
        self.assertGreaterEqual(self.man['shards'], TS.SHARDS)
        self.assertLess(s['shards']['largest_gzip'], 80_000)        # one word's shard, compressed
        self.assertLess(s['heads']['largest_gzip'], 12_000)         # one edition's headings, compressed
        self.assertLess(s['manifest']['gzip'], 30_000)
        # the whole index, compressed: it grows with the library, so the budget is per edition (45 KB on December 20, 2026)
        self.assertLess(s['shards']['gzip'] + s['heads']['gzip'], 70_000 * len(self.man['eds']))
        for f in (TS.OUT / 't').glob('*.json'):
            self.assertLess(f.stat().st_size, 200_000, f.name)

    def test_known_phrase(self):
        hits = TS.query('"thoroughly worldly people never understand"', limit=5)
        self.assertIn((ORTHODOXY, 24), [(e, b) for e, b, _ in hits])

    def test_index_is_not_committed(self):
        self.assertIn('/data/search/', (ROOT / '.gitignore').read_text().split())


class Pages(unittest.TestCase):
    def test_chapter_pages_carry_paragraph_anchors(self):
        page = ROOT / 'work/orthodoxy/ch/02-the-maniac/index.html'
        if not page.exists():
            self.skipTest('chapter pages are built by tools/build_static.py')
        html = page.read_text(encoding='utf-8')
        for n in range(24, 44):
            self.assertEqual(html.count('id="reading-p-%d"' % n), 1, n)
        self.assertRegex(html, r'<article class="reading-text[^"]*" aria-label="The Maniac" data-cite-work="orthodoxy" '
                               r'data-cite-edition-id="pg-130-r2" data-cite-author="G\. K\. Chesterton" '
                               r'data-cite-title="Orthodoxy" data-cite-part="Chapter II, “The Maniac”" data-cite-edition="')

    def test_search_page(self):
        page = ROOT / 'search-texts/index.html'
        if not page.exists():
            self.skipTest('built by tools/build_static.py')
        html = page.read_text(encoding='utf-8')
        self.assertIn('<form class="ts-form" id="ts-form" role="search" action="/search-texts/" method="get">', html)
        self.assertIn('<label for="ts-q">', html)
        self.assertIn('<script defer src="/scripts/text-search.js?v=', html)
        self.assertIn('<noscript>', html)
        self.assertIn('window.BC_BOOT="search-texts"', html)
        self.assertNotRegex(html, '[–—]')

    def test_quote_finder_page(self):
        page = ROOT / 'quote-finder/index.html'
        if not page.exists():
            self.skipTest('built by tools/build_static.py')
        html = page.read_text(encoding='utf-8')
        self.assertIn('id="qf-form"', html)
        self.assertIn('<script defer src="/scripts/quote-finder.js?v=', html)
        self.assertIn('window.BC_BOOT="quote-finder"', html)
        self.assertNotRegex(html, '[–—]')
        # Written permission (Dec 24, 2026): the label sits on this page only, linked to magisterium.com, hidden until results exist
        self.assertIn('<section id="qf-mag" class="qf-mag" aria-labelledby="qf-mag-h" hidden><h2 id="qf-mag-h" class="qf-mag-h"><a href="https://www.magisterium.com/" target="_blank" rel="noopener">Powered by Magisterium AI</a>', html)
        # The old promise stands until the search is switched on (the script swaps it only after /api/magisterium-search?status=1 says yes)
        self.assertIn('<span id="qf-priv">Nothing you type leaves your browser.</span>', html)

    def test_no_third_party_requests(self):
        for f in ('scripts/text-search.js', 'scripts/cite.js', 'scripts/quote-finder.js'):
            js = (ROOT / f).read_text(encoding='utf-8')
            self.assertNotRegex(js, r'https?://(?!bibliothecacatholica\.com)', f)
            self.assertNotIn('track(', js, f)

    def test_build_runs_the_index(self):
        build = json.loads((ROOT / 'package.json').read_text())['scripts']['build']
        self.assertLess(build.index('tools/build_text_pages.py'), build.index('tools/build_text_search.py'))


class Parity(unittest.TestCase):
    """scripts/text-search.js folds, splits, and hashes words exactly as the builder does."""
    def test_js_matches_python(self):
        samples = ['Œuvres de Saint-Augustin: “Tolle, lege!”', 'ἐν ἀρχῇ ἦν ὁ λόγος', 'Æthelred’s ßtraße, 1908',
                   'THE MANIAC', 'Glória in excélsis Deo', 'naïve façade coöperate']
        js = ("const T=require(process.argv[1]);const S=JSON.parse(process.argv[2]);"
              "console.log(JSON.stringify(S.map(s=>{const w=T.words(s);return [w,w.map(x=>T.fnv(x))]})))")
        try:
            out = subprocess.run(['node', '-e', js, str(ROOT / 'scripts/text-search.js'), json.dumps(samples)],
                                 capture_output=True, text=True, check=True).stdout
        except FileNotFoundError:
            self.skipTest('node is not installed')
        got = json.loads(out)
        for s, (w, h) in zip(samples, got):
            self.assertEqual(w, TS.words(s), s)
            self.assertEqual(h, [TS.fnv1a(x) for x in w], s)


if __name__ == '__main__':
    unittest.main()


class ShardCount(unittest.TestCase):
    """The shard count doubles with the index, so one word's download stays level as books are added."""

    def test_count_doubles_past_the_mean_size(self):
        self.assertEqual(TS.shard_count(0), TS.SHARDS)
        self.assertEqual(TS.shard_count(TS.SHARDS * TS.SHARD_BYTES), TS.SHARDS)
        self.assertEqual(TS.shard_count(TS.SHARDS * TS.SHARD_BYTES + 1), TS.SHARDS * 2)
        self.assertEqual(TS.shard_count(5 * TS.SHARDS * TS.SHARD_BYTES), TS.SHARDS * 8)

    def test_the_page_names_shards_as_the_build_does(self):
        import subprocess
        js = ("var T=require('./scripts/text-search.js');console.log(JSON.stringify([T.shardName('grace',512),"
              "T.shardName('grace',4096),T.shardName('charity',4096)]))")
        got = json.loads(subprocess.run(['node', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
        self.assertEqual(got, ['%03d' % (TS.fnv1a('grace') % 512), '%03d' % (TS.fnv1a('grace') % 4096),
                               '%03d' % (TS.fnv1a('charity') % 4096)])
