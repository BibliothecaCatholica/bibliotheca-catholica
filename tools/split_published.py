#!/usr/bin/env python3
"""Split data/pdfs.json, data/r2-manifest.json into one shard per edition under data/published/."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = ['note', 'bucket', 'publicBase', 'freeTierBytes', 'batchTargetBytes', 'keyScheme', 'snapshot']


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=1, sort_keys=False, ensure_ascii=False) + '\n')


def main(root=ROOT):
    root = Path(root)
    out = root / 'data/published'
    out.mkdir(exist_ok=True)
    pdfs = json.loads((root / 'data/pdfs.json').read_text())
    m = json.loads((root / 'data/r2-manifest.json').read_text())
    shards = {}
    for seq, it in enumerate(m['items']):
        assert it['slug'] not in shards, it['slug']
        shards[it['slug']] = {'r2': it, 'seq': seq}
    for eid, rec in pdfs['pdfs'].items():
        shards.setdefault(eid, {})['pdf'] = rec
    for sid, s in shards.items():
        assert not sid.startswith('_')
        dump(out / f'{sid}.json', {k: s[k] for k in ('pdf', 'r2', 'seq') if k in s})
    meta = {k: m[k] for k in HEADER}
    meta['excluded'] = m['excluded']
    meta['pdfsNote'] = pdfs['note']
    dump(out / '_meta.json', meta)
    print(f'{len(shards)} shards + _meta.json')


if __name__ == '__main__':
    sys.exit(main())
