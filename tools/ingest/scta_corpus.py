#!/usr/bin/env python3
"""SCTA adapter: the Scholastic Commentaries and Texts Archive corpus (scta/scta-corpus on Hugging Face).

Layout at release 2026.10 (`manifest.json` lists every file with its SHA-256):

    data/texts/<toplevel>.csv                            id,text,topLevel: one row per paragraph (SCTA "block")
    data/ancestors/<toplevel>_pid_level_ancestor_map.csv  pid,...,ancestor,order,structureType,level,longTitle,author,authorTitle
    data/expressionTypes/<toplevel>_expressionTypes_map.csv

Mapping into docs/architecture/parallel-text-schema.md:
- one witness per top-level expression: `witness_id` and `work_id` `scta.<toplevel>`, language `la`;
- one passage per paragraph: `ref` is SCTA's own paragraph id (`ref_scheme: scta-pid`), stable across releases and
  resolvable at https://scta.info/resource/<pid>; SCTA's temporary "tmp:..." ids are kept as `source_id`, made
  colon-free for the ref, and flagged `scta-temporary-ids` (they are not stable); `structure` keeps the ancestor chain (level, SCTA id, order,
  type, title) from the collection down to the item, so a reader can cite "Pars 1, Tractatus 1, Prologus";
- `display_text` is SCTA's paragraph text as released, which has its punctuation stripped already (flagged
  `punctuation-stripped-upstream`): it reads, but it is not a diplomatic transcription;
- provenance per file from the release manifest (path, size, SHA-256, verified against the fetched bytes).

The dataset is CC BY-NC-SA 4.0 as a whole (its card and its manifest say so), so every unit is quarantined: written
only with --include-quarantine, to `quarantine/`, with `public_build: false`. The data also gives no edition year for
any text, so a public-domain reading of the underlying editions could not pass the cutoff check from this source.

    python3 tools/ingest/scta_corpus.py --audit-only
    python3 tools/ingest/scta_corpus.py --include-quarantine --unit Almn78
"""
import argparse
import csv
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ingest import adapter as A, license_gate as G, provenance as P, schema as S  # noqa: E402

REPO = 'scta/scta-corpus'
RESOURCE = 'https://scta.info/resource/'
LICENSES = {'cc-by-nc-sa-4.0': ('CC BY-NC-SA 4.0', 'https://creativecommons.org/licenses/by-nc-sa/4.0/')}

csv.field_size_limit(1 << 28)


