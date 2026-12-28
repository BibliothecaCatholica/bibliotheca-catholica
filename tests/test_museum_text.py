"""The reading text added to each Museum Edition page: quotes must be copied from the hosted book, no dashes, no credit talk."""
import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def norm(t):
    return re.sub(r'\s+', ' ', t)


class MuseumAboutText(unittest.TestCase):
    def test_every_page_has_text_and_quotes_are_verbatim(self):
        data = json.loads((ROOT / 'data/museum-editions.json').read_text(encoding='utf-8'))['editions']
        for m in data:
            wid = m['workId']
            self.assertTrue(m.get('aboutArt') and m.get('aboutText') and m.get('aboutQuotes'), wid)
            book = norm((ROOT / 'data/texts' / (m['editionId'] + '.txt')).read_text(encoding='utf-8'))
            for q in m['aboutQuotes']:
                self.assertGreaterEqual(len(q), 25, wid)
                self.assertIn(norm(q), book, wid + ': ' + q)
                self.assertIn('\u201c' + q + '\u201d', m['aboutText'], wid)
            for k in ('aboutArt', 'aboutText'):
                s = m[k]
                self.assertNotRegex(s, '[\u2013\u2014!]', wid)
                self.assertNotRegex(s.lower(), r'open access|public domain|licen[sc]e|cc0', wid)

    def test_wording_varies(self):
        data = json.loads((ROOT / 'data/museum-editions.json').read_text(encoding='utf-8'))['editions']
        starts = [' '.join(m['aboutText'].split()[:2]) for m in data]
        for s in set(starts):
            self.assertLessEqual(starts.count(s), 3, s)


if __name__ == '__main__':
    unittest.main()
