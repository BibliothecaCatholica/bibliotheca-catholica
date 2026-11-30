"""Map an upstream provenance record (a `_source.json` sidecar) and a gate verdict to our provenance record.

The record is the `provenance` object of docs/architecture/parallel-text-schema.md. The upstream sidecar is kept
whole under `upstream` (with its own SHA-256), so nothing it said is lost; the top-level fields are ours, and the
rights fields come from the gate's verdict, not from the upstream claim.
"""
import datetime
import hashlib
import json

from ingest import license_gate as G

PROVENANCE_FIELDS = (
    'source_repo', 'source_revision', 'source_path', 'source_url', 'upstream_url', 'sha256', 'bytes',
    'license_tier', 'license_claim', 'license_url', 'rights_basis', 'gate_decision', 'gate_reasons', 'public_build',
    'attribution_required', 'attribution_text', 'cutoff_year', 'cutoff_verified', 'cutoff_basis',
    'first_published_year', 'quality_flags', 'ingested_at', 'sidecar_path', 'sidecar_sha256', 'upstream',
)
REQUIRED = ('source_repo', 'source_revision', 'source_path', 'sha256', 'license_tier', 'gate_decision',
            'attribution_text', 'cutoff_verified', 'ingested_at')


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sidecar_sha256(sidecar):
    """SHA-256 of a sidecar as canonical JSON (sorted keys, UTF-8), for when the original bytes are not at hand."""
    return sha256_bytes(json.dumps(sidecar, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def from_sidecar(sidecar, verdict, *, source_repo, source_revision, source_path, sha256=None, size=None,
                 sidecar_path=None, sidecar_bytes=None, extra_flags=(), ingested_at=None):
    """Our provenance record (dict) for one file. `sha256` is of the source file's bytes as fetched; it is None only
    in an audit, which reads listings, not files."""
    sc = sidecar or {}
    v = verdict.as_dict()
    return {
        'source_repo': source_repo,
        'source_revision': source_revision,
        'source_path': source_path,
        'source_url': sc.get('source_url'),
        'upstream_url': sc.get('upstream_url'),
        'sha256': sha256,
        'bytes': size,
        'license_tier': v['tier'],
        'license_claim': v['license_claim'],
        'license_url': v['license_url'],
        'rights_basis': v['rights_basis'],
        'gate_decision': v['decision'],
        'gate_reasons': v['reasons'],
        'public_build': v['public_build'],
        'attribution_required': v['attribution_required'],
        'attribution_text': v['attribution_text'],
        'cutoff_year': v['cutoff_year'],
        'cutoff_verified': v['cutoff_verified'],
        'cutoff_basis': v['cutoff_basis'],
        'first_published_year': v['first_published_year'],
        'quality_flags': sorted(set(v['flags']) | set(extra_flags)),
        'ingested_at': ingested_at or now_iso(),
        'sidecar_path': sidecar_path,
        'sidecar_sha256': sha256_bytes(sidecar_bytes) if sidecar_bytes is not None else (sidecar_sha256(sidecar) if sidecar else None),
        'upstream': sidecar,
    }


def problems(record):
    """Ways a provenance record falls short; [] when it passes (the pattern of rights_rule.nonrenewal_problems)."""
    if not isinstance(record, dict):
        return ['provenance missing']
    p = [f'provenance.{k} missing' for k in REQUIRED if k not in record]
    if record.get('sha256') is not None and not (isinstance(record['sha256'], str) and len(record['sha256']) == 64):
        p.append('provenance.sha256 is not a hex SHA-256')
    if record.get('gate_decision') == 'admit' and not record.get('sha256'):
        p.append('an admitted file needs the SHA-256 of its fetched bytes')
    if record.get('license_tier') == 'CC-BY-4.0' and not record.get('attribution_text'):
        p.append('CC BY 4.0 needs attribution_text')
    if record.get('license_tier') == 'PD' and record.get('cutoff_verified') is not True:
        p.append('a PD record must have passed the cutoff check')
    if record.get('public_build') and record.get('gate_decision') != 'admit':
        p.append('only an admitted file may enter a public build')
    hold = G.hold_for(record.get('source_path'), record.get('upstream'))
    if hold and (record.get('gate_decision') == 'admit' or record.get('public_build')):
        p.append(f'held by an owner decision ({hold}): it may not be admitted or enter a build')
    return p
