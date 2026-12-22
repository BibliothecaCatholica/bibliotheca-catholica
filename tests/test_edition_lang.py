"""Language of hosted texts: a non-English original carries its own BCP-47 lang in the reader, the chapter pages, the
EPUB and PDF builds, and the Study search index (Pagefind), so screen readers, hyphenation and stemming use the right language."""
import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import lang_codes as LC  # noqa: E402
import build_epub as BE  # noqa: E402


class EditionLang(unittest.TestCase):
    def test_codes(self):
        self.assertEqual(LC.lang_code({'language': 'Latin'}), 'la')
        self.assertEqual(LC.lang_code({'language': 'Spanish'}), 'es')
        self.assertEqual(LC.lang_code({}), 'en')
        self.assertIsNone(LC.lang_code({'language': 'Klingon'}))
        self.assertEqual(LC.lang_attr({'language': 'French'}), ' lang="fr"')
        self.assertEqual(LC.lang_attr({'language': 'English'}), '')
        self.assertEqual(LC.lang_attr({'language': 'Klingon'}), '')
        for c in LC.LANG_CODES.values():
            self.assertRegex(c, r'^[a-z]{2}$')

    def test_every_hosted_language_is_mapped(self):
        lib = json.loads((ROOT / 'data/library.json').read_text())
        langs = {e.get('language') or 'English' for w in lib['works'] for e in w['editions'] if e.get('text')}
        self.assertFalse(langs - set(LC.LANG_CODES), 'add the code in tools/lang_codes.py and scripts/library.js')

    def test_reader_map_matches(self):
        js = (ROOT / 'scripts/library.js').read_text()
        m = re.search(r'var LANG_CODES=\{([^}]*)\}', js)
        got = dict(re.findall(r"(\w+):'([a-z]+)'", m.group(1)))
        self.assertEqual(got, LC.LANG_CODES)
        self.assertIn("id=\"reading-text\"'+langAttr(e)+'", js)
        # the original's column is in its own language, and so is each extra layer's
        self.assertIn("lang:PAR.latin.lang||'la'", js)
        self.assertIn("lang:m.lang||'und'", js)
        self.assertIn("p.lang=L.lang", js)

    def test_static_chapter_pages_and_css(self):
        self.assertIn('+lang_attr(e)+cite_attrs(w,e,d,x)', (ROOT / 'tools/build_static.py').read_text())
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.reading-text[lang] p:is(.reading-prose,.reading-para){hyphens:auto', css)

    def test_epub_language(self):
        BE.LANG = 'la'
        doc = BE.xhtml('T', '<p>x</p>')
        self.assertIn('lang="la" xml:lang="la"', doc)
        BE.LANG = 'en'
        self.assertIn('lang="en" xml:lang="en"', BE.xhtml('T', '<p>x</p>'))
        src = (ROOT / 'tools/build_epub.py').read_text()
        self.assertIn("<dc:language>' + LANG + '</dc:language>", src)
        self.assertNotIn('<dc:language>en</dc:language>', src)

    def test_study_index_language(self):
        py = (ROOT / 'tools/build_study.py').read_text()
        self.assertIn("lang_code(e) or 'en'", py)
        mjs = (ROOT / 'tools/build_study.mjs').read_text()
        self.assertIn('forceLanguage: code', mjs)
        self.assertNotIn("forceLanguage: 'en'", mjs)
        self.assertIn('mergeIndex:pfLangs', (ROOT / 'assets/study/study.js').read_text())


if __name__ == '__main__':
    unittest.main()
