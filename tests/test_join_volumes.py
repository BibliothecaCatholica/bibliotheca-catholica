"""Joined volumes (December 20, 2026): tools/join_volumes.py makes one edition of a work hosted as several volumes. The
joined text holds each volume's text between its markers, byte for byte and in order; the volumes stay as retired
editions that point to it, or to the corrected edition that replaces it."""
import hashlib, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import join_volumes as JV  # noqa: E402

LIB = json.loads((ROOT / 'data/library.json').read_text())


class JoinVolumes(unittest.TestCase):
    def test_every_volume_is_in_the_joined_text_unchanged_and_in_order(self):
        for work_id, spec in JV.JOINS.items():
            work = next(w for w in LIB['works'] if w['id'] == work_id)
            eds = {e['id']: e for e in work['editions']}
            new = eds[spec['new']]
            # the live edition is the joined one, or a corrected edition that replaces it (the joined text itself never changes)
            live = work['editions'][0]['id']
            self.assertIn(live, (spec['new'], (new.get('retired') or {}).get('replacedBy')))
            joined = (ROOT / new['text']).read_text(encoding='utf-8')
            record = json.loads((ROOT / ('data/sources/%s.json' % spec['new'])).read_text())
            self.assertEqual([v['edition'] for v in record['volumes']], spec['volumes'])
            at, words = 0, 0
            for vid, v in zip(spec['volumes'], record['volumes']):
                e = eds[vid]
                self.assertEqual(e['retired']['replacedBy'], live, vid)
                raw = (ROOT / e['text']).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), v['sha256'], vid)
                t = raw.decode('utf-8')
                body = t[JV.START.search(t).end():JV.END.search(t).start()].strip('\n')
                self.assertEqual(hashlib.sha256(body.encode('utf-8')).hexdigest(), v['bodySha256'], vid)
                at = joined.index(body, at) + len(body)  # raises if the volume is not there, whole and after the one before
                words += len(body.split())
            inner = joined[JV.START.search(joined).end():JV.END.search(joined).start()]
            self.assertEqual(len(inner.split()), words, 'the joined text adds no word')


if __name__ == '__main__':
    unittest.main()
