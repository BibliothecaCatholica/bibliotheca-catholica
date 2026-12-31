"""The classics shelf (/classics/, data/classics-shelf.json): every quotation stands word for word in a hosted text, every link is
a real page, and the copy has no en or em dashes (AGENTS.md rule 5)."""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import classics_page as cp  # noqa: E402
SHELF = json.loads((ROOT / 'data/classics-shelf.json').read_text())['authors']
LIB = json.loads((ROOT / 'data/library.json').read_text())
TP = json.loads((ROOT / 'data/text-pages.json').read_text())['works']
DASHES = ('\u2013', '\u2014')


def norm(t):
    t = re.sub(r'\[\d+\]', '', t)  # footnote markers
    t = t.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', t).strip()


def words(q):
    """The quotation as words: verse line breaks as spaces, and no closing full stop (a quotation may end a sentence early)."""
    return norm(q['text'].replace('\n', ' ')).rstrip('.,;:')


def edition_text(work_id):
    w = next(x for x in LIB['works'] if x['id'] == work_id)
    ed = TP[work_id]['edition']
    path = next(e['text'] for e in w['editions'] if e['id'] == ed)
    return (ROOT / path).read_text()


class Classics(unittest.TestCase):
    def test_eight_authors_with_fields(self):
        self.assertEqual([a['id'] for a in SHELF], ['aristotle', 'plato', 'cicero', 'virgil', 'seneca', 'plotinus', 'homer', 'porphyry'])
        for a in SHELF:
            for k in ('id', 'name', 'dates', 'works', 'usedBy', 'comingSoon', 'quotes'):
                self.assertTrue(a[k], a['id'] + ' ' + k)
            self.assertIn('readHere', a)
            for q in a['quotes']:
                for k in ('text', 'work', 'cite', 'url'):
                    self.assertTrue(q[k], a['id'] + ' ' + k)
        self.assertEqual(len(next(a for a in SHELF if a['id'] == 'cicero')['quotes']), 2)

    def test_every_quote_is_word_for_word_in_the_hosted_text(self):
        for a in SHELF:
            for q in a['quotes']:
                nq = words(q)
                if q['url'].startswith('/summa/'):
                    m = re.match(r'/summa/2-2/q(\d+)/a(\d+)/$', q['url'])
                    self.assertTrue(m, q['url'])
                    text = (ROOT / 'data/texts/pg-18755-r2.txt').read_text()
                    self.assertIn(nq, norm(text), a['id'] + ' ' + q['text'][:40])
                    continue
                m = re.match(r'/work/([a-z0-9-]+)/(ch|story)/([a-z0-9-]+)/$', q['url'])
                self.assertTrue(m, q['url'])
                wid, kind, slug = m.groups()
                self.assertEqual(wid, q['work'])
                d = TP[wid]
                item = next(i for i in d['items'] if i['slug'] == slug)
                self.assertEqual(d['kind'], kind)
                blocks = re.split(r'\n\s*\n', edition_text(wid))
                chapter = norm(' '.join(blocks[item['start']:item['end'] + 1]))
                self.assertIn(nq, chapter, a['id'] + ' ' + q['text'][:40] + ' in ' + q['url'])

    def test_summa_quote_is_in_question_58_article_12(self):
        q = next(x for a in SHELF for x in a['quotes'] if x['url'] == '/summa/2-2/q58/a12/')
        text = norm((ROOT / 'data/texts/pg-18755-r2.txt').read_text())
        i = text.index(words(q))
        before = text[max(0, i - 3500):i]
        self.assertIn('TWELFTH ARTICLE [II-II, Q. 58, Art. 12]', before)

    def test_urls_are_pages_in_the_build(self):
        for a in SHELF:
            for q in a['quotes']:
                path = q['url'].strip('/')
                if path.startswith('summa/'):
                    self.assertRegex(path, r'^summa/(1|1-2|2-2|3|supp)/q[1-9]\d{0,2}/a[1-9]\d?$')
                    self.assertTrue((ROOT / path / 'index.html').exists(), q['url'])
                    continue
                self.assertTrue((ROOT / path / 'index.html').exists(), q['url'])
                m = re.match(r'work/([a-z0-9-]+)/(ch|story)/([a-z0-9-]+)$', path)
                wid, _, slug = m.groups()
                self.assertTrue(any(i['slug'] == slug for i in TP[wid]['items']), q['url'])
                self.assertTrue(any(w['id'] == wid for w in LIB['works']))

    def test_page_is_built_with_art_and_credit(self):
        page = (ROOT / 'classics/index.html').read_text()
        self.assertIn('<figure class="page-art painted">', page)
        self.assertNotIn('The Metropolitan Museum of Art (61.198)', page)  # December 30, 2026: no captions under paintings; the credit is on /credits/
        self.assertIn('id="art-classics"', (ROOT / 'credits/index.html').read_text())
        self.assertIn('/classics/', (ROOT / 'library/index.html').read_text())

    def test_no_dashes_in_copy(self):
        copy = [cp.TITLE, cp.LEDE, cp.INTRO, cp.DESC]
        for a in SHELF:
            copy += [a['name'], a['dates'], a['works'], a['comingSoon'], *a['usedBy']]
            copy += [q['cite'] for q in a['quotes']]
        html = cp.head() + cp.shelf()
        for t in copy + [re.sub(r'<[^>]+>', ' ', html)]:
            for d in DASHES:
                self.assertNotIn(d, t)
        self.assertNotIn('Classical author', html)
        self.assertIn('Dante, and Newman', cp.LEDE)

    def test_used_by_names_are_hosted_authors(self):
        authors = ' | '.join(w['author'] for w in LIB['works'])
        for a in SHELF:
            for n in a['usedBy']:
                self.assertIn(n, authors, a['id'] + ': ' + n)

    def test_flipping_to_read_here(self):
        a = dict(SHELF[0], readHere={'url': '/work/x/', 'label': 'Read it'})
        self.assertIn('Read here: <a href="/work/x/">Read it</a>', cp.row(a))
        self.assertNotIn('Coming soon', cp.row(a))
        self.assertNotIn('Coming soon', cp.row(SHELF[0]))  # no Coming soon lines (Dec 30, 2026)


if __name__ == '__main__':
    unittest.main()
