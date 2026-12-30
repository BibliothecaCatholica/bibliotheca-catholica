"""Ask Magisterium AI blocks, Ask-about-this-book questions, the Why page, and vatican.va Ask buttons
(owner-approved draft, 21 November 2026)."""
import pathlib, re, sys, unittest
from html import unescape

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import study_partner as SP

MAG = 'https://www.magisterium.com/pro/micah'
DLINE = '<p class="disclosure small">Affiliate links: we may earn a commission. <a href="/disclosure/">Details</a>.</p>'


def main_of(html):
    return html[html.index('<main'):html.index('</main>')]


def read_page(path):
    return (ROOT / path).read_text(encoding='utf-8')


class StudyAskTests(unittest.TestCase):
    def test_questions_are_our_own_words_and_not_prefilled(self):
        for route, qs in SP.QUESTIONS.items():
            self.assertGreaterEqual(len(qs), 3, route)
            self.assertLessEqual(len(qs), 4, route)
            for q in qs:
                self.assertTrue(q.endswith('?'), q)
                self.assertNotIn('\u2014', q)
                self.assertNotIn('?q=', q)
        for wid, qs in SP.BOOK_QUESTIONS.items():
            self.assertGreaterEqual(len(qs), 3, wid)
            self.assertLessEqual(len(qs), 4, wid)
            for q in qs:
                self.assertTrue(q.endswith('?'), q)
                self.assertNotIn('\u2014', q)

    def test_home_block_is_short_with_no_sample_questions(self):
        # Redesign, December 9, 2026: one short paragraph, one button, the notices directly beneath, no questions
        m = main_of(read_page('index.html')); b = SP.ask_block('home')
        self.assertIn(b, m)
        self.assertNotIn('study-partner-qs', b); self.assertNotIn('Questions to ask', b)
        self.assertEqual(b.count('<a class="btn ghost study-partner-link" href="' + SP.partner()[1] + '" target="_blank" rel="noopener sponsored" data-magisterium-cta="" data-cta-position="home"'), 1)
        self.assertLess(b.index('study-partner-link'), b.index(SP.INDEPENDENT)); self.assertLess(b.index(SP.INDEPENDENT), b.index('class="disclosure'))

    # test_section_ask_blocks_on_static_pages removed (owner, Dec 30, 2026: Magisterium AI only on the quote finder, Resources and the home page)
    def test_advent_freeze_is_untouched(self):
        self.assertNotIn('advent', ' '.join(SP.ASK_ROUTES))
        adv = ROOT / 'reading/advent-2026/index.html'
        if adv.exists():
            self.assertNotIn(MAG, adv.read_text(encoding='utf-8'))

    # test_existing_panels_gain_questions_but_keep_one_link removed (owner, Dec 30, 2026: Magisterium AI only on the quote finder, Resources and the home page)
    # test_book_questions_on_major_works removed (owner, Dec 30, 2026: Magisterium AI only on the quote finder, Resources and the home page)
    def test_why_page(self):
        html = read_page('about/magisterium-ai/index.html')
        m = main_of(html)
        self.assertIn(SP.why_page(), m)
        self.assertIn('Why we use Magisterium AI', m)
        self.assertIn(SP.INDEPENDENT, m)
        self.assertIn('not endorsed', m.lower())
        self.assertIn('Longbeard Inc.', m)
        self.assertIn('checked against the sources they cite', m)
        self.assertIn('not official Church teaching', m)
        self.assertIn('may receive a commission', m)
        self.assertIn('no extra cost to you', m)
        self.assertIn('href="/disclosure/"', m)
        self.assertIn(MAG, m)
        self.assertNotIn('\u2014', m)
        self.assertNotIn('tax-deductible', m.lower())
        # the referral is in the page body, never the header or footer
        self.assertNotIn(MAG, html[:html.index('<main')])
        self.assertNotIn(MAG, html[html.index('<footer'):])

    def test_church_documents_lists_no_outside_links_and_no_ask_buttons(self):
        # Micah, Dec 30: outside links belong on Resources; Church Documents shows the teachings, the councils and what we host
        m = main_of(read_page('magisterium/index.html'))
        self.assertNotIn('href="https://www.vatican.va', m)
        self.assertNotIn('Ask Magisterium AI', m)
        self.assertIn('class="cd-hosted"', m)

    # test_ask_buttons_beside_vatican_links_on_church_documents removed (owner, Dec 30, 2026: Magisterium AI only on the quote finder, Resources and the home page)
    def test_site_copy_exports_and_no_hardcoded_url_in_sources(self):
        sc = (ROOT / 'data' / 'site-copy.js').read_text(encoding='utf-8')
        self.assertIn('whyMagisterium', sc)
        self.assertIn('studyAsks', sc)
        self.assertIn('bookAsks', sc)
        self.assertIn('askButton', sc)
        self.assertIn(MAG, sc)
        for path in list((ROOT / 'tools').glob('*.py')) + [ROOT / 'app.js'] + list((ROOT / 'scripts').glob('*.js')):
            self.assertNotIn(MAG, path.read_text(encoding='utf-8'), path.name)

    def test_copy_avoids_em_dashes_and_donation_language(self):
        blob = ' '.join(SP.ASK_COPY.values()) + ' '.join(q for qs in list(SP.QUESTIONS.values()) + list(SP.BOOK_QUESTIONS.values()) for q in qs)
        blob += SP.INDEPENDENT + SP.QS_INTRO + SP.why_page()
        self.assertNotIn('\u2014', blob)
        self.assertNotIn('donat', blob.lower())
        self.assertNotIn('tax-deductible', blob.lower())


if __name__ == '__main__':
    unittest.main()
