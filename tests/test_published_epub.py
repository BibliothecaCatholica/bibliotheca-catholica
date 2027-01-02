"""Published EPUBs: built in the site build by
tools/build_epub.py --publish, content-hashed names, a manifest (path, sha256, size), linked as "EPUB (this edition)"
ahead of the external EPUB links, with the verbatim Gutenberg 1.E.1 sentence and the full licence inside."""
import hashlib, html, io, json, re, sys, unittest, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import published  # noqa: E402
import structure_text as ST  # noqa: E402
from notices import PG_LINE  # noqa: E402

M = json.loads((ROOT / 'data/epubs.json').read_text())['epubs']


def heads(ed):
    """The chapter headings of an edition's map in tools/text_pages.py (WORKS), whitespace collapsed."""
    sys.path.insert(0, str(ROOT / 'tools'))
    from text_pages import WORKS
    out = set()
    for w in WORKS.values():
        if w['edition'] != ed:
            continue
        for p in w['parts']:
            h = p[3]['text'] if isinstance(p[3], dict) else p[3]
            h = ' '.join(h) if isinstance(h, tuple) else h  # a tuple of blocks, also inside an occurrence dict
            out.add(' '.join(h.split()))
    return out

class PublishedEpub(unittest.TestCase):
    def test_one_per_structured_edition_with_a_hashed_name_and_manifest(self):
        self.assertEqual(set(M), {ed for (w, ed) in ST.EDITIONS})
        self.assertEqual(sorted(p.name for p in (ROOT / 'downloads/epub').glob('*')), sorted(Path(v['path']).name for v in M.values()))
        for ed, v in M.items():
            data = (ROOT / v['path']).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), v['sha256'], ed)
            self.assertEqual(len(data), v['size'], ed)
            self.assertEqual(v['path'], 'downloads/epub/%s-%s.%s.epub' % (v['work'], ed, v['sha256'][:12]))
        js = (ROOT / 'data/epubs.js').read_text()
        self.assertEqual(json.loads(js[len('window.EPUBS='):].rstrip().rstrip(';')), {k: {x: v[x] for x in ('path', 'size', 'url', 'pdf', 'part') if x in v} for k, v in M.items()})
        self.assertIn('python3 tools/build_epub.py --publish', (ROOT / 'package.json').read_text())

    def test_notice_and_full_licence_inside(self):
        sentence = ' '.join(html.unescape(re.sub(r'<[^>]+>', '', PG_LINE)).split())
        flat_cache = flat_text = None
        for ed, v in M.items():
            z = zipfile.ZipFile(io.BytesIO((ROOT / v['path']).read_bytes()))
            self.assertEqual(z.namelist()[0], 'mimetype')
            self.assertTrue(all(i.compress_type == zipfile.ZIP_STORED for i in z.infolist()), ed)
            text = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', b''.join(z.read(n) for n in z.namelist() if n.endswith('.xhtml')).decode())).split())
            if ed.startswith('pg-') and json.loads((ROOT / 'data/sources' / (ed + '.json')).read_text()).get('kind') != 'public-domain-text':
                self.assertIn(sentence, text, ed)  # the 1.E.1 sentence, verbatim, at the end of the text
                self.assertIn('START: FULL LICENSE', text, ed)
                self.assertIn('1.E.1. The following sentence', text, ed)
            elif not ed.startswith('se-'):  # another public-domain source (Trent, November 20, 2026): its own header and
                # notes, verbatim, in the notice appendix (tools/build_epub.py copies the blocks before the first chapter)
                # (the first block may sit in the appendix and the rest in the front matter, so each block is checked)
                rec = json.loads((ROOT / 'data/sources' / (ed + '.json')).read_text())
                if rec.get('kind') == 'ocr-transcription':  # a scan transcription (chapter maps batch 5, December 11, 2026): the
                    # notice is the header of our own transcription, the blocks before its START marker, kept verbatim
                    raw = (ROOT / 'data/texts' / (ed + '.txt')).read_text(encoding='utf-8')
                    notice = raw.split('*** START OF THE TRANSCRIPTION ***')[0].strip()
                elif 'sourceNotice' in rec:
                    notice = rec['sourceNotice'][:600]
                else:  # a public-domain text whose source record has no separate notice (CCEL, December 18, 2026): the header
                    # of the hosted text itself, the blocks before its START marker, kept verbatim
                    raw = (ROOT / 'data/texts' / (ed + '.txt')).read_text(encoding='utf-8')
                    notice = raw.split('*** START OF THE HOSTED TEXT')[0].strip()
                for block in notice.split('\n\n')[:-1]:
                    if ' '.join(block.split()) in heads(ed):
                        continue  # a source with no header of its own (eBible, November 21, 2026): its notice is the
                        # text's opening, where a mapped chapter heading is shown as the chapter's title instead
                    # the display layer (December 20, 2026) hides underscore italics in spans, so compare without them
                    # (and curls quotation marks and dashes, so compare with those straightened)
                    flat = lambda x: ' '.join(x.replace('_', ' ').replace('*', ' ').translate({0x2018: 39, 0x2019: 39, 0x201c: 34, 0x201d: 34, 0x2014: 45, 0x2013: 45}).replace('--', '-').split()).replace(' ', '')  # raised note calls are tags that spacing cannot survive
                    flat_text = flat_text if flat_cache == ed else flat(text)
                    flat_cache = ed
                    self.assertIn(flat(block), flat_text, ed)
            else:  # Standard Ebooks: its own notice at the end and its CC0 dedication from the source file
                from notices import SE_NOTICE
                self.assertIn(' '.join(SE_NOTICE.split()), text, ed)
                self.assertIn('CC0', text, ed)
            self.assertNotIn('review copy', text.lower(), ed)  # the pilot's review-copy marker (the phrase "not published" occurs in Newman's text)

    def test_typeset_pdfs_are_recorded_for_the_current_epub(self):
        P = published.load_pdfs()['pdfs']
        base = published.load_manifest()['publicBase']
        for ed, p in P.items():
            self.assertIn(ed, M)
            self.assertEqual(p['epubSha256'], M[ed]['sha256'], ed + ': the EPUB changed; rebuild its PDF (tools/publish_pdfs.py)')
            self.assertEqual(p['key'], 'pdf/%s-%s.%s.pdf' % (M[ed]['work'], ed, p['sha256'][:12]))
            self.assertEqual(p['url'], base + '/' + p['key'])
            self.assertEqual(M[ed]['pdf'], {'url': p['url'], 'size': p['size']})
            page = (ROOT / ('work/%s/index.html' % M[ed]['work'])).read_text()
            self.assertIn('<a download href="%s">PDF (this edition)</a>' % p['url'], page)

    def test_linked_ahead_of_external_epubs(self):
        lib = (ROOT / 'scripts/library.js').read_text()
        self.assertIn(">EPUB</a>", lib)
        self.assertNotIn("opts.forEach(function(o){", lib)  # owner, December 30, 2026: no outside EPUB links on book pages
        for ed, v in M.items():
            page = (ROOT / ('work/%s/index.html' % v['work'])).read_text()
            self.assertIn('<a download href="%s">EPUB (this edition)</a>' % (v.get('url') or '/' + v['path']), page)
            self.assertIn('<a download href="%s">EPUB</a>' % (v.get('url') or '/' + v['path']), page)  # first in the ways section
        tok = hashlib.sha256((ROOT / 'data/epubs.js').read_bytes()).hexdigest()[:10]
        self.assertNotIn('data/epubs.js', (ROOT / 'index.html').read_text())  # only book pages carry it; everywhere else library.js loads it (January 2, 2027)
        self.assertIn('data/epubs.js?v=' + tok, (ROOT / 'work/orthodoxy/index.html').read_text())
        self.assertIn('"epubs.js":"' + tok + '"', (ROOT / 'data/site-copy.js').read_text())



class EditionStatus(unittest.TestCase):
    def test_status_table_is_current(self):
        import subprocess
        self.assertEqual(subprocess.run([sys.executable, str(ROOT / 'tools/edition_status.py'), '--check']).returncode, 0)


if __name__ == '__main__':
    unittest.main()
