"""transcribe_scan: edition language, long s and early-modern lookups, Neo-Latin forms, and skipping clean leaves for Unlimited-OCR-2.

No OCR engine runs: lines, word lists and a stub client only. Lookup only: nothing here changes the diplomatic text."""
import sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import read_languages as R  # noqa: E402
import transcribe_scan as T  # noqa: E402

WORDS = ('the those some self said must such fame same esse faith it is that which have their own ills and mind of a to in '
         'was by he this not with for as on at or be are').split()
V = {w: 99 for w in WORDS}
V.update({'must': 500, 'said': 500, 'such': 500, 'some': 900, 'those': 900, 'self': 400, 'felt': 400})


def line(top, y, text, x=186, x2=2080):
    return {'x': x, 'x2': x2, 'top': top, 'y': y, 'h': y - top, 'text': text}


class Fresh(unittest.TestCase):
    def setUp(self):
        T.ORTHO.update(fs=False, uvij=False)
        T._RIL_CACHE.clear()
        self.lw, self.lc = dict(T.LANG_WORDS), dict(T.LANG_CHECK)

    def tearDown(self):
        T.ORTHO.update(fs=False, uvij=False)
        T._RIL_CACHE.clear()
        T.LANG_WORDS.clear(); T.LANG_WORDS.update(self.lw)
        T.LANG_CHECK.clear(); T.LANG_CHECK.update(self.lc)


class EditionLanguage(Fresh):
    FRENCH = "or an effet que la volonté et la pensée may must than these those it is".split()

    def test_the_spec_key_and_the_ne_default(self):
        self.assertEqual(R.allowed_languages({'language': 'fr'}), (['fr'], 'spec'))
        self.assertEqual(R.allowed_languages({'language': ['fr', 'la']}), (['fr', 'la'], 'spec'))
        self.assertEqual(R.allowed_languages({'language': 'lat'}), (['la'], 'spec'))
        self.assertEqual(R.allowed_languages({'edition': 'ia-x-ne', 'secondOcr': {'langs': 'fra+lat+eng'}}), (['fr', 'la'], 'secondOcr.langs'))
        self.assertEqual(R.allowed_languages({'edition': 'ia-x', 'secondOcr': {'langs': 'fra+lat'}}), (None, None))  # not a -ne edition: unchanged
        self.assertEqual(R.allowed_languages({'edition': 'ia-x-ne', 'secondOcr': {'langs': 'eng'}}), (['en'], 'secondOcr.langs'))
        with self.assertRaises(AssertionError):
            R.allowed_languages({'language': 'xx'})

    def test_without_the_key_the_guess_is_what_it_was(self):
        old = R.assign(self.FRENCH)
        self.assertEqual(R.assign(self.FRENCH, allowed=None), old)
        self.assertIn('en', old)  # the English stopwords of a French line tag it English

    def test_with_it_a_passage_is_never_english(self):
        self.assertEqual(set(R.assign(self.FRENCH, allowed=['fr'])), {'fr'})
        mixed = R.assign('et est non quod qui quae quam cum ad ut sed sunt esse ab ex per la volonté et la pensée'.split(), allowed=['fr', 'la'])
        self.assertEqual(set(mixed), {'fr', 'la'})
        self.assertEqual(R.assign('the of and to that is was for with'.split(), allowed=['fr', 'en']).count('en'), 9)  # English only when listed

    def test_choose_lines_reads_the_editions_own_word_list(self):
        T.LANG_WORDS['fr'] = {'volonté', 'la', 'pensée'}
        arch, tess = [line(100, 150, 'la volontc pensée')], [line(100, 150, 'la volonté pensée')]
        self.assertEqual(T.choose_lines(arch, tess, V)[1], {'archive.org': 1})  # English vocabulary only: a tie, the archive stays
        out, counts = T.choose_lines(arch, tess, V, langs=['fr'])
        self.assertEqual((out[0]['text'], dict(counts)), ('la volonté pensée', {'tesseract': 1}))
        self.assertEqual(T.unread('la volonté pensée', V, langs=['fr']), 0)
        self.assertEqual(T.unread('la volonté pensée', V), 3)  # the old call is unchanged

    def test_the_record_names_the_language_and_where_it_came_from(self):
        info = {'language': {'allowed': ['fr'], 'source': 'spec'}, 'orthography': None}
        rg = T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 0}, 100, 5, info)
        self.assertEqual(rg['language'], {'allowed': ['fr'], 'source': 'spec'})
        self.assertNotIn('orthography', T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 0}, 100, 5, {}))


