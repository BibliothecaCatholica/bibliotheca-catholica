#!/usr/bin/env python3
"""The score a job reports for its own book.

A job runner that reads "the lowest score among the score files written during the job" reports another book's
number whenever a second run writes into the same folder in that time. This reads the spec the job measured and
looks only at the score files of that spec's own editions (DIR/<edition>.json, as `transcribe_scan.py --measure`
writes them), and checks that each file names the edition it is filed under.

    python3 tools/measure_key.py SPEC.json DIR [--edition ED] [--newer FILE]

Prints the lowest read rate of those editions as a percentage and the lines taken from the third OCR, tab
separated, e.g. "88.21%\t4055". Exits 1, saying why on stderr, if an edition has no score file, a file names a
different edition, or (with --newer) a file is older than FILE, which means this run did not write it.
"""
import argparse, json, sys
from pathlib import Path


class Mismatch(Exception):
    pass


def editions(spec, only=None):
    eds = [e['edition'] for e in json.loads(Path(spec).read_text())]
    if only is not None:
        if eds.count(only) != 1:
            raise Mismatch(f'edition {only} is not in the spec exactly once')
        eds = [only]
    if not eds:
        raise Mismatch('the spec names no edition')
    return eds


def own_records(spec, measure_dir, only=None, newer=None):
    """[(edition, record)] for the spec's editions, each read from its own file and nowhere else."""
    floor = Path(newer).stat().st_mtime if newer else None
    out = []
    for ed in editions(spec, only):
        p = Path(measure_dir) / f'{ed}.json'
        if not p.is_file():
            raise Mismatch(f'no score file for {ed} in {measure_dir}')
        if floor is not None and p.stat().st_mtime < floor:
            raise Mismatch(f'the score file for {ed} is older than this run')
        rec = json.loads(p.read_text())
        if rec.get('edition') != ed:
            raise Mismatch(f"{p.name} names edition {rec.get('edition')!r}, not {ed}")
        if not isinstance(rec.get('readGate', {}).get('readRate'), (int, float)):
            raise Mismatch(f'the score file for {ed} has no read rate')
        out.append((ed, rec))
    return out


def third_ocr_lines(rec):
    """Lines taken from the third OCR, wherever the record keeps its line choices."""
    n = 0
    stack = [rec]
    while stack:
        v = stack.pop()
        if isinstance(v, dict):
            lc = v.get('lineChoices')
            if isinstance(lc, dict):
                n += lc.get('unlimited-ocr') or 0
            stack.extend(v.values())
        elif isinstance(v, list):
            stack.extend(v)
    return n


def key_number(records):
    low = min(rec['readGate']['readRate'] for _, rec in records)
    return f'{round(low * 100, 2):g}%', sum(third_ocr_lines(rec) for _, rec in records)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('spec')
    ap.add_argument('measure_dir')
    ap.add_argument('--edition', help='one entry of a multi-part spec')
    ap.add_argument('--newer', metavar='FILE', help='fail if a score file is older than FILE')
    a = ap.parse_args(argv)
    try:
        pct, lines = key_number(own_records(a.spec, a.measure_dir, a.edition, a.newer))
    except Mismatch as e:
        print(e, file=sys.stderr)
        return 1
    print(f'{pct}\t{lines}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
