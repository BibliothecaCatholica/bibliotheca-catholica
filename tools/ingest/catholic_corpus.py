#!/usr/bin/env python3
"""CatholicCorpus adapter: CatholicCorpus/catholiccorpus-text on Hugging Face, license-gated.

The text layer (`catholiccorpus-text`, plain .txt) carries no provenance of its own. The `_source.json` sidecars live
in the raw corpus (`CatholicCorpus/catholiccorpus`): one per source directory, plus one per file in Corpus
Corporum and Modern Magisterium. This adapter reads both, pinned to the commits it resolves, and gives every text
file the nearest sidecar: the file's own (with --per-file-sidecars) or its directory's, walking up. A file with no
sidecar anywhere above it fails closed (`unverified`).

    python3 tools/ingest/catholic_corpus.py --audit-only                  # manifest + summary, fetches no text
    python3 tools/ingest/catholic_corpus.py --collection 05_ccel          # ingest admitted units of one collection
    python3 tools/ingest/catholic_corpus.py --unit 04_direct_downloads/sblgnt --limit 3

Ingestion runs the audit first and halts (exit 2) when the selection holds any unit awaiting review, unless
--skip-review is given, which ingests only the admitted units. Owner holds (license_gate.HOLDS, for example Aquinas
Opera Omnia) are review units. Link-only (non-commercial) and excluded units are never fetched or written, and no
flag changes that: there is no non-public build. Output goes to --out (default .ingest/catholiccorpus, gitignored);
nothing is written into data/.
"""
import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ingest import adapter as A, license_gate as G, provenance as P, schema as S  # noqa: E402

TEXT_REPO = 'CatholicCorpus/catholiccorpus-text'
RAW_REPO = 'CatholicCorpus/catholiccorpus'
SKIP = re.compile(r'(^|/)(\.DS_Store|\.gitattributes|README\.md|_extraction_summary\.json)$|^02_corpus_corporum/_debug/')

# Upstream notices that supersede a sidecar's paraphrase: the attribution is taken verbatim from the upstream README
# (CC BY 4.0 section 3(a) asks for the creator, the copyright notice, and the license notice), and the license text's
# SHA-256 is recorded (rights_rule.BASES['open-license']: the license is named and its text retained).
UPSTREAM_NOTICES = {
    '04_direct_downloads/sblgnt': {'readme': 'repo/README.md', 'license': 'repo/LICENSE'},
}

# From the dataset card's "Known Gaps" (v1.1 text layer), kept with the manifest so gaps are reported, not silent.
CARD_GAPS = [
    {'kind': 'oversized-pdf-not-extracted', 'items': ["Butler's Lives (complete edition)", 'Haydock Douay-Rheims Bible',
                                                      'Breviarium Romanum (2 volumes)', 'Missale Romanum 1962']},
    {'kind': 'empty-extraction', 'count': 115, 'note': 'image-only scans or non-prose XML'},
    {'kind': 'pos-xml-skipped', 'count': 9932, 'note': 'duplicates of the regular XML'},
    {'kind': 'pdf-ocr-quality', 'note': 'collections 05-07, 09, and 11-15 come from PDFs; older scans carry OCR artifacts'},
]

LANGS = {'latin': 'la', 'ancient greek': 'grc', 'greek': 'grc', 'koine greek': 'grc', 'english': 'en', 'italian': 'it',
         'french': 'fr', 'german': 'de', 'hebrew': 'hbo', 'spanish': 'es'}


def slug(s, n=110):
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    if len(s) > n:
        s = s[:n].rstrip('-') + '-' + P.sha256_bytes(s.encode())[:8]
    return s


def language(sidecar):
    raw = str((sidecar or {}).get('language') or '').lower()
    codes = sorted({LANGS[p.strip()] for p in re.split(r',|/| and ', raw) if p.strip() in LANGS})
    return codes[0] if len(codes) == 1 else ('mul' if codes else 'und')


