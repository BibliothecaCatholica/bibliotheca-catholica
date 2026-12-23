#!/usr/bin/env python3
"""Assemble data/pdfs.json, data/r2-manifest.json and docs/R2-INVENTORY.md from data/published/*.json.

These three files are git-ignored build outputs (data/epubs.json and data/epubs.js are written by tools/build_epub.py --publish).
Exits non-zero, with a message, on a malformed or missing shard, a duplicate seq or slug, or a batch total over its limit.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import published  # noqa: E402
import r2_inventory  # noqa: E402

FILES = ('data/pdfs.json', 'data/r2-manifest.json', 'docs/R2-INVENTORY.md')


def assemble(src):
    return published.assemble(src)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out-dir', default=str(ROOT))
    ap.add_argument('--src', default=str(published.SRC))
    ap.add_argument('--check', action='store_true', help='assemble into a temp dir and compare with the files on disk; exit 1 on any difference')
    a = ap.parse_args(argv)
    try:
        m, pdfs = published.assemble(a.src)
    except published.ShardError as e:
        print(f'assemble_published: {e}', file=sys.stderr)
        return 1
    tmp = tempfile.TemporaryDirectory() if a.check else None
    out = Path(tmp.name) if tmp else Path(a.out_dir)
    (out / 'data').mkdir(parents=True, exist_ok=True)
    (out / 'docs').mkdir(exist_ok=True)
    (out / FILES[0]).write_text(json.dumps(pdfs, indent=1, sort_keys=True) + '\n')
    (out / FILES[1]).write_text(json.dumps(m, indent=1, ensure_ascii=False) + '\n')
    r2_inventory.write_doc(m, out / FILES[2])
    if a.check:
        bad = [f for f in FILES if not (ROOT / f).is_file() or (out / f).read_bytes() != (ROOT / f).read_bytes()]
        for f in bad:
            print('differs or missing:', f)
        return 1 if bad else 0
    print(f'assembled {len(m["items"])} items, {len(pdfs["pdfs"])} PDFs from {a.src}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
