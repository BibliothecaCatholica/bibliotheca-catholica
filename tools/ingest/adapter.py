"""The adapter interface every open corpus plugs into, and the two ways an adapter reads its corpus.

An adapter turns one upstream corpus into (1) audit entries, one per unit (a scope that shares one provenance
record: a CatholicCorpus `_source.json` directory, an SCTA top-level text), and (2) passage sets in the shape of
docs/architecture/parallel-text-schema.md. Everything else is shared here: the gate decides, `write_outputs` writes
admitted sets to `public/`, and nothing else is ever fetched or written: link-only (non-commercial), excluded, and
held or review units have no write path. There is no non-public build.

Clients: `HubClient` reads a Hugging Face dataset over HTTPS (open bulk datasets only; it honours no other host),
pinned to the commit SHA it resolved, so every record names the exact revision. `LocalClient` reads a directory laid
out like the dataset (tests, offline runs, a local `git clone` of the dataset).
"""
import abc
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ingest import schema as S

HF = 'https://huggingface.co'
USER_AGENT = 'bibliotheca-ingest/1 (open-corpora ingestion)'


class HubClient:
    def __init__(self, repo, revision='main', cache_dir=None, base=HF, timeout=120):
        self.repo, self.base, self.timeout = repo, base, timeout
        self.cache = Path(cache_dir) / repo.replace('/', '__') if cache_dir else None
        self._info = self._json(f'{base}/api/datasets/{repo}/revision/{urllib.parse.quote(revision, safe="")}?blobs=true')
        self.revision = self._info['sha']         # pin every later read to the commit, not the branch

    @property
    def source_repo(self):
        return f'hf:{self.repo}'

    def _get(self, url):
        req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return r.read()

    def _json(self, url):
        return json.loads(self._get(url))

    def card(self):
        return self._info.get('cardData') or {}

    def listing(self):
        """[{path, size}] for every file at the pinned revision."""
        return [{'path': s['rfilename'], 'size': s.get('size')} for s in self._info.get('siblings', [])]

    def url(self, path):
        return f'{self.base}/datasets/{self.repo}/resolve/{self.revision}/{urllib.parse.quote(path)}'

    def fetch(self, path):
        if self.cache:
            hit = self.cache / self.revision / path
            if hit.is_file():
                return hit.read_bytes()
        b = self._get(self.url(path))
        if self.cache:
            hit.parent.mkdir(parents=True, exist_ok=True)
            hit.write_bytes(b)
        return b


class LocalClient:
    """A directory laid out like the dataset. `card.json` at its root, if present, stands in for the dataset card."""

    def __init__(self, root, repo, revision='local'):
        self.root, self.repo, self.revision = Path(root), repo, revision

    @property
    def source_repo(self):
        return f'hf:{self.repo}'

    def card(self):
        f = self.root / 'card.json'
        return json.loads(f.read_text()) if f.is_file() else {}

    def listing(self):
        out = []
        for dirpath, _, files in os.walk(self.root):
            for name in files:
                full = Path(dirpath) / name
                rel = full.relative_to(self.root).as_posix()
                if rel != 'card.json':
                    out.append({'path': rel, 'size': full.stat().st_size})
        return sorted(out, key=lambda e: e['path'])

    def url(self, path):
        return f'{HF}/datasets/{self.repo}/resolve/{self.revision}/{urllib.parse.quote(path)}'

    def fetch(self, path):
        return (self.root / path).read_bytes()


def ocr_metrics(text):
    """Cheap noise signals for extracted text; flags, not a verdict."""
    if not text:
        return {}, ['empty-extraction']
    n = len(text)
    words = re.findall(r'\S+', text)
    odd = sum(1 for c in text if not (c.isalnum() or c.isspace() or c in '.,;:!?\'"()[]-—–’‘“”«»·'))
    # ASCII only: Greek has one-letter words (the articles ὁ and ἡ), Latin and English have a, e, i, o, and y
    single = sum(1 for w in words if len(w) == 1 and w.isascii() and w.isalpha() and w.lower() not in 'aeioy')
    m = {'chars': n, 'replacement_chars': text.count('�'), 'odd_char_ratio': round(odd / n, 4),
         'stray_letter_ratio': round(single / max(1, len(words)), 4)}
    flags = []
    if m['replacement_chars'] or m['odd_char_ratio'] > 0.03 or m['stray_letter_ratio'] > 0.05:
        flags.append('ocr-noise-suspected')
    return m, flags


