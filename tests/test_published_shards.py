"""data/published/*.json shards are the source of truth for data/pdfs.json, data/r2-manifest.json and docs/R2-INVENTORY.md."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import assemble_published as A  # noqa: E402
import published  # noqa: E402

SRC = ROOT / 'data/published'


class ShardTests(unittest.TestCase):
    def tmp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        out = Path(d.name) / 'published'
        shutil.copytree(SRC, out)
        return out

    def test_shards_parse_and_have_unique_slug_and_seq(self):
        meta, shards = published.read_shards()
        self.assertGreater(len(shards), 600)
        seqs = [s['seq'] for s in shards.values() if 'r2' in s]
        self.assertEqual(len(seqs), len(set(seqs)))
        for slug, s in shards.items():
            self.assertEqual(s['r2']['slug'] if 'r2' in s else slug, slug)
        self.assertFalse([p for p in SRC.glob('*.json') if p.stem != '_meta' and p.stem.startswith('_')])

    def test_assembled_manifest_is_consistent(self):
        m = published.load_manifest()
        self.assertEqual(len({it['slug'] for it in m['items']}), len(m['items']))
        for b in m['batches'].values():
            self.assertLessEqual(b['bytes'], m['batchTargetBytes'])

    def test_assembler_check_reproduces_the_files(self):
        r = subprocess.run([sys.executable, str(ROOT / 'tools/assemble_published.py')], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        r = subprocess.run([sys.executable, str(ROOT / 'tools/assemble_published.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_fake_shard_appears_in_the_output(self):
        src = self.tmp()
        m0, p0 = published.assemble(src)
        it = copy.deepcopy(m0['items'][0])
        it.update(slug='zz-fake-edition', batch='batch-3', title='Zz Fake Edition')
        for f in it['files']:
            f['bytes'] = 1
        published.dump(src / 'zz-fake-edition.json', {'pdf': {'key': 'pdf/x', 'url': 'u', 'sha256': 'a', 'size': 1, 'epubSha256': 'b'}, 'r2': it, 'seq': 10**6})
        m, p = published.assemble(src)
        self.assertEqual(m['items'][-1]['slug'], 'zz-fake-edition')
        self.assertIn('zz-fake-edition', m['batches']['batch-3']['items'])
        self.assertIn('zz-fake-edition', p['pdfs'])
        out = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, out)
        self.assertEqual(A.main(['--src', str(src), '--out-dir', str(out)]), 0)
        self.assertIn('zz-fake-edition', json.loads((out / 'data/r2-manifest.json').read_text())['batches']['batch-3']['items'])
        self.assertIn('Zz Fake Edition', (out / 'docs/R2-INVENTORY.md').read_text())

    def test_save_writes_only_changed_shards_and_numbers_new_items(self):
        src = self.tmp()
        m = published.load_manifest(src)
        self.assertEqual(published.save_manifest(m, src), [])
        self.assertEqual(published.save_pdfs(published.load_pdfs(src), src), [])
        m['items'][3]['priorityReason'] = 'changed'
        new = copy.deepcopy(m['items'][0])
        new['slug'] = 'zz-new'
        m['items'].append(new)
        seq = max(s['seq'] for s in published.read_shards(src)[1].values() if 'r2' in s)
        self.assertEqual(sorted(published.save_manifest(m, src)), sorted([m['items'][3]['slug'], 'zz-new']))
        self.assertEqual(published.read_shards(src)[1]['zz-new']['seq'], seq + 1)

    def test_assembler_fails_loudly(self):
        for name, break_it in {
            'malformed': lambda s: next(s.glob('a*.json')).write_text('{not json'),
            'missing meta': lambda s: (s / '_meta.json').unlink(),
            'wrong slug': lambda s: published.dump(s / 'zz.json', {'r2': {'slug': 'other', 'files': [{'bytes': 1}]}, 'seq': 10**6}),
            'duplicate seq': lambda s: self._dup(s),
            'batch over target': lambda s: self._big(s),
        }.items():
            with self.subTest(name):
                src = self.tmp()
                break_it(src)
                r = subprocess.run([sys.executable, str(ROOT / 'tools/assemble_published.py'), '--src', str(src), '--check'], capture_output=True, text=True)
                self.assertEqual(r.returncode, 1)
                self.assertIn('assemble_published:', r.stderr)

    def _dup(self, src):
        shards = published.read_shards(src)[1]
        a, b = [k for k, s in shards.items() if 'r2' in s][:2]
        s = shards[b]
        s['seq'] = shards[a]['seq']
        published.dump(src / f'{b}.json', s)

    def _big(self, src):
        slug, s = next((k, s) for k, s in published.read_shards(src)[1].items() if s.get('r2', {}).get('batch'))
        s['r2']['files'][0]['bytes'] = 10**11
        published.dump(src / f'{slug}.json', s)


if __name__ == '__main__':
    unittest.main()
