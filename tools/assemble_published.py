#!/usr/bin/env python3
"""Assemble data/pdfs.json, data/r2-manifest.json and docs/R2-INVENTORY.md from data/published/*.json."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import r2_inventory  # noqa: E402

HEADER = ['note', 'bucket', 'publicBase', 'freeTierBytes', 'batchTargetBytes', 'keyScheme', 'snapshot']


def assemble(src):
    """Return {relative path: text} for the three generated files."""
    src = Path(src)
    meta = json.loads((src / '_meta.json').read_text())
    pdfs, items = {}, []
    for p in sorted(src.glob('*.json')):
        if p.name == '_meta.json':
            continue
        s = json.loads(p.read_text())
        if 'pdf' in s:
            pdfs[p.stem] = s['pdf']
        if 'r2' in s:
            assert s['r2']['slug'] == p.stem, p.name
            items.append((s['seq'], s['r2']['slug'], s['r2']))
    items = [t[2] for t in sorted(items, key=lambda t: (t[0], t[1]))]
    # Rule (asserted against the tracked file by --check): one batch per distinct item['batch'],
    # names sorted, slugs in item order, bytes = sum of every file's `bytes`; unbatched items are in no batch.
    batches = {}
    for it in items:
        if it.get('batch'):
            b = batches.setdefault(it['batch'], {'items': [], 'bytes': 0})
            b['items'].append(it['slug'])
            b['bytes'] += sum(f['bytes'] for f in it['files'])
    batches = dict(sorted(batches.items()))
    m = {k: meta[k] for k in HEADER}
    m.update(items=items, excluded=meta['excluded'], batches=batches)
    return m, {'note': meta['pdfsNote'], 'pdfs': dict(sorted(pdfs.items()))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out-dir', default=str(ROOT))
    ap.add_argument('--src', default=str(ROOT / 'data/published'))
    ap.add_argument('--check', action='store_true', help='compare with the tracked files; exit 1 on any difference')
    a = ap.parse_args(argv)
    m, pdfs = assemble(a.src)
    import tempfile
    tmp = tempfile.TemporaryDirectory() if a.check else None
    out = Path(tmp.name) if tmp else Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'data').mkdir(exist_ok=True)
    (out / 'docs').mkdir(exist_ok=True)
    (out / 'data/pdfs.json').write_text(json.dumps(pdfs, indent=1, sort_keys=True) + '\n')
    (out / 'data/r2-manifest.json').write_text(json.dumps(m, indent=1, ensure_ascii=False) + '\n')
    r2_inventory.DOC = out / 'docs/R2-INVENTORY.md'
    r2_inventory.write_doc(m)
    if a.check:
        bad = [f for f in ('data/pdfs.json', 'data/r2-manifest.json', 'docs/R2-INVENTORY.md')
               if (out / f).read_bytes() != (ROOT / f).read_bytes()]
        for f in bad:
            print('differs:', f)
        return 1 if bad else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