class LongSAndFS(Fresh):
    def test_the_long_s_looks_up_as_s_and_the_text_keeps_it(self):
        self.assertTrue(T.known('thoſe', V))
        self.assertEqual(T.repair('thoſe', V), ('thoſe', None))
        self.assertEqual(T.fold_word('Deſcartes'), 'descartes')

    def test_f_for_s_is_repaired_only_in_an_early_modern_edition(self):
        for tok in ('thofe', 'fome', 'muft'):
            self.assertEqual(T.repair(tok, V)[1], 'unknown')
        T.set_orthography({'year': 1692})
        self.assertEqual(T.repair('thofe,', V), ('those,', ('thofe', 'those')))
        self.assertEqual(T.repair('felf', V)[0], 'self')  # not "felt": f for s is the book's confusion
        self.assertEqual(T.repair('muft', V)[0], 'must')
        for real in ('fame', 'same', 'faith'):
            self.assertEqual(T.repair(real, V)[1], None, real)  # known words are never touched
        T.set_orthography({'year': 1850})
        self.assertEqual(T.repair('thofe', V)[1], 'unknown')
        T.set_orthography({'year': 1692, 'orthography': False})
        self.assertEqual(T.repair('thofe', V)[1], 'unknown')

    def test_two_readings_of_a_line_tie_and_the_engine_with_fewer_repairs_wins(self):
        arch, tess = [line(100, 150, 'thofe fome muft')], [line(100, 150, 'thoſe ſome muſt')]
        self.assertEqual(T.choose_lines(arch, tess, V)[0][0]['text'], 'thoſe ſome muſt')  # unread 3 against 0 (long s folded)
        T.set_orthography({'year': 1692})
        out, counts = T.choose_lines(arch, tess, V)
        self.assertEqual((out[0]['text'], dict(counts)), ('thoſe ſome muſt', {'tesseract': 1}))
        T.set_orthography({'year': 1692})
        self.assertFalse(T._better('thofe', 'thoſe', V, frozenset(), None))  # never the reverse

    def test_latin_f_for_s_through_the_latin_list(self):
        T.LANG_WORDS['la'] = {'nisi', 'sunt', 'prorsus', 'esse'}
        T.set_orthography({'year': 1659})
        for tok, want in (('nifi', 'nisi'), ('funt', 'sunt'), ('prorfus', 'prorsus'), ('effe', 'esse')):
            self.assertEqual(T.repair(tok, V, ['la'])[0], want)
        self.assertEqual(T.repair('nifi', V)[1], 'unknown')  # an English-only edition has no Latin to land on


class NeoLatinAndPeriodSpelling(Fresh):
    def test_neo_latin_forms(self):
        T.LANG_WORDS['la'] = {'quam', 'vero', 'tantum', 'populus', 'aetas', 'rosa', 'qui', 'homines'}
        for w in ('quàm', 'verò', 'tantùm', 'rosâ', 'populusque', 'Ætas', 'ætas', 'populusve', 'hominesne'):
            self.assertTrue(T.read_in_language(w, 'la'), w)
        for w in ('xyzque', 'quem', 'que'):
            self.assertFalse(T.read_in_language(w, 'la'), w)
        T.LANG_WORDS['fr'] = {'le'}
        self.assertFalse(T.read_in_language('quàm', 'fr'))  # the Latin forms are not looked through for French

    def test_ij_and_the_period_u_v_i_j(self):
        T.LANG_WORDS['la'] = {'filii', 'vivo'}
        self.assertTrue(T.read_in_language('filij', 'la'))
        T.LANG_WORDS['fr'] = {'un', 'une', 'avec', 'je', 'jamais', 'vivre'}
        for w in ('vn', 'auec', 'ie', 'iamais', "d'vn"):
            self.assertFalse(T.read_in_language(w, 'fr'), w)  # an edition printed after 1800 is not given the variants
        T.set_orthography({'year': 1625})
        for w in ('vn', 'vne', 'auec', 'ie', 'iamais', "d'vn", "d’vn", 'uiure'):
            self.assertTrue(T.read_in_language(w, 'fr'), w)
        self.assertFalse(T.read_in_language('xyz', 'fr'))

    def test_hunspell_latin_is_looked_for_in_the_usual_folders(self):
        self.assertEqual(T.HUNSPELL['la'], ('la/la', 'la_LA/la_LA', 'la_LA/la'))
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'la_LA').mkdir()
            (Path(d) / 'la_LA' / 'la_LA.dic').write_text('0\n')
            with mock.patch.dict('sys.modules', {'spylls': mock.Mock(), 'spylls.hunspell': mock.Mock()}):
                self.assertEqual(T.load_hunspell(d), ['la'])
        self.assertIn('la', T.LANG_CHECK)


