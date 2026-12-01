"""The passage-aligned parallel-text model: builders and a dependency-free validator.

The contract is docs/architecture/parallel-text-schema.md; tools/ingest/schema/parallel-text.schema.json states the
same shape as JSON Schema (2020-12) for other tools. `problems()` here is what our pipeline runs, and
tests/test_ingest_schema.py keeps the two in step (same required fields, same enums).
"""
import re

from ingest import license_gate, normalize as N, provenance as P

SCHEMA_ID = 'bibliotheca/parallel-text/1'
ROLES = ('source', 'translation')
REF_SCHEMES = ('canonical', 'scta-pid', 'provisional-paragraph')
ALIGN_METHODS = ('shared-ref', 'upstream', 'manual', 'sentence-embedding', 'length-ratio')
WITNESS_REQUIRED = ('witness_id', 'work_id', 'language', 'role', 'title', 'ref_scheme')
PASSAGE_REQUIRED = ('passage_id', 'ref', 'seq', 'display_text', 'normalized_text', 'sha256')
ALIGNMENT_REQUIRED = ('source_passage_id', 'translation_passage_id', 'method', 'confidence')
SET_REQUIRED = ('schema', 'witness', 'provenance', 'normalization', 'passages')

ID = re.compile(r'^[a-z0-9][a-z0-9_.-]*$', re.I)
LANG = re.compile(r'^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$')   # BCP 47 primary subtag (la, grc, en, mul)
REF = re.compile(r'^[^\s:]+$')


def passage_id(witness_id, ref):
    return f'{witness_id}:{ref}'


def make_passage(witness_id, ref, seq, display_text, **extra):
    display_text = display_text.strip()
    p = {
        'passage_id': passage_id(witness_id, ref),
        'ref': ref,
        'seq': seq,
        'display_text': display_text,
        'normalized_text': N.normalize(display_text),
        'sha256': P.sha256_bytes(display_text.encode('utf-8')),
    }
    p.update({k: v for k, v in extra.items() if v not in (None, [], {})})
    return p


def make_set(witness, provenance, passages, alignments=()):
    return {
        'schema': SCHEMA_ID,
        'witness': witness,
        'provenance': provenance,
        'normalization': N.NORMALIZATION_ID,
        'passages': list(passages),
        'alignments': list(alignments),
    }


def align_by_shared_ref(source_set, translation_set):
    """Alignment records for two witnesses of one work that share a canonical citation scheme: same `ref`, confidence
    1.0. Provisional paragraph refs never align this way (paragraph 12 of one witness is not paragraph 12 of another)."""
    a, b = source_set['witness'], translation_set['witness']
    if a['work_id'] != b['work_id']:
        raise ValueError('shared-ref alignment needs two witnesses of the same work')
    if a['ref_scheme'] != 'canonical' or b['ref_scheme'] != 'canonical':
        raise ValueError('shared-ref alignment needs canonical refs on both witnesses')
    by_ref = {p['ref']: p['passage_id'] for p in translation_set['passages']}
    return [{'source_passage_id': p['passage_id'], 'translation_passage_id': by_ref[p['ref']],
             'method': 'shared-ref', 'confidence': 1.0}
            for p in source_set['passages'] if p['ref'] in by_ref]


def index_alignments(alignments):
    """Both directions from records stored once: {passage_id: [(other_id, method, confidence), ...]}."""
    idx = {}
    for a in alignments:
        s, t = a['source_passage_id'], a['translation_passage_id']
        idx.setdefault(s, []).append((t, a['method'], a['confidence']))
        idx.setdefault(t, []).append((s, a['method'], a['confidence']))
    return idx


def problems(doc):
    """Every way a passage set falls short of the schema; [] when it passes."""
    if not isinstance(doc, dict):
        return ['not an object']
    p = [f'{k} missing' for k in SET_REQUIRED if k not in doc]
    if p:
        return p
    if doc['schema'] != SCHEMA_ID:
        p.append(f'schema must be {SCHEMA_ID}')
    if doc['normalization'] != N.NORMALIZATION_ID:
        p.append(f'normalization must be {N.NORMALIZATION_ID}')
    w = doc['witness']
    p += [f'witness.{k} missing' for k in WITNESS_REQUIRED if k not in (w or {})]
    if p:
        return p
    if not ID.match(w['witness_id']) or not ID.match(w['work_id']):
        p.append('witness_id and work_id must be lower-case ids (letters, digits, . _ -)')
    if not LANG.match(w['language']):
        p.append('witness.language must be a BCP 47 tag (la, grc, en, mul)')
    if w['role'] not in ROLES:
        p.append(f'witness.role must be one of {ROLES}')
    if w['ref_scheme'] not in REF_SCHEMES:
        p.append(f'witness.ref_scheme must be one of {REF_SCHEMES}')
    if w['role'] == 'translation' and 'translation_of' not in w:
        p.append('a translation witness carries translation_of (the witness_id it was made from, or null until identified)')
    p += P.problems(doc['provenance'])
    tier = (doc['provenance'] or {}).get('license_tier')
    if tier is not None and tier not in license_gate.TIERS:
        p.append(f'provenance.license_tier must be one of {license_gate.TIERS}')
    seen, last = set(), 0
    for i, ps in enumerate(doc['passages']):
        miss = [k for k in PASSAGE_REQUIRED if k not in ps]
        if miss:
            p.append(f'passages[{i}] missing {", ".join(miss)}')
            continue
        if ps['passage_id'] != passage_id(w['witness_id'], ps['ref']):
            p.append(f'passages[{i}].passage_id must be "<witness_id>:<ref>"')
        if not REF.match(str(ps['ref'])):
            p.append(f'passages[{i}].ref has a space or colon')
        if ps['passage_id'] in seen:
            p.append(f'passages[{i}].passage_id repeats')
        seen.add(ps['passage_id'])
        if not isinstance(ps['seq'], int) or ps['seq'] <= last:
            p.append(f'passages[{i}].seq must be an increasing integer')
        else:
            last = ps['seq']
        if ps['normalized_text'] != N.normalize(ps['display_text']):
            p.append(f'passages[{i}].normalized_text is not normalize(display_text)')
        if ps['sha256'] != P.sha256_bytes(ps['display_text'].encode('utf-8')):
            p.append(f'passages[{i}].sha256 does not match display_text')
        if 'provenance' in ps:
            p += [f'passages[{i}].{x}' for x in P.problems(ps['provenance'])]
    for i, a in enumerate(doc.get('alignments') or []):
        miss = [k for k in ALIGNMENT_REQUIRED if k not in a]
        if miss:
            p.append(f'alignments[{i}] missing {", ".join(miss)}')
            continue
        if a['method'] not in ALIGN_METHODS:
            p.append(f'alignments[{i}].method must be one of {ALIGN_METHODS}')
        if not isinstance(a['confidence'], (int, float)) or not 0 <= a['confidence'] <= 1:
            p.append(f'alignments[{i}].confidence must be 0 to 1')
        if a['source_passage_id'] not in seen and a['translation_passage_id'] not in seen:
            p.append(f'alignments[{i}] names no passage of this witness')
    return p
