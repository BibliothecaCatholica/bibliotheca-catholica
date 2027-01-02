"""Quotations checked (tools/quote_checks.py, data/quote-checks.json): the verdicts are computed from the hosted texts, so this
pins what a human reviewed. If a new hosted edition changes one, review the saying, then update EXPECT here."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

EXPECT = {
    'augustine-restless-heart': 'found-translation',
    'augustine-late-have-i-loved-you': 'found-translation',
    'augustine-pray-as-though': 'none',
    'augustine-essentials-unity': 'none',
    'aquinas-grace-perfects-nature': 'found',
    'aquinas-charity-form-of-virtues': 'found',
    'aquinas-one-who-has-faith': 'none',
    'aquinas-man-of-one-book': 'none',
    'chesterton-christian-ideal': 'found',
    'chesterton-believe-in-anything': 'none',
    'chesterton-fairy-tales-bogey': 'found-translation',
    'francis-peace-prayer': 'none',
    'francis-preach-the-gospel': 'none',
    'teresa-christ-has-no-body': 'none',
    'jerome-ignorance-of-scripture': 'found-translation',
    'jerome-good-better-best': 'none',
    'ignatius-catholic-church': 'found',
    'ignatius-medicine-of-immortality': 'found',
    'newman-deep-in-history': 'found-translation',
    'augustine-take-up-and-read': 'found',
    'augustine-love-and-do-what-you-will': 'none',
    'augustine-he-who-sings-prays-twice': 'none',
    'chesterton-angels-can-fly': 'found',
    'chesterton-dead-thing-stream': 'found',
    'chesterton-democracy-of-the-dead': 'found-translation',
    'chesterton-religion-love-affair': 'none',
    'newman-to-live-is-to-change': 'found',
    'newman-lead-kindly-light': 'found',
    'newman-growth-evidence-of-life': 'found',
    'irenaeus-glory-of-god': 'found-translation',
    'psalms-sing-to-the-lord': 'found-translation',
    'kempis-man-proposes-god-disposes': 'found-translation',
    'francis-in-giving-we-receive': 'none',
    'francis-start-by-doing-what-is-necessary': 'none',
    'teresa-let-nothing-disturb-you': 'none',
    'athanasius-god-became-man': 'found-translation',
    'augustine-chastity-not-yet': 'found-translation',
    'augustine-kingdoms-robberies': 'found-translation',
}


class QuoteChecks(unittest.TestCase):
    def test_data(self):
        d = json.loads((ROOT / 'data/quote-checks.json').read_text(encoding='utf-8'))
        ids = [i['id'] for i in d['items']]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(EXPECT))
        for it in d['items']:
            self.assertTrue(it['saying'] and it['name'], it['id'])
            for k in ('saying', 'history'):
                self.assertNotRegex(it.get(k, ''), '[\u2013\u2014]', it['id'])
            self.assertNotRegex(json.dumps(it).lower(), r'\bfake\b|\bforg|\bhoax', it['id'])   # "not found in the books we host", never "fake"
            if EXPECT[it['id']] == 'found':
                self.assertTrue(it.get('work'), it['id'] + ': a found verdict must name the credited work')
            if it.get('audit'):
                self.assertIn("'" + it['audit'] + "'", (ROOT / 'tools/guide_pages.py').read_text(encoding='utf-8'), it['id'])

    def test_verdicts(self):
        if not (ROOT / 'data/search/manifest.json').exists():
            self.skipTest('needs the text-search index (npm run build)')
        import quote_checks as Q
        ix = Q.Index()
        for it in Q.load()['items']:
            res = Q.compute(it, ix)
            self.assertEqual(res['status'], EXPECT[it['id']], it['id'])
            for h in res['hits'] + res['hosted']:
                self.assertTrue(h['href'].startswith('/'), it['id'])
                if it.get('work'):
                    self.assertEqual(h['work'], it['work'], it['id'])   # the passage shown is in the credited work

    def test_pages(self):
        p = ROOT / 'quotes/index.html'
        if not p.exists():
            self.skipTest('built by tools/build_static.py')
        html = p.read_text(encoding='utf-8')
        self.assertIn('Quotations checked', html)
        self.assertNotRegex(html, '[\u2013\u2014]')
        self.assertNotIn('Powered by Magisterium', html)
        one = (ROOT / 'quotes/aquinas-grace-perfects-nature/index.html').read_text(encoding='utf-8')
        self.assertIn('Found in our books, word for word', one)
        self.assertIn('window.BC_BOOT="quotes/aquinas-grace-perfects-nature"', one)
        none = (ROOT / 'quotes/augustine-pray-as-though/index.html').read_text(encoding='utf-8')
        self.assertIn('Not found in the books we host', none)
        self.assertIn('Found in our books, word for word', one)
        self.assertNotRegex(html + one + none, r'(?i)\bfake\b|\bReal, ')


if __name__ == '__main__':
    unittest.main()
