#!/usr/bin/env python3
"""Computed coverage audit for all 38 Doctors of the Church.

Reads `data/doctors.js` and `data/library.json` directly (never model memory)
and prints a deterministic report splitting the 38 Doctors into:
  - covered: >= 2 hosted works (or >= 1 non-peripheral hosted work)
  - peripheral: 1 hosted work currently marked as a minor/peripheral title
  - track_a_pd_english: 0 hosted works, PD English links available
  - track_b_original_translate: 0 hosted works, sparse/no PD English links

Optional `--queue-dir <path>` scans `*.json` files in a Paladin queue or specs
folder and reports any queued job matching a Doctor so worklists avoid duplicates.

Usage:
    python3 tools/doctor_coverage.py [--markdown | --json] [--queue-dir PATH]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EASTERN_DOCTORS = frozenset({
    'john-chrysostom',
    'basil-the-great',
    'gregory-of-nazianzus',
    'athanasius-of-alexandria',
    'cyril-of-alexandria',
    'cyril-of-jerusalem',
    'john-of-damascus',
    'ephrem-the-syrian',
    'gregory-of-narek',
})

PERIPHERAL_ONLY_DOCTORS = frozenset({
    'bonaventure',
    'robert-bellarmine',
    'jerome',
})

TRACK_B_OVERRIDES = frozenset({
    'gregory-of-narek',
    'lawrence-of-brindisi',
    'hildegard-of-bingen',
})

# Explicit author-string fallbacks in case a library.json work omits authorId
AUTHOR_ALIASES = {
    'gregory the great': 'gregory-the-great',
    'ambrose': 'ambrose-of-milan',
    'augustine': 'augustine-of-hippo',
    'jerome': 'jerome',
    'thomas aquinas': 'thomas-aquinas',
    'chrysostom': 'john-chrysostom',
    'basil': 'basil-the-great',
    'nazianzus': 'gregory-of-nazianzus',
    'nazianzen': 'gregory-of-nazianzus',
    'athanasius': 'athanasius-of-alexandria',
    'bonaventure': 'bonaventure',
    'anselm': 'anselm-of-canterbury',
    'isidore': 'isidore-of-seville',
    'chrysologus': 'peter-chrysologus',
    'leo the great': 'leo-the-great',
    'leo i': 'leo-the-great',
    'peter damian': 'peter-damian',
    'bernard of clairvaux': 'bernard-of-clairvaux',
    'hilary of poitiers': 'hilary-of-poitiers',
    'alphonsus': 'alphonsus-liguori',
    'francis de sales': 'francis-de-sales',
    'cyril of alexandria': 'cyril-of-alexandria',
    'cyril of jerusalem': 'cyril-of-jerusalem',
    'john of damascus': 'john-of-damascus',
    'bede': 'bede-the-venerable',
    'ephrem': 'ephrem-the-syrian',
    'canisius': 'peter-canisius',
    'john of the cross': 'john-of-the-cross',
    'bellarmine': 'robert-bellarmine',
    'albert the great': 'albert-the-great',
    'albertus magnus': 'albert-the-great',
    'anthony of padua': 'anthony-of-padua',
    'lawrence of brindisi': 'lawrence-of-brindisi',
    'teresa of ávila': 'teresa-of-avila',
    'teresa of avila': 'teresa-of-avila',
    'catherine of siena': 'catherine-of-siena',
    'thérèse of lisieux': 'therese-of-lisieux',
    'therese of lisieux': 'therese-of-lisieux',
    'john of ávila': 'john-of-avila',
    'john of avila': 'john-of-avila',
    'hildegard': 'hildegard-of-bingen',
    'narek': 'gregory-of-narek',
    'irenaeus': 'irenaeus-of-lyons',
    'john henry newman': 'john-henry-newman',
}


def load_doctors(doctors_js_path: Path) -> dict:
    raw = doctors_js_path.read_text(encoding='utf-8').strip()
    prefix = 'window.DOCTORS_DATA='
    if not raw.startswith(prefix):
        raise ValueError(f'Unexpected format in {doctors_js_path}: missing {prefix!r}')
    payload = raw[len(prefix):].rstrip(';')
    return json.loads(payload)


def load_library(library_json_path: Path) -> dict:
    return json.loads(library_json_path.read_text(encoding='utf-8'))


def _match_doctor_id(work: dict, doctor_ids: set[str]) -> str | None:
    aid = work.get('authorId') or ''
    if aid in doctor_ids:
        return aid
    au = (work.get('author') or '').lower()
    for needle, did in AUTHOR_ALIASES.items():
        if needle in au and did in doctor_ids:
            return did
    return None


def _scan_queue(queue_dir: Path | None, doctors: dict) -> dict[str, list[str]]:
    matches: dict[str, list[str]] = {did: [] for did in doctors}
    if not queue_dir or not queue_dir.exists():
        return matches
    patterns = {}
    for did in doctors:
        toks = [did.replace('-', ' '), did]
        for alias, target in AUTHOR_ALIASES.items():
            if target == did and alias not in toks:
                toks.append(alias)
        patterns[did] = re.compile(
            r'\b(' + '|'.join(re.escape(t) for t in toks if len(t) >= 5) + r')\b',
            re.IGNORECASE,
        )
    for fp in sorted(queue_dir.glob('*.json')):
        try:
            blob = fp.read_text(encoding='utf-8', errors='replace')
            data = json.loads(blob)
        except Exception:
            continue
        fields = []
        if isinstance(data, dict):
            for k in ('id', 'edition', 'title', 'author', 'authorId', 'spec'):
                v = data.get(k)
                if v:
                    fields.append(str(v))
        haystack = ' '.join(fields)
        if not haystack:
            continue
        label = fp.name
        for did, rx in patterns.items():
            if rx.search(haystack):
                matches[did].append(label)
    return matches


def compute_coverage(root: Path = ROOT, queue_dir: Path | None = None) -> dict:
    doctors_data = load_doctors(root / 'data' / 'doctors.js')
    doctors = doctors_data['doctors']
    doctor_ids = set(doctors.keys())
    lib = load_library(root / 'data' / 'library.json')
    works = lib.get('works', [])

    hosted_by_doc: dict[str, list[str]] = {did: [] for did in doctors}
    link_only_by_doc: dict[str, int] = {did: 0 for did in doctors}

    for w in works:
        did = _match_doctor_id(w, doctor_ids)
        if not did:
            continue
        eds = w.get('editions') or []
        live_hosted = [e for e in eds if e.get('text') and not e.get('retired')]
        if live_hosted:
            hosted_by_doc[did].append(w.get('title') or w.get('id') or '')
        else:
            link_only_by_doc[did] += 1

    queue_matches = _scan_queue(queue_dir, doctors)

    rows = []
    for did, d in doctors.items():
        hosted_titles = hosted_by_doc[did]
        hosted_count = len(hosted_titles)
        ext_works = d.get('works') or []
        ext_works_total = len(ext_works)
        ext_works_with_links = sum(1 for ew in ext_works if ew.get('links'))
        ext_pd_links = sum(
            1
            for ew in ext_works
            for lk in (ew.get('links') or [])
            if lk.get('pd') == 'pd'
        )
        ext_gaps = [ew.get('t') for ew in ext_works if ew.get('gap')]
        tradition = 'eastern' if did in EASTERN_DOCTORS else 'western'

        if hosted_count >= 1:
            if hosted_count == 1 and did in PERIPHERAL_ONLY_DOCTORS:
                track = 'peripheral'
            else:
                track = 'covered'
        elif ext_pd_links == 0 or did in TRACK_B_OVERRIDES:
            track = 'track_b_original_translate'
        else:
            track = 'track_a_pd_english'

        rows.append({
            'id': did,
            'name': d.get('name', did),
            'tradition': tradition,
            'hostedCount': hosted_count,
            'hostedTitles': hosted_titles,
            'libraryLinkOnlyCount': link_only_by_doc[did],
            'extWorksTotal': ext_works_total,
            'extWorksWithLinks': ext_works_with_links,
            'extPdLinks': ext_pd_links,
            'extGaps': ext_gaps,
            'queuedMatches': queue_matches[did],
            'track': track,
        })

    summary = {
        'totalDoctors': len(rows),
        'withHostedWorks': sum(1 for r in rows if r['hostedCount'] > 0),
        'zeroHostedWorks': sum(1 for r in rows if r['hostedCount'] == 0),
        'totalHostedDoctorWorks': sum(r['hostedCount'] for r in rows),
        'easternTotal': sum(1 for r in rows if r['tradition'] == 'eastern'),
        'easternZeroHosted': sum(1 for r in rows if r['tradition'] == 'eastern' and r['hostedCount'] == 0),
        'trackCounts': {
            'covered': sum(1 for r in rows if r['track'] == 'covered'),
            'peripheral': sum(1 for r in rows if r['track'] == 'peripheral'),
            'track_a_pd_english': sum(1 for r in rows if r['track'] == 'track_a_pd_english'),
            'track_b_original_translate': sum(1 for r in rows if r['track'] == 'track_b_original_translate'),
        },
        'queueDirChecked': str(queue_dir) if queue_dir else None,
        'doctorsDataGenerated': doctors_data.get('generated'),
        'libraryChecked': lib.get('checked'),
    }

    return {'summary': summary, 'doctors': rows}


def _md_table(rows: list[dict]) -> list[str]:
    lines = [
        '| Doctor | Tradition | Hosted | Ext PD Links | Queued | Notes |',
        '|---|---|---:|---:|---:|---|',
    ]
    for r in rows:
        q = len(r['queuedMatches'])
        if r['hostedTitles']:
            note = ', '.join(r['hostedTitles'][:2])
            if len(r['hostedTitles']) > 2:
                note += f" (+{len(r['hostedTitles']) - 2} more)"
        elif r['extWorksWithLinks'] == 0:
            note = 'No external links in doctors.js'
        else:
            note = f"{r['extWorksWithLinks']}/{r['extWorksTotal']} ext works linked"
        lines.append(
            f"| {r['name']} (`{r['id']}`) | {r['tradition']} | {r['hostedCount']} | "
            f"{r['extPdLinks']} | {q} | {note} |"
        )
    return lines


def format_markdown(report: dict) -> str:
    s = report['summary']
    tc = s['trackCounts']
    rows = report['doctors']
    lines = [
        '# Doctor of the Church Coverage Audit',
        '',
        f"- Total Doctors: **{s['totalDoctors']}** (Eastern: {s['easternTotal']}, zero-hosted Eastern: {s['easternZeroHosted']})",
        f"- Doctors with at least 1 hosted work: **{s['withHostedWorks']}/{s['totalDoctors']}** ({s['totalHostedDoctorWorks']} hosted works total)",
        f"- Doctors with 0 hosted works: **{s['zeroHostedWorks']}**",
        f"- Track breakdown: covered={tc['covered']}, peripheral={tc['peripheral']}, "
        f"track_a_pd_english={tc['track_a_pd_english']}, track_b_original_translate={tc['track_b_original_translate']}",
        f"- Data snapshots: `doctors.js` ({s['doctorsDataGenerated']}), `library.json` ({s['libraryChecked']})",
        '',
    ]
    sections = [
        ('Track A: Zero Hosted, PD English Sources Available', 'track_a_pd_english'),
        ('Track B: Zero Hosted, Original Language and Translation Tranche', 'track_b_original_translate'),
        ('Peripheral Only: Upgrade With Major Works', 'peripheral'),
        ('Covered: At Least One Major Hosted Work', 'covered'),
    ]
    for heading, key in sections:
        subset = [r for r in rows if r['track'] == key]
        lines.append(f'## {heading} ({len(subset)})')
        lines.append('')
        if subset:
            lines.extend(_md_table(subset))
        else:
            lines.append('None.')
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='Compute 38-Doctor coverage audit from library.json and doctors.js.')
    fmt = ap.add_mutually_exclusive_group()
    fmt.add_argument('--markdown', action='store_true', help='Print Markdown report (default)')
    fmt.add_argument('--json', action='store_true', help='Print JSON report')
    ap.add_argument('--queue-dir', type=Path, default=None, help='Optional Paladin queue/specs directory of *.json files')
    ap.add_argument('--root', type=Path, default=ROOT, help='Repository root path')
    args = ap.parse_args(argv)

    report = compute_coverage(root=args.root, queue_dir=args.queue_dir)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(report), end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
