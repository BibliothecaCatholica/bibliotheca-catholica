"""Display-only book typography (December 20, 2026): kinds from the file's own marks, a class and never a character."""
import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import auto_layout as AL  # noqa: E402
from reader_formatting import reading_block, with_auto_layout, with_structure  # noqa: E402


class BlockKind(unittest.TestCase):
    def kind(self, raw):
        return AL.block_kind(raw.strip(), raw.strip('\n'))

    def test_kinds_come_from_the_files_own_marks(self):
        self.assertEqual(self.kind('*       *       *       *       *'), 'break')
        self.assertEqual(self.kind('*'), '')
        self.assertEqual(self.kind('[Note: * Sap. xvi. 25.]'), 'note')
        self.assertEqual(self.kind('[Footnote 1: M. Rio is more poetical.]'), 'note')
        self.assertEqual(self.kind('[196] _Aeneid_, i. 279.'), 'note')
        self.assertEqual(self.kind('* Ch. viii.'), 'note')
        self.assertEqual(self.kind('[Note: ' + 'x ' * 800 + ']'), '')  # too long to be trusted as a note
        self.assertEqual(self.kind('TREATS OF THE INSECURITY OF LIFE IN THIS EXILE, HOWEVER'), 'caps')
        self.assertEqual(self.kind('ELAINE                                    21'), '')  # aligned columns stay as they are
        self.assertEqual(self.kind('*** START OF THE HOSTED TEXT: JUDITH ***'), '')
        self.assertEqual(self.kind('The emotion of friendship is amongst the most mighty. ' * 4), 'para')
        self.assertEqual(self.kind('7. St. Teresa s contrition. ' * 8), '')  # a numbered paragraph takes no drop cap
        self.assertEqual(self.kind('I. As for those who, by the mercy of God. ' * 6), '')
        self.assertEqual(self.kind('A short line.'), '')

    def test_set_in_prose_reflows_and_set_in_verse_stays(self):
        prose = '\n'.join('    ' + 'word ' * 12 + 'end' for _ in range(4))
        self.assertEqual(AL.decide(prose, 70), 'reflow')
        self.assertTrue(AL.set_in(prose))
        verse = '    In a dark night, with anxious love inflamed,\n    O happy lot!\n    Forth unobserved I went,'
        self.assertEqual(AL.decide(verse, 70), 'indented line')
        capital_led = '\n'.join('    Word ' + 'word ' * 11 + 'end' for _ in range(4))
        self.assertEqual(AL.decide(capital_led, 70), 'indented line')

    def test_every_block_keeps_every_character_and_roles_win(self):
        lib = json.loads((ROOT / 'data/library.json').read_text())
        seen = set()
        for ed in ('ia-interiorcastleor00tere', 'pg-45304-45305-r2', 'pg-22295-r2'):
            e = next(x for w in lib['works'] for x in w['editions'] if x['id'] == ed)
            e = with_auto_layout(with_structure(e))
            kinds = e['autoLayout'].get('kinds', {})
            B = [b.strip() for b in re.split(r'\n\s*\n', (ROOT / e['text']).read_text(encoding='utf-8-sig').replace('\r', '')) if b.strip()]
            for k, rs in kinds.items():
                for lo, hi in rs:
                    for i in range(lo, min(hi, lo + 40) + 1):
                        html = reading_block(e, B[i], i)
                        text = re.sub(r'<[^>]+>', '', html)
                        for a, b in (('&amp;', '&'), ('&lt;', '<'), ('&gt;', '>'), ('&quot;', '"'), ('&#x27;', "'")):
                            text = text.replace(a, b)
                        self.assertEqual(text, B[i], (ed, i))
                        head = html.split('>', 1)[0]
                        named = re.search(r'reading-(title|byline|heading|chapter|contents|verse)\b', head)
                        self.assertEqual('reading-' + k in head, not named, (ed, i, head))
                        seen.add(k)
        self.assertEqual(seen, {'break', 'caps', 'note', 'para', 'quote'})

    def test_browser_renderer_and_styles_carry_the_kinds(self):
        js = (ROOT / 'scripts/library.js').read_text()
        self.assertIn("kind?'reading-'+kind:''", js)
        css = (ROOT / 'styles.css').read_text()
        for k in ('caps', 'break', 'note', 'quote', 'para'):
            self.assertIn('p.reading-' + k, css)
        self.assertNotIn('\np{white-space:pre-wrap', css)


if __name__ == '__main__':
    unittest.main()