def readme_attribution(text):
    """The license and copyright sentences of an upstream README, with Markdown links reduced to their text."""
    lines = [re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', ln).strip() for ln in text.splitlines()]
    keep = [ln for ln in lines if ln and re.search(r'(?i)\blicensed under\b|^copyright\b', ln)]
    return ' '.join(keep) or None


VERSE = re.compile(r'^(\S+) (\d+):(\d+)\t(.+)$')


def verses(text):
    """[(book, chapter, verse, text)] when the file is one verse per line ("1Cor 1:28<TAB>..."), as SBLGNT's text files
    are; None when fewer than nine in ten non-empty lines look like that."""
    lines = [ln.strip() for ln in text.replace('\r\n', '\n').split('\n') if ln.strip()]
    hits = [m for m in (VERSE.match(ln) for ln in lines) if m]
    if not lines or len(hits) < 0.9 * len(lines):
        return None
    return [(m.group(1), int(m.group(2)), int(m.group(3)), m.group(4).strip()) for m in hits]


def paragraphs(text, max_chars=3000):
    """Blank-line paragraphs, single line breaks unwrapped, long paragraphs split on line boundaries."""
    text = text.replace('\r\n', '\n').replace('­', '')
    for block in re.split(r'\n\s*\n', text):
        lines = [ln.strip() for ln in block.split('\n') if ln.strip()]
        if not lines:
            continue
        chunk, size = [], 0
        parts = []
        for ln in lines:
            if chunk and size + len(ln) > max_chars:
                parts.append(' '.join(chunk))
                chunk, size = [], 0
            chunk.append(ln)
            size += len(ln) + 1
        parts.append(' '.join(chunk))
        yield parts


class CatholicCorpus(A.CorpusAdapter):
    name = 'catholiccorpus'

    def __init__(self, text_client, raw_client, per_file_sidecars=False, today=None):
        super().__init__(text_client, today)
        self.raw, self.per_file = raw_client, per_file_sidecars
        self._sidecars = {}
        raw_paths = [e['path'] for e in raw_client.listing()]
        self.raw_dirs = {str(PurePosixPath(p).parent) for p in raw_paths if p.endswith('/_source.json')}
        self.raw_files = {}
        for p in raw_paths:
            if p.endswith('.source.json'):
                d, name = str(PurePosixPath(p).parent), PurePosixPath(p).name[:-len('.source.json')]
                self.raw_files[(d, name)] = p
                self.raw_files.setdefault((d, name.rsplit('.', 1)[0]), p)
        self.raw_all = set(raw_paths)

    # -- sidecars -----------------------------------------------------------------------------------------------
    def sidecar_for(self, path):
        pp = PurePosixPath(path)
        if self.per_file:
            hit = self.raw_files.get((str(pp.parent), pp.stem))
            if hit:
                return hit
        for d in [pp.parent, *pp.parent.parents]:
            if str(d) in self.raw_dirs:
                return f'{d}/_source.json'
        return None

    def load_sidecar(self, sidecar_path):
        if sidecar_path not in self._sidecars:
            b = self.raw.fetch(sidecar_path)
            self._sidecars[sidecar_path] = (json.loads(b), b)
        return self._sidecars[sidecar_path]

    def upstream_notice(self, unit):
        spec = UPSTREAM_NOTICES.get(unit)
        if not spec:
            return None
        readme = self.raw.fetch(f'{unit}/{spec["readme"]}')
        lic = self.raw.fetch(f'{unit}/{spec["license"]}')
        return {'attribution_text': readme_attribution(readme.decode('utf-8', 'replace')),
                'readme_path': f'{unit}/{spec["readme"]}', 'readme_sha256': P.sha256_bytes(readme),
                'license_path': f'{unit}/{spec["license"]}', 'license_sha256': P.sha256_bytes(lic),
                'license_first_line': lic.decode('utf-8', 'replace').strip().splitlines()[0]}

    # -- audit --------------------------------------------------------------------------------------------------
    def units(self):
        groups = {}
        for e in self.client.listing():
            p = e['path']
            if SKIP.search(p) or not p.endswith('.txt'):
                continue
            sc = self.sidecar_for(p)
            if sc:
                unit = sc[:-len('/_source.json')] if sc.endswith('/_source.json') else sc[:-len('.source.json')]
            else:
                parts = p.split('/')
                unit = '/'.join(parts[:2]) if len(parts) > 2 else parts[0]
            groups.setdefault((unit, sc), []).append(e)
        return groups

    def audit(self):
        entries = []
        for (unit, sc_path), files in sorted(self.units().items()):
            collection = unit.split('/')[0]
            sidecar = self.load_sidecar(sc_path)[0] if sc_path else None
            notes = []
            notice = self.upstream_notice(unit) if sidecar else None
            if notice and notice['attribution_text']:
                notes.append(f'attribution taken from the upstream README ({notice["readme_path"]}); '
                             f'sidecar wording kept under provenance.upstream')
                if 'eula' in str(sidecar.get('license', '')).lower() and 'Attribution 4.0' in notice['license_first_line']:
                    notes.append('sidecar names an additional EULA; the upstream LICENSE at this revision is plain CC BY 4.0')
                sidecar = {**sidecar, 'attribution_text': notice['attribution_text']}
            v = G.gate(sidecar, path=unit, collection=collection, today=self.today)
            d = v.as_dict()
            if notice:
                d['upstream_notice'] = notice
            entries.append(A.AuditEntry(
                unit=unit, collection=collection, sidecar_path=sc_path, verdict=d, files=len(files),
                empty_files=sum(1 for f in files if not f.get('size')), bytes=sum(f.get('size') or 0 for f in files),
                notes=notes, file_paths=[f['path'] for f in files]))
        return entries

    def known_gaps(self):
        text_dirs = {str(PurePosixPath(e['path']).parent) for e in self.client.listing()}
        no_text = sorted(d for d in self.raw_dirs
                         if not any(t == d or t.startswith(d + '/') for t in text_dirs) and d != '02_corpus_corporum/Corpus_Corporum_software')
        collections = sorted({e['path'].split('/')[0] for e in self.client.listing() if '/' in e['path']})
        no_sidecar = [c for c in collections if not any(d == c or d.startswith(c + '/') for d in self.raw_dirs)
                      and not any(k[0].startswith(c) for k in self.raw_files)]
        return CARD_GAPS + [
            {'kind': 'sidecar-without-text-layer', 'items': no_text,
             'note': 'the raw corpus has a sidecar here but the text layer has no files'},
            {'kind': 'collection-without-sidecars', 'items': no_sidecar,
             'note': 'no _source.json anywhere in the raw corpus for these collections: every file fails closed'},
        ]

    # -- ingest -------------------------------------------------------------------------------------------------
    def passage_sets(self, entry):
        A.require_admitted(entry)
        sidecar, sc_bytes = self.load_sidecar(entry.sidecar_path) if entry.sidecar_path else (None, None)
        notice = entry.verdict.get('upstream_notice')
        if notice and sidecar:
            sidecar = {**sidecar, 'attribution_text': notice['attribution_text']}
        verdict = G.gate(sidecar, path=entry.unit, collection=entry.collection, today=self.today)
        if verdict.decision != 'admit':   # the entry's verdict is re-derived here, before any text is fetched
            raise PermissionError(f'{entry.unit}: the gate decides {verdict.decision!r} ({verdict.reasons[-1]}); '
                                  f'no text is fetched')
        for path in entry.file_paths:
            raw = self.client.fetch(path)
            text = raw.decode('utf-8', 'replace')
            metrics, qflags = A.ocr_metrics(text)
            if not text.strip():
                continue
            prov = P.from_sidecar(sidecar, verdict, source_repo=self.client.source_repo,
                                  source_revision=self.client.revision, source_path=path, sha256=P.sha256_bytes(raw),
                                  size=len(raw), sidecar_path=entry.sidecar_path, sidecar_bytes=sc_bytes,
                                  extra_flags=qflags)
            prov.update({'sidecar_repo': self.raw.source_repo, 'sidecar_revision': self.raw.revision,
                         'source_file_url': self.client.url(path), 'quality_metrics': metrics})
            if notice:
                prov['upstream_notice'] = notice
            wid = 'cc.' + slug(path[:-len('.txt')])
            credit = (sidecar or {}).get('credit') or {}
            witness = {
                'witness_id': wid, 'work_id': wid, 'language': language(sidecar),
                'role': 'translation' if credit.get('translator') else 'source',
                'translation_of': None, 'title': PurePosixPath(path).stem.replace('_', ' '),
                'author': credit.get('original_author'), 'collection': entry.collection,
                'ref_scheme': 'provisional-paragraph', 'citation_scheme': ['paragraph'],
                'edition': {k: credit.get(k) for k in ('editor', 'translator', 'publisher', 'publication_year')},
            }
            passages, seq = [], 0
            vv = verses(text)
            if vv:
                books = sorted({b for b, *_ in vv})
                one = len(books) == 1
                witness.update(work_id='bible.' + (slug(books[0]) if one else 'mixed'), ref_scheme='canonical',
                               citation_scheme=['chapter', 'verse'] if one else ['book', 'chapter', 'verse'])
                for seq, (b, c, v, t) in enumerate(vv, 1):
                    ref = f'{c}.{v}' if one else f'{slug(b)}.{c}.{v}'
                    passages.append(S.make_passage(wid, ref, seq, t, label=f'{b} {c}:{v}'))
            else:
                for n, parts in enumerate(paragraphs(text), 1):
                    for k, part in enumerate(parts, 1):
                        seq += 1
                        ref = str(n) if len(parts) == 1 else f'{n}.{k}'
                        passages.append(S.make_passage(wid, ref, seq, part))
            yield S.make_set(witness, prov, passages)


def clients(args):
    if args.local_text:
        return (A.LocalClient(args.local_text, TEXT_REPO, args.revision),
                A.LocalClient(args.local_raw or args.local_text, RAW_REPO, args.revision))
    return (A.HubClient(TEXT_REPO, args.revision, cache_dir=args.cache),
            A.HubClient(RAW_REPO, args.raw_revision, cache_dir=args.cache))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--audit-only', action='store_true', help='write the license manifest and stop; fetch no text')
    ap.add_argument('--out', default='.ingest/catholiccorpus')
    ap.add_argument('--revision', default='main', help='text-layer revision (resolved to a commit SHA)')
    ap.add_argument('--raw-revision', default='main', help='raw-corpus revision for the sidecars')
    ap.add_argument('--cache', default='.ingest/cache')
    ap.add_argument('--local-text', help='read the text layer from a local directory instead of the Hub')
    ap.add_argument('--local-raw', help='read the sidecars from a local directory')
    ap.add_argument('--per-file-sidecars', action='store_true', help='use per-file sidecars where they exist')
    ap.add_argument('--collection', action='append', default=[])
    ap.add_argument('--unit', action='append', default=[])
    ap.add_argument('--skip-review', action='store_true', help='ingest admitted units and skip those awaiting review or held')
    ap.add_argument('--fail-on-review', action='store_true', help='with --audit-only, exit 2 if anything awaits review')
    ap.add_argument('--limit', type=int, help='stop after this many passage sets')
    args = ap.parse_args(argv)

    text, raw = clients(args)
    cc = CatholicCorpus(text, raw, per_file_sidecars=args.per_file_sidecars)
    entries = cc.audit()
    manifest = cc.manifest(entries)
    manifest['sidecar_repo'], manifest['sidecar_revision'] = raw.source_repo, raw.revision
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'audit-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + '\n')
    A.print_summary(manifest)
    print(f'manifest: {out / "audit-manifest.json"}')
    review = [e for e in entries if e.verdict['decision'] == 'review']
    if args.audit_only:
        return 2 if (args.fail_on_review and review) else 0

    sel = [e for e in entries if (not args.collection or e.collection in args.collection)
           and (not args.unit or e.unit in args.unit)]
    held = [e for e in sel if e.verdict['decision'] == 'review']
    if held and not args.skip_review:
        print(f'halted: {len(held)} selected unit(s) await review (rights not verified); nothing ingested:', file=sys.stderr)
        for e in held:
            print(f'  {e.verdict["tier"]:<20} {e.unit}: {e.verdict["reasons"][-1]}', file=sys.stderr)
        print('narrow the selection (--collection, --unit), or pass --skip-review to ingest only admitted units.',
              file=sys.stderr)
        return 2
    written = cc.write_outputs(sel, out, limit=args.limit)
    print(f'wrote {len(written)} passage set(s) under {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
