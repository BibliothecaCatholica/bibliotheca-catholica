"""The credit mark (tools/edition_credit.py; docs/PROJECT-RULES.md rule 16): three versions, no credit where there is no
editionCredit, no hidden text, and no change to the stored texts. Source changes only: no EPUB, PDF, or upload is built here
beyond one EPUB written to a temporary directory."""
import hashlib
import html
import json
import re
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import edition_credit as EC  # noqa: E402

LIB = json.loads((ROOT / 'data/library.json').read_text())
ED = {e['id']: (w, e) for w in LIB['works'] for e in w['editions']}
JS = (ROOT / 'scripts/library.js').read_text()


def get(eid):
    w, e = ED[eid]
    return w, e, EC.credit(w, e)


class Versions(unittest.TestCase):
    def test_ours_transcribed_says_scan_and_checked(self):
        w, e, c = get('ia-onchristiandoctr00augu-cd')
        self.assertEqual(c['kind'], 'ours')
        self.assertEqual(c['para'][0], 'Bibliotheca Catholica edition. Text read from a scan of the 1873 printing (Edinburgh: T. & T. Clark), then checked and corrected by Bibliotheca Catholica.')
        self.assertEqual(c['para'][1], 'Translation by J. F. Shaw.')
        self.assertEqual(c['para'][2], 'The work is in the public domain in the United States, and we claim no copyright in it. If you share or host this edition, or even one chapter, please keep this credit with it.')
        self.assertTrue(c['cite'].startswith('Cite as: Augustine of Hippo, On Christian Doctrine'))
        self.assertTrue(c['cite'].endswith('trans. J. F. Shaw. Bibliotheca Catholica edition, 2026. https://bibliothecacatholica.com/work/' + w['id'] + '/'))
        self.assertEqual(c['line'], 'Bibliotheca Catholica edition · bibliothecacatholica.com/work/' + w['id'] + '/')

    def test_checked_against_says_only_what_the_credit_says(self):
        for eid in ('pg-1653-r2', 'pg-45304-45305-r2', 'ebible-dra-wisdom', 'se-incredulity-father-brown'):
            w, e, c = get(eid)
            self.assertEqual(c['para'][0], e['editionCredit'] + '.', eid)
            self.assertNotIn('scan', c['para'][0].replace('Internet Archive scan', ''), eid)  # no "read from a scan" claim
            self.assertNotIn('Text read from', ' '.join(c['para']), eid)
            self.assertNotIn('corrected by', ' '.join(c['para']), eid)

    def test_only_transcribed_editions_claim_a_scan(self):
        for eid, (w, e) in ED.items():
            c = EC.credit(w, e)
            if c and 'Text read from' in ' '.join(c['para'] + c['top']):
                self.assertTrue(e['editionCredit'].startswith('Bibliotheca Catholica edition, transcribed from'), eid)

    def test_gutenberg(self):
        w, e, c = get('pg-3296')
        self.assertEqual(c['kind'], 'gutenberg')
        self.assertEqual(c['para'][0], 'Prepared by Bibliotheca Catholica from Project Gutenberg eBook #3296 (transcribed by Robert S. Munday) and checked against the 1838 printing (Oxford; London: John Henry Parker; J. G. and F. Rivington). Our work: checking against the printing.')
        self.assertEqual(c['para'][-1], 'Public domain in the United States. The Project Gutenberg license and notices stay with this text. If you share or host it, or one chapter, please keep these credits with it.')
        self.assertEqual(c['line'], 'Prepared by Bibliotheca Catholica from Project Gutenberg #3296 · bibliothecacatholica.com/work/confessions/')
        self.assertIn('Prepared by Bibliotheca Catholica from Project Gutenberg #3296.', c['cite'])
        self.assertIn('Robert S. Munday', ' '.join(c['top']))
        self.assertIn('license below stays with this text', ' '.join(c['top']))

    def test_translation(self):
        w, e, c = get('cc-pl24-1845-isaiah-prologue-en')
        self.assertEqual(c['kind'], 'translation')
        self.assertEqual(c['para'][0], 'Translation: Bibliotheca Catholica, machine-assisted draft, not human-reviewed. Check against the original.')
        self.assertEqual(c['para'][1], e['editionCredit'] + '.')
        self.assertEqual(c['para'][2], 'This translation is licensed CC BY 4.0: please credit Bibliotheca Catholica, link to this edition, and say if you changed it. The Latin original is in the public domain in the United States.')
        self.assertEqual(c['line'], 'Translation by Bibliotheca Catholica, machine-assisted draft, not human-reviewed · CC BY 4.0 · bibliothecacatholica.com/work/jerome-isaiah-prologue/')
        for eid, (w, e) in ED.items():  # the actual source language, whatever it is
            if e.get('translation'):
                lang = ED[e['translation']['of']][1]['language']
                self.assertIn('The %s original is in the public domain' % lang, EC.credit(w, e)['para'][2], eid)
        self.assertIn('The French original', EC.credit(*ED['ia-lavieintellectue00sert-ne-r3-en'][:2])['para'][2])

    def test_no_editioncredit_gives_nothing(self):
        w, e = ED['ccel-npnf102-doctrine']
        self.assertFalse(e.get('editionCredit'))
        self.assertIsNone(EC.credit(w, e))
        self.assertIsNone(EC.kind(e))
        self.assertEqual(EC.reuse_sentence(e), '')
        self.assertIsNone(EC.credited_text(w, e, (ROOT / e['text']).read_bytes()))
        self.assertIsNone(EC.archive_record(w, e, b'x'))
        self.assertEqual(EC.jsonld(w, e), {})
        self.assertNotIn('printing', json.dumps({k: v for k, v in e.items() if k in ('credit',)}))

    def test_every_credited_edition(self):
        n = 0
        for eid, (w, e) in ED.items():
            c = EC.credit(w, e)
            self.assertEqual(bool(e.get('editionCredit')), c is not None, eid)
            if not c:
                continue
            n += 1
            blob = '\n'.join(c['para'] + [c['cite'], c['line'], c['footer']] + c['top'] + c['bottom'] + [c['credit_text']])
            self.assertNotRegex(blob, '[\u2013\u2014]', eid)  # AGENTS rule 5: no em or en dashes in our copy
            self.assertIn('/work/' + w['id'] + '/', c['line'], eid)
            self.assertIn(EC.work_url(w['id']), c['cite'], eid)
            self.assertTrue(c['para'][0].strip(), eid)
        self.assertGreater(n, 200)

    def test_no_hidden_text(self):
        for eid, (w, e) in ED.items():
            c = EC.credit(w, e)
            if not c:
                continue
            blob = html.unescape(' '.join(c['para'] + [c['cite'], c['line'], c['footer']] + c['top'] + c['bottom']))
            self.assertFalse([ch for ch in blob if unicodedata.category(ch) in ('Cf', 'Co', 'Cc') and ch not in '\n'], eid)
        # the EPUB and PDF styles show the line; only the PDF hides it, because the footer carries it there
        epub = (ROOT / 'tools/build_epub.py').read_text()
        self.assertNotRegex(re.search(r'\.edition-line\{[^}]*\}', epub).group(0), 'display:none|font-size:0|color:transparent')
        pdf = (ROOT / 'tools/build_pdf.py').read_text()
        self.assertIn('.edition-line{display:none}', pdf)
        self.assertIn('credit', (ROOT / 'tools/render_pdf.js').read_text())


