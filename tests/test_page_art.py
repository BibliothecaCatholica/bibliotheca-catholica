"""Section-header engravings: full-width band, one-line credit, sepia tone (Micah's brief, 21 November 2026)."""
import re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PageArt(unittest.TestCase):
    def test_four_openings_are_paintings_with_credits(self):
        credits = (ROOT / 'credits/index.html').read_text()
        for rel, key, who, src in (('doctors/index.html', 'doctors', 'Simon Vouet', 'nga.gov'),
                                   ('saints/index.html', 'saints', 'Giovanni Baglione', 'artic.edu'),
                                   ('reading/index.html', 'reading', 'Caravaggio', 'The_Inspiration_of_Saint_Matthew-Caravaggio_(1602).jpg'),
                                   ('councils/index.html', 'councils', 'Orazio Borgianni', 'rijksmuseum.nl')):
            html = (ROOT / rel).read_text()
            self.assertIn('<figure class="page-art painted', html, rel)
            self.assertNotIn('dore-paradiso', html[html.index('<main'):html.index('</main>')], rel)
            self.assertIn(who, html, rel)
            self.assertIn('id="art-' + key + '"', credits)
            self.assertIn(src, credits)

    def test_six_more_doors_open_on_their_own_painting_with_credits(self):
        credits = (ROOT / 'credits/index.html').read_text()
        for rel, key, who, img in (('scripture/index.html', 'scripture', 'Sebastiano Ricci, The Sermon on the Mount', 'scripture-ricci'),
                                   ('authors/index.html', 'authors', 'Francisco de Goya, Saint Ambrose', 'authors-goya'),
                                   ('museum-editions/index.html', 'museum-editions', 'Moses Defending the Daughters of Jethro', 'museum-editions-ricci'),
                                   ('prayer-cards/index.html', 'prayer-cards', 'The Ecstasy of Saint Francis', 'prayer-cards-piazzetta'),
                                   ('saints/calendar/index.html', 'saints-calendar', 'The Guardian Angel with Saints Anthony of Padua', 'saints-calendar-piazzetta'),
                                   ('prayers-of-the-saints/index.html', 'prayers-of-the-saints', 'The Virgin Appearing to Saint Philip Neri', 'prayers-of-the-saints-piazzetta')):
            html = (ROOT / rel).read_text()
            self.assertIn('<figure class="page-art painted">', html, rel)
            self.assertIn('/assets/hero/' + img, html, rel)
            caps = re.findall(r'<p class="art-credit painted-credit">(.*?)</p>', html)
            self.assertEqual(len(caps), 1, rel)
            self.assertIn(who, caps[0], rel)
            self.assertIn('<a href="/credits/#art-' + key + '">Image credits</a>', caps[0], rel)
            self.assertIn('id="art-' + key + '"', credits)
        self.assertNotIn('sp-hero', (ROOT / 'prayers-of-the-saints/index.html').read_text())

    def test_authors_with_an_approved_painting_open_on_the_split_band(self):
        import json
        A = {k: v for k, v in json.loads((ROOT / 'data/author-art.json').read_text()).items() if not k.startswith('_')}
        self.assertEqual(sorted(A), ['augustine-of-hippo', 'jerome'])
        credits = (ROOT / 'credits/index.html').read_text()
        for aid, v in A.items():
            html = (ROOT / 'author' / aid / 'index.html').read_text()
            self.assertIn('<div class="page-head has-art"><figure class="page-art painted">', html, aid)
            self.assertIn(v['credit'], html, aid)
            self.assertIn('id="' + v['creditId'] + '"', credits)
            self.assertIn(json.dumps(v['alt'], ensure_ascii=False)[1:-1], (ROOT / 'data/site-copy.js').read_text())
        self.assertNotIn('page-art painted', (ROOT / 'author/ambrose-of-milan/index.html').read_text())

    def test_section_heads_span_full_content_width_like_the_home_hero(self):
        css = (ROOT / 'styles.css').read_text()
        # One site, direction B: the band is full width on flat oxblood, and paintings are never tinted, masked or filtered
        self.assertIn('main .page-head.has-art{width:100vw;max-width:none;', css)
        self.assertNotIn('filter:sepia(', css.split('One site (direction B')[0].split('Section-header')[-1])
        wash = css.split('One site (direction B')[1]
        self.assertNotIn('mask-image', wash)
        self.assertNotIn('mix-blend-mode', wash)
        self.assertNotIn('sepia(', wash)

    def test_visible_section_credit_is_one_short_line_to_credits(self):
        # Full Doré lines stay on /credits/; the heading keeps only "Image credits".
        credits = (ROOT / 'credits/index.html').read_text()
        for rel, key, who in (('magisterium/index.html', 'magisterium', 'Frederic Edwin Church'), ('summa/index.html', 'summa', 'Circle of Peter Paul Rubens')):
            html = (ROOT / rel).read_text()
            self.assertIn('id="art-' + key + '"', credits)
            caps = re.findall(r'<p class="art-credit painted-credit">(.*?)</p>', html)
            self.assertEqual(len(caps), 1, rel)
            self.assertIn(who, caps[0], rel)
            self.assertIn('<a href="/credits/#art-' + key + '">Image credits</a>', caps[0], rel)
            self.assertNotIn('dore-paradiso', html[html.index('<main'):html.index('</main>')], rel)

    def test_reading_room_painting_carries_museum_credit(self):
        html = (ROOT / 'library/index.html').read_text()
        caps = re.findall(r'<p class="art-credit painted-credit">(.*?)</p>', html)
        self.assertEqual(len(caps), 1)
        self.assertIn('Mattia Preti', caps[0]); self.assertIn('2005.477', caps[0]); self.assertIn('CC0', caps[0])
        self.assertIn('<a href="/credits/#art-library">Image credits</a>', caps[0])
        self.assertIn('Metropolitan Museum of Art', (ROOT / 'credits/index.html').read_text())

    def test_prayers_painting_is_the_ricci_wide_scene_with_museum_credit(self):
        html = (ROOT / 'prayers/index.html').read_text()
        self.assertIn('<figure class="page-art painted wide">', html)
        self.assertIn('/assets/hero/prayers-ricci-1000.webp', html)
        self.assertNotIn('dore-paradiso-21', html)
        caps = re.findall(r'<p class="art-credit painted-credit">(.*?)</p>', html)
        self.assertEqual(len(caps), 1)
        self.assertIn('Sebastiano Ricci, Christ on the Mount of Olives, about 1730. Kunsthistorisches Museum, Vienna (inv. 9134). Public domain. Photograph: Yorck Project, via Wikimedia Commons.', caps[0])
        self.assertIn('<a href="/credits/#art-prayers">Image credits</a>', caps[0])
        self.assertIn('Prayers of the saints', html)  # the chips (Essential, Our Lady, Saints, Rosary, Resources) are drawn by app.js
        # the browser twin (window.withPageArt, data/site-copy.js) ships the same figure as the static page
        import sys, json
        sys.path.insert(0, str(ROOT / 'tools'))
        import site_copy
        self.assertIn(json.dumps(site_copy.art_figure('prayers'), ensure_ascii=False)[1:-1], (ROOT / 'data/site-copy.js').read_text())

    def test_home_painting_keeps_its_credit_line(self):
        home = (ROOT / 'index.html').read_text()
        self.assertIn('<p class="hero-credit">', home)
        self.assertIn('Piazzetta, The Martyrdom of Saint James, 1722', home)


if __name__ == '__main__':
    unittest.main()


class PlainBands(unittest.TestCase):
    def test_pages_without_a_painting_use_the_plain_oxblood_band(self):
        for rel in ('timeline/index.html', 'guides/aquinas-five-ways/index.html'):
            html = (ROOT / rel).read_text()
            main = html[html.index('<main'):html.index('</main>')]
            self.assertIn('<div class="page-head has-art plain-band">', main, rel)
            self.assertNotIn('<figure class="page-art', main, rel)
            self.assertNotIn('dore-paradiso', main, rel)

    def test_guide_image_comes_from_data_when_listed(self):
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        import guide_pages
        self.assertEqual(guide_pages.guide_band('nope', '<div class="page-head">x</div>'), '<div class="page-head has-art plain-band">x</div>')
