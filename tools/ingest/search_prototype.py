#!/usr/bin/env python3
"""Hybrid search prototype over passage sets (docs/architecture/hybrid-search.md).

Three outputs from the same passage sets, all filtered by the license gate's decision first:

1. `pagefind_records()`: records for Pagefind's Node API (`index.addCustomRecord`), content = `normalized_text`, with
   filters for author, language, collection, and license tier. Pagefind finds candidates by term.
2. `exact_phrase()`: the second stage, which keeps only passages whose `normalized_text` holds the normalized query
   as a whole-word phrase. In the browser this check runs on the fragments Pagefind returns.
3. `embedding_records()`: JSONL rows for a vector index (id, the text to embed, and the same filter payload). No
   model is called here; the doc compares where vectors could be computed and served.

    python3 tools/ingest/search_prototype.py .ingest/catholiccorpus/public --phrase "in principio erat verbum"
    python3 tools/ingest/search_prototype.py .ingest/catholiccorpus/public --pagefind out.json --embeddings out.jsonl
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ingest import normalize as N  # noqa: E402

FILTER_KEYS = ('author', 'language', 'collection', 'license_tier')


def load_sets(paths):
    for p in paths:
        p = Path(p)
        for f in sorted(p.glob('*.json')) if p.is_dir() else [p]:
            if f.name != 'audit-manifest.json':
                yield json.loads(f.read_text())


def searchable(ps, include_quarantine=False):
    d = ps['provenance']['gate_decision']
    return d == 'admit' or (include_quarantine and d == 'quarantine')


def filters_for(ps):
    w, prov = ps['witness'], ps['provenance']
    vals = {'author': w.get('author'), 'language': w.get('language'), 'collection': w.get('collection'),
            'license_tier': prov.get('license_tier')}
    return {k: [str(v)] for k, v in vals.items() if v}


def pagefind_records(sets, base_url='/corpus/', include_quarantine=False):
    out = []
    for ps in sets:
        if not searchable(ps, include_quarantine):
            continue
        w, f = ps['witness'], filters_for(ps)
        for p in ps['passages']:
            out.append({
                'url': f'{base_url}{w["witness_id"]}/#{p["ref"]}',
                'content': p['normalized_text'],
                'language': 'und',   # an unknown language: one index, no stemmer, so normalized terms match as typed
                'meta': {'title': w.get('title') or w['witness_id'], 'ref': p['ref'], 'passage_id': p['passage_id'],
                         'excerpt': p['display_text'][:300],
                         'attribution': ps['provenance'].get('attribution_text') or ''},
                'filters': f,
            })
    return out


def _phrase_re(query):
    q = N.normalize(query)
    return re.compile(r'(?:^| )' + re.escape(q) + r'(?: |$)') if q else None


def exact_phrase(sets, query, filters=None, include_quarantine=False, limit=50):
    """Passages whose normalized text holds the normalized query as a whole-word phrase, with optional filters
    ({key: value or [values]})."""
    rx = _phrase_re(query)
    if not rx:
        return []
    want = {k: set([v] if isinstance(v, str) else v) for k, v in (filters or {}).items()}
    hits = []
    for ps in sets:
        if not searchable(ps, include_quarantine):
            continue
        f = filters_for(ps)
        if any(not (set(f.get(k, [])) & vs) for k, vs in want.items()):
            continue
        for p in ps['passages']:
            if rx.search(p['normalized_text']):
                hits.append({'passage_id': p['passage_id'], 'display_text': p['display_text'], 'filters': f,
                             'attribution': ps['provenance'].get('attribution_text')})
                if len(hits) >= limit:
                    return hits
    return hits


def embedding_records(sets, include_quarantine=False):
    for ps in sets:
        if not searchable(ps, include_quarantine):
            continue
        payload = {k: v[0] for k, v in filters_for(ps).items()}
        for p in ps['passages']:
            yield {'id': p['passage_id'], 'text': p['display_text'], 'sha256': p['sha256'],
                   'payload': {**payload, 'witness_id': ps['witness']['witness_id'], 'work_id': ps['witness']['work_id']}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('paths', nargs='+', help='passage-set files or directories')
    ap.add_argument('--phrase')
    ap.add_argument('--filter', action='append', default=[], help='key=value, e.g. language=la')
    ap.add_argument('--pagefind', help='write Pagefind custom records (JSON) here')
    ap.add_argument('--embeddings', help='write embedding records (JSONL) here')
    ap.add_argument('--include-quarantine', action='store_true')
    args = ap.parse_args(argv)
    sets = list(load_sets(args.paths))
    if args.phrase:
        flt = dict(f.split('=', 1) for f in args.filter)
        for h in exact_phrase(sets, args.phrase, flt, args.include_quarantine):
            print(f'{h["passage_id"]}: {h["display_text"][:160]}')
    if args.pagefind:
        Path(args.pagefind).write_text(json.dumps(pagefind_records(sets, include_quarantine=args.include_quarantine),
                                                  ensure_ascii=False) + '\n')
    if args.embeddings:
        with open(args.embeddings, 'w') as fh:
            for r in embedding_records(sets, args.include_quarantine):
                fh.write(json.dumps(r, ensure_ascii=False) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