DJVU_LEAF = ('<OBJECT usemap="scan_{n:04d}.djvu" width="2000" height="3000"><HIDDENTEXT><PAGECOLUMN><REGION><PARAGRAPH>{lines}'
             '</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT>')
LN = '<LINE>{words}</LINE>'


def leaf_xml(n, rows):
    lines = ''
    for r, text in enumerate(rows):
        ws = ''.join(f'<WORD coords="{200 + 220 * i},{990 + 200 * r},{400 + 220 * i},{900 + 200 * r}">{w}</WORD>' for i, w in enumerate(text.split()))
        lines += LN.format(words=ws)
    return DJVU_LEAF.format(n=n, lines=lines)


class FakeClient:
    seen = []

    def raw_for_images(self, images):
        FakeClient.seen.append(Path(images[0]).name)
        return '<PAGE><BLOCK>text[100,300,900,460]<FORK>the ills which have their own'


class DirtyOnly(unittest.TestCase):
    V = {w: 99 for w in 'the ills which have their own mind'.split()}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        c = Path(self.tmp.name)
        leaves = ['the ills which\nhave their own', 'the ills which\nhave their own', 'the ills hawe\nhave their own', 'the']
        (c / 'scan_djvu.xml').write_text('<?xml version="1.0"?><DjVuXML><BODY>' + ''.join(leaf_xml(i + 1, t.split('\n')) for i, t in enumerate(leaves)) + '</BODY></DjVuXML>')
        (c / 'scan.meta.json').write_text('{}')
        (c / 'scan.where.json').write_text('{"server": "example.invalid", "dir": "/x"}')
        (c / 'img' / 'scan').mkdir(parents=True)
        for i in range(1, 5):
            (c / 'img' / 'scan' / f'{i:04d}-s1.jpg').write_bytes(b'\xff\xd8fake')
        FakeClient.seen = []

    def tearDown(self):
        self.tmp.cleanup()

    def run_build(self, dirty, **spec):
        e = {'edition': 'ia-scan', 'ia': 'scan', 'firstLeaf': 0, 'lastLeaf': 3, **spec}
        with mock.patch('ocr.unlimited.client.UnlimitedOCRClient', return_value=FakeClient()):
            return T.build(e, self.tmp.name, self.V, 'http://127.0.0.1:1', dirty_only=dirty)

    def test_default_sends_every_leaf(self):
        out = self.run_build(False)
        self.assertEqual(len(FakeClient.seen), 4)
        self.assertNotIn('dirtyOnly', out[7]['thirdOcr'])

    def test_only_unread_or_short_leaves_go_to_the_graphics_card(self):
        out = self.run_build(True)
        self.assertEqual(sorted(FakeClient.seen), ['0003-s1.jpg', '0004-s1.jpg'])  # leaf 2 has "hawe"; leaf 3 is a fifth of the median
        t = out[7]['thirdOcr']
        self.assertEqual({k: t[k] for k in ('dirtyOnly', 'pagesSentToOcr2', 'pagesSkippedClean', 'pagesSkippedBlank', 'medianLeafWords')},
                         {'dirtyOnly': True, 'pagesSentToOcr2': 2, 'pagesSkippedClean': 2, 'pagesSkippedBlank': 0, 'medianLeafWords': 6})
        self.assertEqual(t['completeness']['ocr2Words'], 6 + 6 + 6 + 6)  # skipped leaves count their own words (6 each); the two sent count OCR-2's (6 each)
        rg = T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 3}, out[3], out[4], out[7])
        self.assertEqual(rg['thirdOcr']['pagesSkippedClean'], 2)

    def test_a_blank_leaf_is_skipped(self):
        self.run_build(True, blankLeaves=[0])
        self.assertEqual(sorted(FakeClient.seen), ['0003-s1.jpg', '0004-s1.jpg'])  # leaf 1 is clean, leaf 0 blank

    def test_keep_ocr2_only_turns_the_gate_off(self):
        out = self.run_build(True, keepOcr2Only=True)
        self.assertEqual(len(FakeClient.seen), 4)
        self.assertNotIn('dirtyOnly', out[7]['thirdOcr'])


if __name__ == '__main__':
    unittest.main()
