"""Parallel (Latin beside English) texts: tools/parallel_text.py. The English TXT never changes; the Latin comes only from
the pinned original, minus the Glossa notes and brackets; every verse is paired exactly once."""
import gzip, hashlib, json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import parallel_text as pt  # noqa: E402

EID = 'ebible-dra-wisdom'


class ParallelText(unittest.TestCase):
    def setUp(self):
        self.align = json.loads((ROOT / 'data/parallel' / (EID + '.json')).read_text())
        self.en_raw = (ROOT / 'data/texts' / (EID + '.txt')).read_bytes()
        self.la_raw = (ROOT / 'data/parallel/texts' / (EID + '-la.txt')).read_bytes()
        self.en = pt.blocks(self.en_raw.decode('utf-8-sig'))
        self.la = pt.blocks(self.la_raw.decode('utf-8'))

    def test_checksums_bound(self):
        self.assertEqual(self.align['sha256'], hashlib.sha256(self.en_raw).hexdigest())
        self.assertEqual(self.align['latin']['sha256'], hashlib.sha256(self.la_raw).hexdigest())

    def test_pinned_original_matches_record(self):
        rec = json.loads((ROOT / 'data/parallel/sources/ebible-latVUC-45-WIS.json').read_text())
        raw = gzip.decompress((ROOT / 'data/parallel/sources/ebible-latVUC-45-WIS.usfm.gz').read_bytes())
        self.assertEqual(rec['sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(rec['rightsBasis'], 'pd-date')
        self.assertTrue(rec['sourceNotice'])

    def test_every_verse_paired_once_and_numbers_agree(self):
        pairs = self.align['pairs']
        self.assertEqual(len(pairs), 439)
        self.assertEqual(len({a for a, _ in pairs}), len(pairs))
        self.assertEqual(len({b for _, b in pairs}), len(pairs))
        for (a, b), (c, v) in zip(pairs, self.align['refs']):
            self.assertTrue(self.en[a].startswith('%d ' % v), (a, v))
            self.assertTrue(self.la[b].startswith('%d ' % v), (b, v))

    def test_latin_text_is_the_original_minus_notes_and_brackets(self):
        raw = gzip.decompress((ROOT / 'data/parallel/sources/ebible-latVUC-45-WIS.usfm.gz').read_bytes()).decode('utf-8-sig')
        verses, notes, brackets = pt.latin_verses(raw)
        self.assertEqual((notes, brackets), (143, 68))
        words = lambda t: re.findall(r'\w+', t)
        rebuilt = [b.split(' ', 1)[1] for b, (_, _) in zip((self.la[b] for _, b in self.align['pairs']), self.align['refs'])]
        self.assertEqual([words(t) for t in rebuilt], [words(verses[tuple(r)]) for r in self.align['refs']])
        for t in rebuilt:
            self.assertNotIn('\\f', t)
            self.assertNotRegex(t, r'[\[\]]')

    def test_english_text_is_not_edited_by_the_tool(self):
        # The tool only reads the English TXT; a rebuild must leave it, and the library's pinned checksum, as they are.
        lib = json.loads((ROOT / 'data/library.json').read_text())
        eds = [e for w in lib['works'] for e in w['editions'] if e['id'] == EID]
        self.assertEqual(eds[0]['sha256'], hashlib.sha256(self.en_raw).hexdigest())

    def test_check_passes(self):
        pt.run(True)


if __name__ == '__main__':
    unittest.main()