def read_csv(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8'))))


def order(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


class SCTA(A.CorpusAdapter):
    name = 'scta'

    def __init__(self, client, today=None):
        super().__init__(client, today)
        self.manifest_bytes = client.fetch('manifest.json')
        self.release = json.loads(self.manifest_bytes)

    def sidecar(self):
        """A sidecar-shaped record built from the release manifest and dataset card, so the shared gate applies."""
        lic = self.release.get('license') or (self.client.card() or {}).get('license')
        claim, url = LICENSES.get(lic, (lic, None))
        return {
            'source_name': f'SCTA corpus {self.release.get("version")}',
            'source_url': f'https://huggingface.co/datasets/{REPO}',
            'upstream_url': 'https://scta.info',
            'description': 'Scholastic Commentaries and Texts Archive paragraph texts and structure maps',
            'language': 'Latin',
            'license': claim, 'license_url': url, 'license_details': None,
            'attribution_required': True,
            'attribution_text': (f'Scholastic Commentaries and Texts Archive (https://scta.info), SCTA corpus '
                                 f'{self.release.get("version")}, licensed {claim}.'),
            'credit': {'publication_year': None},
            'format': 'CSV (paragraph texts; structure maps)',
            'release': {k: self.release.get(k) for k in ('name', 'version', 'created', 'scta_scikit_commit')},
        }

    LAYERS = {'data/texts/': 'texts', 'data/ancestors/': 'ancestors', 'data/expressionTypes/': 'expressionTypes',
              'data_lemmatized/texts/': 'lemmatized'}

    def files_for(self, toplevel):
        """{layer: (path, meta)} by path prefix: the release's `kind` is "texts" for both the diplomatic paragraphs and
        the lemmatized ones, so the kind alone cannot tell them apart."""
        out = {}
        for path, meta in self.release['files'].items():
            if meta.get('toplevel') != toplevel:
                continue
            layer = next((v for k, v in self.LAYERS.items() if path.startswith(k)), None)
            if layer:
                out[layer] = (path, meta)
        return out

    def audit(self):
        sc = self.sidecar()
        v = G.gate(sc, path='', collection='scta', today=self.today).as_dict()
        v['reasons'].append('no edition year in the release data: the underlying editions cannot be dated here')
        tops = sorted({m['toplevel'] for m in self.release['files'].values() if m.get('toplevel')})
        entries = []
        for t in tops:
            files = self.files_for(t)
            text = files.get('texts')
            entries.append(A.AuditEntry(
                unit=t, collection='scta', sidecar_path='manifest.json', verdict=v, files=len(files),
                empty_files=sum(1 for _, m in files.values() if m['size'] < 64), bytes=sum(m['size'] for _, m in files.values()),
                notes=[] if text and text[1]['size'] >= 64 else ['no paragraph text in this release'],
                file_paths=sorted(p for p, _ in files.values())))
        return entries

    def fetch_verified(self, path):
        b = self.client.fetch(path)
        want = self.release['files'][path]['sha256']
        got = P.sha256_bytes(b)
        if got != want:
            raise ValueError(f'{path}: SHA-256 {got} does not match the release manifest ({want})')
        return b

    def passage_sets(self, entry):
        files = self.files_for(entry.unit)
        if 'texts' not in files or 'ancestors' not in files:
            return
        text_path, meta = files['texts']
        raw = self.fetch_verified(text_path)
        rows = read_csv(raw)
        if not rows:
            return
        chains = {}
        for a in read_csv(self.fetch_verified(files['ancestors'][0])):
            chains.setdefault(a['pid'], []).append(a)
        sc = self.sidecar()
        verdict = G.gate(sc, path='', collection='scta', today=self.today)
        prov = P.from_sidecar(sc, verdict, source_repo=self.client.source_repo, source_revision=self.client.revision,
                              source_path=text_path, sha256=P.sha256_bytes(raw), size=len(raw),
                              sidecar_path='manifest.json', sidecar_bytes=self.manifest_bytes,
                              extra_flags=['no-edition-year', 'punctuation-stripped-upstream'] + A.ocr_metrics(' '.join(r['text'] for r in rows))[1])
        prov['manifest_sha256'] = meta['sha256']
        prov['structure_files'] = {k: {'path': p, 'sha256': m['sha256']} for k, (p, m) in files.items() if k != 'texts'}
        first = sorted(chains.get(rows[0]['id'], []), key=lambda a: int(a['level']))
        root = first[0] if first else {}
        wid = f'scta.{entry.unit}'.lower()
        witness = {
            'witness_id': wid, 'work_id': wid, 'language': 'la', 'role': 'source', 'title': root.get('longTitle') or entry.unit,
            'author': root.get('authorTitle') or None, 'collection': 'scta', 'ref_scheme': 'scta-pid',
            'citation_scheme': sorted({a['structureType'] for c in chains.values() for a in c}),
            'source_ids': {'scta_toplevel': entry.unit, 'scta_uri': RESOURCE + entry.unit},
        }
        passages, temporary = [], 0
        for seq, r in enumerate(rows, 1):
            pid = r['id'].strip()
            # SCTA mints "tmp:<toplevel>:<n>" ids for paragraphs not yet given a permanent one. They are kept as
            # source_id, flagged, and made colon-free for the ref (a passage_id is "<witness_id>:<ref>").
            ref = pid.replace(':', '~')
            temporary += pid.startswith('tmp:')
            chain = sorted(chains.get(pid, []), key=lambda a: int(a['level']))
            structure = [{'level': int(a['level']), 'id': a['ancestor'], 'order': order(a['order']),
                          'type': a['structureType'], 'title': a['longTitle'].strip(', ')} for a in chain]
            item = next((s for s in reversed(structure) if s['type'] == 'structureItem'), None)
            passages.append(S.make_passage(wid, ref, seq, r['text'], source_id=pid,
                                           source_uri=None if pid.startswith('tmp:') else RESOURCE + pid,
                                           structure=structure, label=item['title'] if item else None))
        if temporary:
            prov['quality_flags'] = sorted(set(prov['quality_flags']) | {'scta-temporary-ids'})
            prov['temporary_ids'] = temporary
        yield S.make_set(witness, prov, passages)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--audit-only', action='store_true')
    ap.add_argument('--out', default='.ingest/scta')
    ap.add_argument('--revision', default='main')
    ap.add_argument('--cache', default='.ingest/cache')
    ap.add_argument('--local', help='read the corpus from a local directory instead of the Hub')
    ap.add_argument('--unit', action='append', default=[], help='an SCTA top-level id, e.g. Almn78')
    ap.add_argument('--include-quarantine', action='store_true', help='write the (non-commercial) units to quarantine/')
    ap.add_argument('--limit', type=int)
    args = ap.parse_args(argv)
    client = A.LocalClient(args.local, REPO, args.revision) if args.local else A.HubClient(REPO, args.revision, cache_dir=args.cache)
    scta = SCTA(client)
    entries = scta.audit()
    manifest = scta.manifest(entries)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'audit-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + '\n')
    s = manifest['summary']
    print(f"scta: {manifest['source_repo']} @ {manifest['source_revision'][:12]}; {s['units']} texts, {s['files']} files; "
          f"tiers {s['units_by_tier']}; files by decision {s['files_by_decision']}")
    print(f'manifest: {out / "audit-manifest.json"}')
    if args.audit_only:
        return 0
    sel = [e for e in entries if not args.unit or e.unit in args.unit]
    if not args.include_quarantine:
        print('every SCTA unit is quarantined (CC BY-NC-SA 4.0); pass --include-quarantine to write them to quarantine/.')
        return 0
    written = scta.write_outputs(sel, out, include_quarantine=True, limit=args.limit)
    print(f'wrote {len(written)} passage set(s) under {out / "quarantine"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
