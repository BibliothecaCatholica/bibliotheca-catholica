"""Display-only book typography (December 20, 2026): kinds from the file's own marks, a class and never a character."""
import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import auto_layout as AL  # noqa: E402
from reader_formatting import reading_block, typo_marks, with_auto_layout, with_structure  # noqa: E402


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
        self.assertEqual(seen, {'argument', 'break', 'caps', 'note', 'para', 'quote', 'summary'})

    def test_browser_renderer_and_styles_carry_the_kinds(self):
        js = (ROOT / 'scripts/library.js').read_text()
        self.assertIn("kind?'reading-'+kind:''", js)
        css = (ROOT / 'styles.css').read_text()
        for k in ('caps', 'break', 'note', 'quote', 'para'):
            self.assertIn('p.reading-' + k, css)
        self.assertNotIn('\np{white-space:pre-wrap', css)


class DisplayMarks(unittest.TestCase):
    """Curly quotation marks and dashes on screen only: the file's characters stay in the page."""
    def shown(self, t):
        m, out, at = typo_marks(t), '', 0
        for k in sorted(m):
            out += t[at:k] + m[k][1]
            at = k + m[k][0]
        return out + t[at:]

    def test_certain_marks_turn_and_doubtful_ones_stay(self):
        for a, b in (
            ('"Come," he said--"at once."', '\u201cCome,\u201d he said\u2014\u201cat once.\u201d'),
            ("the king's orders, the saints' days", 'the king\u2019s orders, the saints\u2019 days'),
            ('"\'Come,\' he said."', '\u201c\u2018Come,\u2019 he said.\u201d'),
            ("'Tis the '98 rising", '\u2019Tis the \u201998 rising'),
            ('"_Voluntas_" is will', '\u201c_Voluntas_\u201d is will'),
            ('speech. " No man is', 'speech. " No man is'),           # a mark with a space on both sides is doubtful
            ("Jonathan '' Thy love", "Jonathan '' Thy love"),         # two apostrophes for a mark the scan lost
            ('pages 12--14, and a rule ----', 'pages 12--14, and a rule ----'),
            ('well-known', 'well-known'),
        ):
            self.assertEqual(self.shown(a), b, a)

    def test_page_keeps_the_files_characters_and_both_renderers_agree(self):
        import subprocess
        lib = json.loads((ROOT / 'data/library.json').read_text())
        e = with_auto_layout(next(x for w in lib['works'] for x in w['editions'] if x['id'] == 'pg-7403-r2'))
        B = [b.strip() for b in re.split(r'\n\s*\n', (ROOT / e['text']).read_text(encoding='utf-8-sig').replace('\r', '')) if b.strip()]
        lo, hi = e['autoLayout']['body']
        blocks = B[lo:lo + 400]
        html = [reading_block(e, b, lo + i) for i, b in enumerate(blocks)]
        self.assertIn('<span class="tq" data-t="\u201c"><span class="tqs">&quot;</span></span>', ''.join(html))
        for h, b in zip(html, blocks):
            text = re.sub(r'<[^>]+>', '', h)
            for x, y in (('&lt;', '<'), ('&gt;', '>'), ('&quot;', '"'), ('&#x27;', "'"), ('&amp;', '&')):
                text = text.replace(x, y)
            self.assertEqual(text, b)
        js = """
const fs=require('fs'),vm=require('vm');const s=fs.readFileSync('scripts/library.js','utf8');
const a=s.indexOf('function typoMarks('),z=s.indexOf('window.BCReadingBlock=',a);const c={};
vm.runInNewContext(s.slice(a,z)+';this.tm=typoMarks;',c);
const B=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(B.map(t=>{const m=c.tm(t);return Object.keys(m).map(Number).sort((x,y)=>x-y).map(k=>[k,m[k][0],m[k][1]])})));
"""
        out = subprocess.run(['node', '-e', js], cwd=ROOT, input=json.dumps(blocks), text=True, capture_output=True, check=True)
        py = [[[k, m[k][0], m[k][1]] for k in sorted(m)] for m in map(typo_marks, blocks)]
        self.assertEqual(json.loads(out.stdout), py)

    def test_paragraph_numbers_and_note_calls(self):
        t = '2. We are to keep in mind that a soul, when seriously converted to the service of God,* is nursed.[12] So it is.'
        m = typo_marks(t)
        self.assertEqual(m[0], (2, '', 'n'))
        self.assertEqual(m[t.index('*')], (1, '', 's'))
        self.assertEqual(m[t.index('[12]')], (4, '', 's'))
        self.assertNotIn(0, typo_marks('2. Short.'))                      # a short numbered line is left alone
        self.assertEqual(typo_marks('*       *       *'), {})              # a break is not a note call
        self.assertEqual(typo_marks('[12] _Boll._, p. 669, and more of the note to fill the line out.'), {})
        from reader_formatting import _tesc
        self.assertEqual(_tesc(t, 0, 5, m), '<span class="pn">2.</span> We')

    def test_original_view_shows_the_file(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.tq::before{content:attr(data-t)}', css)
        self.assertIn('.reading-text.orig-breaks .tq::before{content:none}', css)


if __name__ == '__main__':
    unittest.main()


class EpubDisplayLayer(unittest.TestCase):
    """The EPUB takes the reader's display layer by default since the batched rebuild of December 20, 2026; BC_EPUB_DISPLAY=0
    turns it off. On, it is byte-identical to the published file."""
    def build(self, flag, ed='ia-friendshipofchri00bens-nb-r2'):
        import os, subprocess, tempfile
        code = ("import sys,json,tempfile,zipfile,re;sys.path.insert(0,'tools');import build_epub as B;from pathlib import Path;"
                "M=json.load(open('data/epubs.json'))['epubs'];ed=%r;d=Path(tempfile.mkdtemp());r=B.build(M[ed]['work'],ed,d);"
                "z=zipfile.ZipFile(d/(M[ed]['work']+'-'+ed+'.epub'));x=''.join(z.read(n).decode() for n in z.namelist() if n.endswith('.xhtml'));"
                "print(json.dumps([r['sha256']==M[ed]['sha256'],'reading-caps' in x,'class=\"tq\"' in x,'\\u201c' in x]))") % ed
        out = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env=dict(os.environ, BC_EPUB_DISPLAY=flag), text=True, capture_output=True, check=True)
        return json.loads(out.stdout.strip().splitlines()[-1])

    def test_on_by_default_and_off_when_asked(self):
        same, caps, tq, curly = self.build('1')
        self.assertTrue(same)
        self.assertTrue(caps)
        self.assertFalse(tq)  # glyphs are written straight into the text, not drawn by CSS
        same, caps, tq, curly = self.build('0')
        self.assertFalse(same)
        self.assertFalse(caps or tq)
