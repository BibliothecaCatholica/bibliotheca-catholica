"""Answer-first pages (tools/answer_pages.py, tools/answers/*.py; plan: seo/answer-pages-plan.md, December 22, 2026).
Checks every module under tools/answers, so pages added later are covered without editing this file:
each quotation is verbatim in the hosted text it cites, each internal link resolves, the answer opens the page, an edition
note and /credits/ link are present, and no dashes or affiliate hosts appear. Link resolution reads the built site
(`python3 tools/build_static.py`), like tests/test_epub_guide.py; Summa links are also resolved from data/summa.json."""
import json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import answer_pages, guide_pages

PAGES = answer_pages.all_pages()
LIB = json.loads((ROOT / 'data/library.json').read_text())
WORKS = {w['id']: w for w in LIB['works']}
SUMMA = json.loads((ROOT / 'data/summa.json').read_text())
AFFILIATE = re.compile(r'amazon\.|amzn\.|bookshop\.org|[?&]tag=|ascsubtag|/dp/|/gp/product|leaddyno|shareasale|awin\.com|impact\.com', re.I)


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def summa_article_text(path):
    """The hosted text of /summa/<part>/q<n>/a<m>/, or the whole question for /summa/<part>/q<n>/."""
    m = re.match(r'^/summa/([\w-]+)/q(\d+)/(?:a(\d+)/)?$', path)
    if not m:
        return None
    sys.path.insert(0, str(ROOT / 'tools'))
    from build_summa import split_text
    P = next(p for p in SUMMA['parts'] if p['slug'] == m.group(1))
    q = next(q for q in P['questions'] if q['n'] == int(m.group(2)))
    B = split_text((ROOT / 'data/texts' / (P['edition'] + '.txt')).read_text(encoding='utf-8'))
    if m.group(3):
        x = q['articles'][int(m.group(3)) - 1]
        return '\n\n'.join(B[x['start'] - 1:x['end'] + 1])
    return '\n\n'.join(B[q['heading']:q['end'] + 1])


def candidate_texts(passage):
    """Hosted text(s) a passage may come from: the Summa article it links, else the editions of the /work/<id>/ it links."""
    t = summa_article_text(passage['url'])
    if t is not None:
        return [t]
    m = re.match(r'^/work/([\w-]+)/', passage['url'])
    assert m, 'cannot tell which hosted text %s cites' % passage['url']
    eds = WORKS[m.group(1)]['editions']
    if passage.get('edition_id'):
        eds = [e for e in eds if e['id'] == passage['edition_id']]
    return [(ROOT / e['text']).read_text(encoding='utf-8') for e in eds if e.get('text') and (ROOT / e['text']).is_file()]


def text_of(html):
    return norm(re.sub(r'<[^>]+>', ' ', html).replace('&amp;', '&').replace('&quot;', '"').replace('&#x27;', "'"))


def link_ok(path):
    path = path.split('?')[0]
    if re.match(r'^/summa/[\w-]+/q\d+/(a\d+/)?$', path):
        return summa_article_text(path) is not None
    p = ROOT / path.lstrip('/')
    return (p / 'index.html').is_file() or p.is_file()


def internal_links(page):
    out = [i['url'] for i in page['passages']] + [i['url'] for i in page['keep_reading']]
    out += [m.group(2) for k in ['answer'] + ['context'] for s in ([page[k]] if k == 'answer' else page[k]) for m in answer_pages.LINK.finditer(s)]
    return out


