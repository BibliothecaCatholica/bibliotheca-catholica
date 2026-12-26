"""Subscriber conversion and discoverability (owner request, December 21, 2026): the seasonal footer and Lent 2027 EPUB
Pilot waitlist, the Advent closeout card, links to the two research guides, the JavaScript-off notice after the page's
content, matching counts on /about/, and the structured data on /data/, /guides/, and work pages."""
import json, pathlib, re, sys, unittest
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import site_copy as S  # noqa: E402

LENT = 'https://bibliothecacatholica.substack.com/?utm_source=site&utm_medium=banner&utm_campaign=lent_2027_epub'
GUIDES = ('/guides/verify-church-father-quotes-with-ai/', '/guides/magisterium-ai-vs-chatgpt-catholic-research/')


def page(route):
    return (ROOT / route / 'index.html').read_text(encoding='utf-8') if route else (ROOT / 'index.html').read_text(encoding='utf-8')


def main_of(html):
    return html[html.index('<main'):html.index('</main>')]


def ld(html):
    return [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


class Season(unittest.TestCase):
    def test_apply_season_by_date(self):
        h = S.footer_newsletter(S.SUBSCRIBE)
        before, lent, after = S.apply_season(h, '2026-12-24'), S.apply_season(h, '2026-12-25'), S.apply_season(h, '2027-02-11')
        self.assertIn(S.NEWSLETTER_LINE, before)
        self.assertRegex(before, r'data-show-from="2026-12-25" data-show-until="2027-02-10" hidden>')
        self.assertNotIn(S.NEWSLETTER_LINE, lent)
        self.assertRegex(lent, r'data-show-from="2026-12-25" data-show-until="2027-02-10">')
        self.assertNotIn(S.LENT_LINE, after)
        self.assertIn(S.AFTER_LENT_LINE, after)
        for t in ('2026-12-24', '2026-12-25', '2027-02-10', '2027-02-11'):
            self.assertEqual(S.newsletter_line(t) in S.apply_season(h, t), True, t)

    def test_lent_url_and_event_attributes(self):
        self.assertEqual(S.LENT_URL, LENT)
        a = S.lent_link('Join', 'footer', 'nl-btn', 'site_banner')
        self.assertIn('href="' + escape(LENT) + '"', a)
        self.assertIn('data-bundle-interest="lent-2027-epub-pilot"', a)
        self.assertIn('data-cta-position="footer"', a)
        self.assertIn('bundle_interest_click', (ROOT / 'scripts/analytics.js').read_text())

    def test_built_footer_matches_the_build_date(self):
        foot = page('')[page('').index('<footer'):]
        plan = 1 if S.in_season('', S.ADVENT_UNTIL) else 0  # the dated Advent plan link in the Study tools column
        self.assertEqual(foot.count('href="/reading/advent-2026/"'), plan)
        self.assertEqual(foot.count('class="nl-season"') + plan, len(re.findall(r'<!-- season', foot)))
        self.assertIn(S.newsletter_line(), foot)
        live = S.in_season(S.LENT_FROM, S.LENT_UNTIL)
        self.assertEqual(bool(re.search(r'data-show-from="2026-12-25" data-show-until="2027-02-10" hidden>', foot)), not live and S.season_today() < S.LENT_FROM)

    def test_scripts_flip_blocks_in_the_readers_date(self):
        self.assertIn('root.BCSeason=season', (ROOT / 'scripts/boot.js').read_text())
        self.assertIn('data-show-until', (ROOT / 'scripts/chrome.js').read_text())
        self.assertIn('window.BCSeason(main)', (ROOT / 'app.js').read_text())
        self.assertIn('root.BCSeason(main)', (ROOT / 'scripts/plans.js').read_text())


class AdventPage(unittest.TestCase):
    def test_closeout_card_comes_first_after_the_plan(self):
        html = main_of(page('reading/advent-2026'))
        m = re.search(r'<aside class="closeout-card".*?</aside>', html, re.S)
        if S.season_today() > S.LENT_UNTIL:
            self.assertIsNone(m, 'the card comes down after Ash Wednesday')
            return
        self.assertTrue(m)
        c = m.group(0)
        self.assertIn('Finished Advent with the Fathers?', c)
        self.assertIn('Join our Substack for the free Lent 2027 EPUB Pilot before Ash Wednesday (February 10).', c)
        self.assertIn('data-cta-position="advent_closeout"', c)
        self.assertLess(html.index('plan-foot'), m.start())
        self.assertLess(m.start(), html.index('newsletter-box'))
        self.assertEqual(' hidden>' in c[:200], S.season_today() < S.LENT_FROM)

    def test_dates_agree(self):
        # the plan, the footer line, and the retired /substacks/ page said November 29 to December 24
        plan = json.loads((ROOT / 'data/advent-2026.json').read_text())
        self.assertEqual((plan['start'], plan['end']), ('2026-11-29', '2026-12-24'))
        self.assertIn('Nov 29 to Dec 24', S.NEWSLETTER_LINE)


class Guides(unittest.TestCase):
    def test_linked_from_home_about_magisterium_and_every_footer(self):
        for route in ('', 'about', 'magisterium'):
            m = main_of(page(route))
            for g in GUIDES:
                self.assertIn('href="' + g + '"', m, route or 'home')
        for route in ('', 'data', 'work/confessions', 'resources'):
            foot = page(route)[page(route).index('<footer'):]
            for g in GUIDES:
                self.assertIn('href="' + g + '"', foot, route or 'home')

    def test_indexable_with_self_canonical_and_in_the_sitemap(self):
        sm = (ROOT / 'sitemap.xml').read_text()
        for g in GUIDES:
            html = page(g.strip('/'))
            self.assertIn('<link rel="canonical" href="https://bibliothecacatholica.com' + g + '">', html)
            self.assertIn('<meta name="robots" content="index,follow">', html)
            self.assertIn('<loc>https://bibliothecacatholica.com' + g + '</loc>', sm)
            art = [x for x in ld(html) if x.get('@type') == 'Article'][0]
            self.assertEqual(art['author']['url'], 'https://bibliothecacatholica.com/')


class Crawlers(unittest.TestCase):
    def test_noscript_notice_after_the_content(self):
        html = page('work/confessions')
        self.assertLess(html.index('</main>'), html.index('<div class="no-script" data-nosnippet>'))
        self.assertLess(html.index('<h1'), html.index('JavaScript is off'))

    def test_no_page_mixes_noindex_and_canonical(self):
        for f in ['index.html'] + (ROOT / 'docs/static-pages.txt').read_text().split():
            s = (ROOT / f).read_text(encoding='utf-8')
            if re.search(r'<meta name="robots" content="noindex', s):
                self.assertNotIn('rel="canonical"', s, f)

    def test_structured_data(self):
        data = [x for x in ld(page('data')) if x.get('@type') == 'Dataset']
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['license'], 'https://creativecommons.org/publicdomain/zero/1.0/')
        self.assertTrue(any(d['contentUrl'].endswith('data/open/authors.csv') for d in data[0]['distribution']))
        book = [x for x in ld(page('work/confessions')) if x.get('@type') == 'Book'][0]
        self.assertEqual(book['author']['sameAs'], ['https://www.wikidata.org/wiki/Q8018', 'https://en.wikipedia.org/wiki/Augustine_of_Hippo'])

    def test_about_counts_say_what_they_count(self):
        lib = json.loads((ROOT / 'data/library.json').read_text())['works']
        hosted = sum(1 for w in lib for e in w['editions'] if e.get('text') and not e.get('retired'))
        works = sum(1 for w in lib if any(e.get('text') and not e.get('retired') for e in w['editions']))
        m = main_of(page('about'))
        self.assertIn('holds %d hosted editions of %d classic works' % (hosted, works), m)
        self.assertIn('%d work records and %d editions' % (len(lib), sum(len(w['editions']) for w in lib)), m)


class Copy(unittest.TestCase):
    def test_new_copy_has_no_dashes(self):
        for s in (S.footer_newsletter(S.SUBSCRIBE), S.advent_closeout(), S.GUIDES_LINE, S.LENT_LINE, S.AFTER_LENT_LINE,
                  S.about_page({'hosted': 1, 'hosted_works': 1, 'works': 1, 'editions': 1, 'authors': 1, 'saints': 1, 'books': 1})):
            self.assertNotRegex(s, '[\u2013\u2014]')
            self.assertNotIn(' - ', re.sub(r'<[^>]+>', '', s))


if __name__ == '__main__':
    unittest.main()
