"""Painted look (December 22, 2026): the home hero is an original AI-made painting (Saint Matthew and the angel) and the reading-room
head is Preti's Saint John the Baptist (Met Open Access, CC0). Records and checksums live in data/painted-art.json."""
import hashlib, json, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
H = json.loads((ROOT / 'data/painted-art.json').read_text())


class Hero(unittest.TestCase):
    def test_records_and_files(self):
        self.assertIn('made with AI', H['home']['origin'])
        self.assertIn('CC0', H['readingRoom']['license'])
        self.assertEqual(H['readingRoom']['museum'], 'The Metropolitan Museum of Art, accession 2005.477')
        self.assertIn('public domain', H['prayers']['license'])
        self.assertIn('inventory 9134', H['prayers']['museum'])
        for rec in (H['home'], H['readingRoom'], H['prayers']):
            self.assertTrue(rec['files'])
            for f in rec['files'].values():
                data = (ROOT / f['file']).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), f['sha256'])
                self.assertEqual(len(data), f['bytes'])

    def test_phone_pictures_stay_small(self):
        for rec, key in ((H['home'], 'matthew-600'), (H['readingRoom'], 'preti-640'), (H['prayers'], 'ricci-640')):
            self.assertLess(rec['files'][key]['bytes'], 60_000, key)

    def test_on_the_home_page_with_credit(self):
        home = (ROOT / 'index.html').read_text()
        main = home[home.index('<main'):home.index('</main>')]
        self.assertIn('src="/assets/hero/tolle-lege-matthew-1000.webp"', main)
        self.assertIn('alt="Painting: Saint Matthew', main)
        self.assertIn('Original Bibliotheca Catholica image, made with AI', main)
        self.assertNotIn('museum', H['home']['credit'].lower())  # never credited to a painter or a museum

    def test_saints_first_gallery(self):
        # design refresh (owner's pick, November 17, 2026): each home portrait names a hosted book by that person to begin with
        import re, sys
        sys.path.insert(0, str(ROOT / 'tools'))
        import site_copy
        lib = {w['id']: w for w in json.loads((ROOT / 'data/library.json').read_text())['works']}
        home = (ROOT / 'index.html').read_text()
        main = home[home.index('<main'):home.index('</main>')]
        items = re.findall(r'<li><span class="arch"[^>]*><img src="/assets/home-portraits/([a-z-]+)\.webp".*?Start with <a href="/work/([a-z0-9-]+)/">', main)  # four arched frames since December 9, 2026
        self.assertEqual([i for i, _ in items], site_copy.HOME_PEOPLE)
        for person, work in items:
            w = lib[work]
            self.assertEqual(w['authorId'], person)
            self.assertTrue(any(e.get('text') for e in w['editions']), work)
        self.assertIn('class="hero-credit"', main)
        self.assertEqual(main.count('fetchpriority="high"'), 1)


if __name__ == '__main__':
    unittest.main()