class PlainText(unittest.TestCase):
    def test_credited_copy_holds_the_stored_text_byte_for_byte(self):
        for eid in ('ia-onchristiandoctr00augu-cd', 'pg-3296', 'cc-pl24-1845-isaiah-prologue-en', 'pg-1653-r2'):
            w, e = ED[eid]
            raw = (ROOT / e['text']).read_bytes()
            out = EC.credited_text(w, e, raw)
            self.assertIn(b'\n' + EC.RULE.encode() + b'\n' + raw, out, eid)
            top, _, rest = out.partition(EC.RULE.encode() + b'\n')
            self.assertIn(b'bibliothecacatholica.com/work/' + w['id'].encode() + b'/', top)
            self.assertIn(b'bibliothecacatholica.com/work/' + w['id'].encode() + b'/', rest[len(raw):])  # and again at the bottom
            self.assertTrue(out.startswith(b'Bibliotheca') or out.startswith(b'Prepared') or out.startswith(b'Translation'), eid)

    def test_stored_texts_are_unchanged(self):
        for eid, (w, e) in ED.items():
            if e.get('text'):
                self.assertEqual(hashlib.sha256((ROOT / e['text']).read_bytes()).hexdigest(), e['sha256'], eid)

    def test_dist_gets_the_credited_copies_and_data_texts_stays(self):
        import assemble_dist
        before = hashlib.sha256((ROOT / 'data/texts/pg-3296.txt').read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as d:
            n = assemble_dist.write_credited_texts(Path(d))
            self.assertGreater(n, 200)
            self.assertTrue((Path(d) / 'downloads/credited/pg-3296.txt').exists())
            self.assertFalse((Path(d) / 'downloads/credited/ccel-npnf102-doctrine.txt').exists())  # no credit, no credited copy
            self.assertFalse((Path(d) / 'data').exists())
        self.assertEqual(hashlib.sha256((ROOT / 'data/texts/pg-3296.txt').read_bytes()).hexdigest(), before)

    def test_download_links_point_to_the_credited_copy(self):
        self.assertIn("function creditedTxt(e){return e.editionCredit&&e.text?'/downloads/credited/'+e.id+'.txt':e.text}", JS)
        self.assertEqual(JS.count('creditedTxt('), 4)  # function, reader "Download TXT", work page "Plain text" (two)
        bs = (ROOT / 'tools/build_static.py').read_text()
        self.assertIn("txt_download(e)", bs)
        self.assertEqual(EC.credited_path({'id': 'pg-3296'}), 'downloads/credited/pg-3296.txt')


class Mirrors(unittest.TestCase):
    def test_reading_page_sentence_matches_the_script(self):
        self.assertIn("REUSE_OURS='" + EC.KEEP_OURS + "'", JS)
        self.assertIn("REUSE_PG='" + EC.KEEP_PG + "'", JS)
        self.assertIn("CC_BY='" + EC.CC_BY + "'", JS)
        import credits_page
        for eid in ('pg-3296', 'ia-onchristiandoctr00augu-cd', 'cc-pl24-1845-isaiah-prologue-en', 'pg-1653-r2'):
            w, e = ED[eid]
            self.assertIn(html.escape(EC.reuse_sentence(e)), credits_page.colophon(e), eid)
        self.assertNotIn('please keep', credits_page.colophon(ED['ccel-npnf102-doctrine'][1]))

    def test_jsonld_only_for_credited_editions(self):
        w, e = ED['cc-pl24-1845-isaiah-prologue-en']
        j = EC.jsonld(w, e)
        self.assertEqual(j['publisher'], {'@id': 'https://bibliothecacatholica.com/#organization'})
        self.assertEqual(j['translator'], j['publisher'])
        self.assertEqual(j['isBasedOn']['inLanguage'], 'Latin')
        w, e = ED['pg-3296']
        self.assertEqual(EC.jsonld(w, e)['isBasedOn']['url'], 'https://www.gutenberg.org/ebooks/3296')
        self.assertTrue(EC.jsonld(w, e)['creditText'])

    def test_archive_record(self):
        w, e = ED['pg-3296']
        r = EC.archive_record(w, e, (ROOT / e['text']).read_bytes())
        self.assertEqual(r['kind'], 'gutenberg')
        self.assertIn('not a license term', r['request'])


class EpubWiring(unittest.TestCase):
    def test_epub_has_the_line_the_front_page_and_the_colophon_and_still_passes_its_text_check(self):
        import zipfile
        import build_epub
        with tempfile.TemporaryDirectory() as d:
            r = build_epub.build('confessions', 'pg-3296', Path(d))  # raises if the text check fails
            z = zipfile.ZipFile(r['file'])
            names = z.namelist()
            self.assertIn('OEBPS/about.xhtml', names)
            about = z.read('OEBPS/about.xhtml').decode()
            self.assertIn('Prepared by Bibliotheca Catholica from Project Gutenberg eBook #3296', about)
            self.assertNotIn('<p', about)  # our words are never a <p> of the book
            ch = z.read('OEBPS/ch01.xhtml').decode()
            self.assertTrue(ch.rstrip().endswith('<div class="edition-line">Prepared by Bibliotheca Catholica from Project Gutenberg #3296 · bibliothecacatholica.com/work/confessions/</div></section></body></html>'))
            self.assertIn('Cite as:', z.read('OEBPS/colophon.xhtml').decode())


if __name__ == '__main__':
    unittest.main()
