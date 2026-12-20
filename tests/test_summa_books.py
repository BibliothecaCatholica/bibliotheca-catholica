"""The Summa as five books (December 20, 2026): each part's structure comes from the Summa index, and each part is one EPUB
whose contents list nests treatises, questions and articles."""
import json, re, sys, unittest, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_summa as BS  # noqa: E402
import structure_text as ST  # noqa: E402

SUMMA = {p['edition']: p for p in json.loads((ROOT / 'data/summa.json').read_text())['parts']}
EPUBS = json.loads((ROOT / 'data/epubs.json').read_text())['epubs']


class SummaBooks(unittest.TestCase):
    def test_structure_follows_the_index(self):
        for slug, token, name, latin, ed, na, count in BS.PARTS:
            S = json.loads((ROOT / ST.EDITIONS[(BS.WORK, ed)]['out']).read_text())
            B = ST.txt_blocks(S['txt']['file'])
            P = SUMMA[ed]
            self.assertTrue(S['gate']['passed'])
            self.assertEqual((S['part'], S['title']), (name, 'Summa Theologiae: ' + name))
            self.assertEqual([c['num'] for c in S['chapters']], ['Question %d' % n for n in range(1, count + 1)])
            self.assertEqual(sum(len(c.get('anchors', [])) for c in S['chapters']) + sum(1 for q in P['questions'] for a in q['articles'] if a.get('untitled')),
                             BS.ARTICLES[slug])
            # every body block from the first question on is carried once, in order
            carried = [i for c in S['chapters'] for i in c.get('before', []) + list(range(c['start'], c['end'] + 1))]
            self.assertEqual(carried, list(range(S['chapters'][0]['heading'], S['txt']['bodyEnd'] + 1)))
            self.assertEqual([c['group'] for c in S['chapters'] if c.get('group')], [t['title'] for t in P['treatises']])
            for c in S['chapters']:
                for i in c.get('before', []):
                    self.assertTrue(B[i].startswith('TREATISE ON '), (ed, i))
                for x in c.get('anchors', []):
                    self.assertIn('ARTICLE', B[x['block']].split('\n')[0] + ' ARTICLE' * B[x['block']].startswith('QUESTION'), (ed, x))
                    self.assertTrue(c['start'] < x['block'] <= c['end'])

    def test_structure_is_current(self):
        for (work, ed), spec in ST.EDITIONS.items():
            if spec.get('mode') == 'summa':
                out, problems = ST.build(work, ed, spec, write=False)
                self.assertEqual(problems, [])
                self.assertEqual(out, json.loads((ROOT / spec['out']).read_text()), ed)

    def test_each_part_is_a_book_with_articles_in_its_contents(self):
        for slug, token, name, latin, ed, na, count in BS.PARTS:
            row = EPUBS[ed]
            self.assertEqual(row['part'], name)
            self.assertIn('pdf', row, ed)
            z = zipfile.ZipFile(ROOT / row['path'])
            self.assertIn('<dc:title>Summa Theologiae: %s</dc:title>' % name, z.read('OEBPS/content.opf').decode())
            nav = z.read('OEBPS/nav.xhtml').decode()
            links = re.findall(r'<a href="(ch\d+\.xhtml)#(a\d+)">Article (\d+)\. ', nav)
            self.assertEqual(len(links) + sum(1 for q in SUMMA[ed]['questions'] for a in q['articles'] if a.get('untitled')), BS.ARTICLES[slug])
            self.assertEqual(len(re.findall(r'<a href="ch\d+\.xhtml">Question \d+\. ', nav)), count)
            self.assertEqual(nav.count('<span>Treatise on '), len(SUMMA[ed]['treatises']))
            for fn, anchor, n in links[:40] + links[-40:]:  # each contents entry lands on an article heading in its file
                self.assertEqual(anchor, 'a' + n)
                self.assertRegex(z.read('OEBPS/' + fn).decode(), r'<p id="%s" class="reading-heading[^"]*">[^<]*(ARTICLE|QUESTION)' % anchor)

    def test_work_page_offers_every_part(self):
        import build_static as BSt
        lib = json.loads((ROOT / 'data/library.json').read_text())
        w = next(x for x in lib['works'] if x['id'] == BS.WORK)
        pe = json.loads((ROOT / 'data/print-editions.json').read_text()) if (ROOT / 'data/print-editions.json').exists() else {'works': {}}
        actions, ways = BSt.reading_actions(w, pe, None)
        for slug, token, name, latin, ed, na, count in BS.PARTS:
            self.assertIn('%s: <a download href="%s">EPUB</a> · <a download href="%s">PDF</a>' % (name, BSt.epub_href(EPUBS[ed]), EPUBS[ed]['pdf']['url']), ways)


if __name__ == '__main__':
    unittest.main()
