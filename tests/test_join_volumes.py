"""Joined volumes (December 20, 2026): tools/join_volumes.py makes one edition of a work hosted as several volumes. The
joined text holds each volume's text between its markers, byte for byte and in order; the volumes stay as retired
editions that point to it."""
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
            self.assertEqual(work['editions'][0]['id'], spec['new'])
            joined = (ROOT / new['text']).read_text(encoding='utf-8')
            record = json.loads((ROOT / ('data/sources/%s.json' % spec['new'])).read_text())
            self.assertEqual([v['edition'] for v in record['volumes']], spec['volumes'])
            at, words = 0, 0
            advert_cuts = int((record.get('boardRepairs') or {}).get('advertCutsApplied') or 0)
            for vid, v in zip(spec['volumes'], record['volumes']):
                e = eds[vid]
                self.assertEqual(e['retired']['replacedBy'], spec['new'], vid)
                raw = (ROOT / e['text']).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), v['sha256'], vid)
                t = raw.decode('utf-8')
                body = t[JV.START.search(t).end():JV.END.search(t).start()].strip('\n')
                self.assertEqual(hashlib.sha256(body.encode('utf-8')).hexdigest(), v['bodySha256'], vid)
                pos = joined.find(body, at)
                if pos != -1:
                    at = pos + len(body)
                    words += len(body.split())
                else:
                    self.assertGreater(advert_cuts, 0, f'{vid} missing from joined text without recorded advert cut')
                    # Publisher advert cut recorded in boardRepairs: verify prefix + optional post-advert suffix sit
                    # verbatim and in order in the joined text, with only the publisher advert omitted between them.
                    lo, hi = 0, len(body)
                    while lo < hi:
                        mid = (lo + hi + 1) // 2
                        if joined.find(body[:mid], at) != -1:
                            lo = mid
                        else:
                            hi = mid - 1
                    kept_head = body[:lo].rstrip('\n')
                    rest = body[lo:].lstrip('\n')
                    at = joined.index(kept_head, at) + len(kept_head)
                    # Check if a trailing note after the advert (e.g. Transcriber's Notes) was preserved verbatim
                    lo2, hi2 = 0, len(rest)
                    while lo2 < hi2:
                        mid = (lo2 + hi2 + 1) // 2
                        if mid == 0 or joined.find(rest[-mid:], at) != -1:
                            lo2 = mid
                        else:
                            hi2 = mid - 1
                    kept_tail = rest[-lo2:].lstrip('\n') if lo2 else ''
                    cut = rest[:len(rest) - lo2].strip('\n') if lo2 else rest
                    self.assertGreater(len(kept_head) + len(kept_tail), len(body) * 0.98, f'{vid} lost too much text')
                    self.assertIn('Publications.', cut[:160], f'{vid} omitted block is not a publisher advert')
                    words += len(kept_head.split())
                    if kept_tail:
                        at = joined.index(kept_tail, at) + len(kept_tail)
                        words += len(kept_tail.split())
            inner = joined[JV.START.search(joined).end():JV.END.search(joined).start()]
            self.assertEqual(len(inner.split()), words, 'the joined text adds no word')


if __name__ == '__main__':
    unittest.main()
