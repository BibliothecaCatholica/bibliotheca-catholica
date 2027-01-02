"""The Athanasian Creed and the old Latin forms of the Nicene Creed, from Schaff, The Creeds of Christendom, vol. II (1878):
excerpts of one scan, corrected against the page images with every correction logged (docs/research/creeds-2027-01/)."""
import csv, hashlib, io, json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import parallel_text as pt  # noqa: E402

LA, EN, NI = 'schaff-creeds2-athanasian-la', 'schaff-creeds2-athanasian-en', 'schaff-creeds2-nicene-la'
LEDGERS = ROOT / 'docs/research/creeds-2027-01'


def text(eid):
    return (ROOT / 'data/texts' / (eid + '.txt')).read_text(encoding='utf-8')


def record(eid):
    return json.loads((ROOT / 'data/sources' / (eid + '.json')).read_text())


class Creeds(unittest.TestCase):
    def test_records_name_the_printing_the_scan_and_the_ledger(self):
        for eid in (LA, EN, NI):
            r = record(eid)
            self.assertEqual(r['kind'], 'public-domain-text')
            self.assertEqual(r['iaWitness']['identifier'], 'creedsofchristen02scha')
            self.assertEqual(r['iaWitness']['year'], 1878)
            self.assertIn('Harper & Brothers, 1878', r['printBasis'])
            self.assertEqual(r['sha256'], hashlib.sha256((ROOT / 'data/texts' / (eid + '.txt')).read_bytes()).hexdigest())
            rows = list(csv.reader(io.StringIO((ROOT / r['ledger']).read_text(encoding='utf-8'))))[1:]
            logged = [x for x in rows if x[0] != 'reading text'] if eid == EN else rows
            self.assertEqual(len(logged), r['corrections'], eid)  # every correction the record counts is in the ledger
            self.assertIn('%d corrections' % r['corrections'], r['collation'])
            self.assertIn('%d corrections' % r['corrections'], text(eid))

    def test_forty_four_verses_stand_side_by_side(self):
        al = json.loads((ROOT / 'data/parallel' / (EN + '.json')).read_text())
        self.assertEqual(al['kind'], 'facing')
        self.assertEqual(al['latin']['path'], '/data/texts/%s.txt' % LA)
        self.assertNotIn('translation', al['latin'])  # neither text is a translation of ours
        self.assertEqual(len(al['pairs']), 44)
        en, la = pt.blocks(text(EN)), pt.blocks(text(LA))
        for n, ((a,), (b,)) in enumerate(al['pairs'], 1):
            self.assertTrue(en[a].startswith('%d. ' % n) and la[b].startswith('%d. ' % n), n)
        self.assertTrue(la[al['pairs'][0][1][0]].startswith('1. Quicunque vult salvus esse'))
        self.assertTrue(en[al['pairs'][0][0][0]].startswith('1. Whosoever will be saved'))

    def test_a_missing_or_misnumbered_verse_fails_the_build(self):
        cfg, raw = pt.EDITIONS[EN], (ROOT / 'data/texts' / (EN + '.txt')).read_bytes()
        with self.assertRaises(SystemExit):
            pt.build_facing(EN, cfg, raw.replace(b'\n\n44. ', b' '))
        with self.assertRaises(SystemExit):
            pt.build_facing(EN, cfg, raw.replace(b'\n\n7. ', b'\n\n8. ', 1))

    def test_english_reading_text_leaves_out_the_bracketed_alternatives_and_says_so(self):
        body = text(EN).split('*** START OF THE HOSTED TEXT ***')[1]
        self.assertNotIn('[', body)
        printed = json.loads((LEDGERS / 'athanasian-english-as-printed.json').read_text())
        self.assertEqual(len(printed), 44)
        self.assertEqual(sum('[' in v for v in printed.values()), record(EN)['bracketsLeftOut'])
        lib = json.loads((ROOT / 'data/library.json').read_text())
        e = next(e for w in lib['works'] if w['id'] == 'athanasian-creed' for e in w['editions'] if e['id'] == EN)
        self.assertIn('square brackets', e['note'])
        self.assertIn('leaves them out', e['note'])

    def test_nicene_latin_has_both_forms_and_no_filioque(self):
        body = text(NI).split('*** START OF THE HOSTED TEXT ***')[1]
        self.assertIn('Eos autem qui dicunt', body)       # the anathema of 325
        self.assertIn('ex Patre procedentem, cum Patre et Filio adorandum', body)  # 381
        self.assertNotIn('Filioque', body.replace('does not have the word Filioque', ''))


if __name__ == '__main__':
    unittest.main()