class AnswerPages(unittest.TestCase):
    def test_modules_found(self):
        mods = {m.__name__ for m in answer_pages.modules()}
        self.assertTrue({'answers.summa', 'answers.fathers', 'answers.councils'} <= mods, mods)
        self.assertGreaterEqual(len(PAGES), 3)

    def test_slugs_unique_and_registered(self):
        slugs = [p['slug'] for p in PAGES]
        self.assertEqual(len(slugs), len(set(slugs)), 'duplicate answer slug')
        G = guide_pages.pages()
        data = json.loads((ROOT / 'data/guides.js').read_text().strip()[len('window.GUIDES='):-1])
        for p in PAGES:
            self.assertIn(p['slug'], G)
            self.assertEqual(G[p['slug']]['html'], guide_pages.guide_band(p['slug'], answer_pages.render(p)))
            self.assertEqual(G[p['slug']]['jsonld'][0]['@type'], 'Article')
            self.assertIn(p['slug'], data, 'run npm run build to regenerate data/guides.js')
            self.assertEqual(data[p['slug']]['html'], G[p['slug']]['html'])

    def test_quotes_verbatim_in_hosted_text(self):
        for p in PAGES:
            for i in p['passages']:
                q = norm(i['quote'])
                self.assertGreater(len(q), 30, p['slug'] + ': quote too short')
                texts = [norm(t) for t in candidate_texts(i)]
                self.assertTrue(texts, '%s: no hosted text for %s' % (p['slug'], i['url']))
                self.assertTrue(any(q in t for t in texts), '%s: quote not verbatim in %s: %r' % (p['slug'], i['url'], q[:80]))
                self.assertLessEqual(len(q), 1200, p['slug'] + ': quote is not short')

    def test_internal_links_resolve(self):
        for p in PAGES:
            for u in internal_links(p) + ['/credits/']:
                self.assertTrue(u.startswith('/') and '#' not in u, (p['slug'], u))
                self.assertTrue(link_ok(u), '%s: link does not resolve to a built page: %s' % (p['slug'], u))
            h = answer_pages.render(p)
            for u in re.findall(r'href="([^"]+)"', h):
                self.assertFalse(u.startswith('#'), (p['slug'], u))
                self.assertTrue(u.startswith('/'), '%s: external link %s' % (p['slug'], u))

    def test_answer_first_and_edition_note(self):
        for p in PAGES:
            h = answer_pages.render(p)
            m = re.search(r'<h1>.*?</h1><p class="lede">.*?</p></div><section class="guide-section"><p class="answer-summary">(.*?)</p>', h, re.S)
            self.assertTrue(m, p['slug'] + ': the answer is not the first paragraph after the lede')
            body = text_of(h)
            first = text_of(m.group(1))[:120]
            self.assertTrue(first in body)
            self.assertLess(body.find(first), 600, p['slug'] + ': answer starts after 600 characters')
            self.assertLessEqual(len(body[:body.find(first)]) + len(text_of(m.group(1))), 1100)
            self.assertIn('<p class="notice">' + p['edition_note'].split('.')[0][:20], h.replace('&amp;', '&'))
            self.assertIn('href="/credits/"', h)
            self.assertLess(h.find('answer-summary'), h.find('The passage'))
            self.assertTrue(120 <= len(p['description']) <= 160, (p['slug'], len(p['description'])))

    def test_no_dashes_and_no_affiliate_links(self):
        for p in PAGES:
            h = answer_pages.render(p)
            self.assertNotRegex(json.dumps(p, ensure_ascii=False) + h, '[\u2013\u2014]', p['slug'])
            self.assertIsNone(AFFILIATE.search(h), p['slug'])
            self.assertNotRegex(h, r'data-support|data-ga|onclick|gtag')

    def test_built_pages_exist_when_built(self):
        for p in PAGES:
            f = ROOT / 'guides' / p['slug'] / 'index.html'
            if not f.is_file():
                self.skipTest('site not built')
            page = f.read_text()
            self.assertIn(guide_pages.guide_band(p['slug'], answer_pages.render(p)), page)
            self.assertIn('https://bibliothecacatholica.com/guides/' + p['slug'] + '/', (ROOT / 'sitemap.xml').read_text())
            self.assertIn('/guides/' + p['slug'] + '/', (ROOT / 'llms-full.txt').read_text())


if __name__ == '__main__':
    unittest.main()