@dataclass
class AuditEntry:
    unit: str
    collection: str
    sidecar_path: object
    verdict: dict
    files: int = 0
    empty_files: int = 0
    bytes: int = 0
    notes: list = field(default_factory=list)
    file_paths: list = field(default_factory=list)

    def as_dict(self, with_files=True):
        d = asdict(self)
        if not with_files:
            d.pop('file_paths')
        return d


class CorpusAdapter(abc.ABC):
    name = 'corpus'

    def __init__(self, client, today=None):
        self.client, self.today = client, today

    @abc.abstractmethod
    def audit(self):
        """[AuditEntry], one per unit, from listings and provenance records only (no text is fetched)."""

    @abc.abstractmethod
    def passage_sets(self, entry):
        """Yield passage sets (dicts) for one admitted unit (call `require_admitted(entry)` first). Fetches text."""

    def known_gaps(self):
        return []

    # -- shared -------------------------------------------------------------------------------------------------
    def manifest(self, entries, with_files=True):
        tiers, decisions, files_by_tier = {}, {}, {}
        for e in entries:
            t, d = e.verdict['tier'], e.verdict['decision']
            tiers[t] = tiers.get(t, 0) + 1
            decisions[d] = decisions.get(d, 0) + e.files
            files_by_tier[t] = files_by_tier.get(t, 0) + e.files
        return {
            'adapter': self.name,
            'source_repo': self.client.source_repo,
            'source_revision': self.client.revision,
            'cutoff_year': entries[0].verdict['cutoff_year'] if entries else None,
            'summary': {'units': len(entries), 'files': sum(e.files for e in entries),
                        'units_by_tier': dict(sorted(tiers.items())), 'files_by_tier': dict(sorted(files_by_tier.items())),
                        'files_by_decision': dict(sorted(decisions.items()))},
            'known_gaps': self.known_gaps(),
            'units': [e.as_dict(with_files) for e in entries],
        }

    def write_outputs(self, entries, out_dir, limit=None):
        """Write the passage sets of the admitted entries to `out_dir/public/`. Every other entry is skipped unfetched.
        A set whose own provenance is not an admitted, public one stops the run."""
        out = Path(out_dir)
        written = []
        for e in entries:
            if e.verdict['decision'] != 'admit':
                continue
            for ps in self.passage_sets(e):
                bad = S.problems(ps)
                prov = ps['provenance']
                if prov.get('gate_decision') != 'admit' or prov.get('public_build') is not True:
                    bad.append(f'gate decided this file {prov.get("gate_decision")!r}, not admit')
                if bad:
                    raise ValueError(f'{ps["witness"]["witness_id"]}: ' + '; '.join(bad[:5]))
                f = out / 'public' / f'{ps["witness"]["witness_id"]}.json'
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text(json.dumps(ps, ensure_ascii=False, indent=1) + '\n')
                written.append(f)
                if limit and len(written) >= limit:
                    return written
        return written


def require_admitted(entry):
    """Raise unless the gate admitted this entry: no text is fetched for any other decision, and no owner hold
    may cover it."""
    d = entry.verdict.get('decision')
    if d != 'admit' or entry.verdict.get('hold'):
        raise PermissionError(f'{entry.unit}: the gate decided {d!r}; only admitted units are fetched (link-only, '
                              f'excluded, and held units never are)')


def print_summary(manifest, stream=None):
    stream = stream or sys.stdout
    s = manifest['summary']
    print(f"{manifest['adapter']}: {manifest['source_repo']} @ {manifest['source_revision'][:12]}; cutoff "
          f"{manifest['cutoff_year']}; {s['units']} units, {s['files']} files", file=stream)
    print('files by decision: ' + ', '.join(f'{k} {v}' for k, v in s['files_by_decision'].items()), file=stream)
    print(f"{'tier':<20} {'decision':<11} {'files':>7}  unit", file=stream)
    for u in sorted(manifest['units'], key=lambda u: (u['verdict']['decision'], u['unit'])):
        v = u['verdict']
        print(f"{v['tier']:<20} {v['decision']:<11} {u['files']:>7}  {u['unit']}", file=stream)
