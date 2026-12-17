"""Atrium catalog: the published data keeps its promises.

Run from atrium/: python3 -m unittest discover -s tests
These read dist/data/*.json as committed, so they also guard against a bad rebuild.
"""
import json
import os
import re
import sqlite3
import unittest

ATRIUM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ATRIUM, 'dist', 'data')
NS = re.compile(r'^(bc|denz|lect|fig|bossuet|prdl|quiz|app|col):[a-z]+/?')


def load(name):
    with open(os.path.join(DATA, name), encoding='utf-8') as f:
        return json.load(f)


class Catalog(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load('catalog.json')
        cls.legacy = load('legacy.json')
        cls.passages = load('passages.json')
        cls.works = {w['id']: w for w in cls.cat['works']}
        cls.persons = {p['id']: p for p in cls.cat['persons']}

    def test_schema_version(self):
        self.assertEqual(self.cat['schema'], 'atrium-catalog/1')

    def test_ids_are_unique_and_namespaced(self):
        ids = [w['id'] for w in self.cat['works']] + [p['id'] for p in self.cat['persons']]
        self.assertEqual(len(ids), len(set(ids)))
        eds = [e['id'] for w in self.cat['works'] for e in w['editions']]
        self.assertEqual(len(eds), len(set(eds)), 'edition ids must be unique')
        for i in ids + eds:
            self.assertRegex(i, NS)

    def test_twenty_six_collections(self):
        self.assertEqual([c['code'] for c in self.cat['collections']], [chr(c) for c in range(65, 91)])
        for w in self.cat['works']:
            for code in w['collections']:
                self.assertIn(code, w['placement'], f'{w["id"]}: every placement names its rule')

    def test_hosted_editions_have_a_checksum_and_basis(self):
        for w in self.cat['works']:
            for e in w['editions']:
                r = e['rights']
                self.assertIn(r['hosting'], ('hosted', 'link'))
                self.assertTrue(r['decidedBy'])
                if r['hosting'] == 'hosted':
                    self.assertRegex(e['text']['sha256'], r'^[0-9a-f]{64}$')
                    self.assertTrue(e['text']['url'].startswith('https://'))
                    self.assertIn(r['basis'], ('pd-date', 'pd-nonrenewal', 'open-licence', 'permission'))

    def test_sources_are_https(self):
        for w in self.cat['works']:
            for e in w['editions']:
                if e.get('source'):
                    self.assertTrue(e['source'].startswith('https://'), e['id'])

    def test_people_resolve(self):
        for w in self.cat['works']:
            for pid in w['personIds']:
                self.assertIn(pid, self.persons, w['id'])
        for p in self.cat['persons']:
            if p.get('sameAs'):
                self.assertIn(p['sameAs'], self.persons)

    def test_legacy_addresses_resolve(self):
        passages = {p[0] for p in self.passages}
        traditions = {t['id'] for t in self.cat['traditions']}
        apps = {a['id'] for a in self.cat['apps']}
        for old, new in self.legacy.items():
            ok = (new in self.works or new in self.persons or new in passages or new in traditions or new in apps
                  or new.startswith('read/') or new.startswith('quiz:question/'))
            self.assertTrue(ok, f'{old} -> {new}')

    def test_prototype_hashes_are_covered(self):
        for old in ('w-confessions', 'a-thomas-aquinas', 'd-1839', 'app0', 'app3', 'book0'):
            self.assertIn(old, self.legacy)

    def test_liturgical_texts_from_lectionarium(self):
        books = [w for w in self.cat['works'] if w['source'] == 'lect']
        self.assertGreaterEqual(len(books), 20)
        for w in books:
            self.assertEqual(w['kind'], 'liturgy')
            self.assertIn('Y', w['collections'])
            self.assertFalse(w['title'].startswith('http'), w['id'])
            e = w['editions'][0]
            self.assertTrue(e['source'].startswith('https://') and e['rights']['statement'])

    def test_search_index_matches_the_catalog(self):
        meta_path = os.path.join(DATA, 'search', 'meta.json')
        if not os.path.exists(meta_path):
            self.skipTest('the search index is built by tools/build_search.py')
        meta = load('search/meta.json')
        hosted = {e['id']: e['text']['sha256'] for w in self.cat['works'] for e in w['editions'] if e['rights']['hosting'] == 'hosted'}
        self.assertEqual(dict(zip(meta['editions'], meta['sha256'])), hosted, 'rebuild the search index after the hosted texts change')
        for word in ('grace', 'church', 'faith', 'sin'):
            self.assertNotIn(word, meta['stop'])
            shard = load(f'search/{word[:2]}.json')
            self.assertIn(word, shard, f'{word} must be searchable')

    def test_database_builds(self):
        db_path = os.path.join(ATRIUM, 'build', 'atrium.db')
        if not os.path.exists(db_path):
            self.skipTest('build/atrium.db is built by build_catalog.py --db')
        db = sqlite3.connect(db_path)
        self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(), [])
        self.assertEqual(db.execute('SELECT count(*) FROM work').fetchone()[0], len(self.cat['works']))


if __name__ == '__main__':
    unittest.main()
