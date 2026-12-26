"""Generate /llms-full.txt: a flat, clean Markdown index for AI search and retrieval engines.

Called by tools/build_static.py at build time. Ignored by git (/llms-full.txt) and never committed.
No em-dashes or en-dashes in generated copy; ranges use "to" or plain hyphens.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://bibliothecacatholica.com'
PROV_BASE = 'https://texts.bibliothecacatholica.com/provenance/'


def _clean(text: str | None) -> str:
    if not text:
        return ''
    s = re.sub(r'\s+', ' ', str(text)).strip()
    # Keep flat Markdown free of em-dashes and en-dashes
    s = s.replace('\u2014', ', ').replace('\u2013', '-')
    s = re.sub(r'\s+,', ',', s)
    s = re.sub(r',\s*,', ',', s)
    return s.strip()


def _first_sentence(text: str | None, limit: int = 240) -> str:
    s = _clean(text)
    if not s:
        return ''
    # not after citation abbreviations such as "q." and "a." (II-II, q. 64, a. 7)
    m = re.match(r'^(.+?(?<!\bq)(?<!\ba)(?<!\bQ)(?<!\bA)(?<!\bSt)(?<!\bch)[.!?])(\s|$)', s)
    out = m.group(1) if m else s
    if len(out) > limit:
        out = out[:limit - 1].rsplit(' ', 1)[0].rstrip(' ,;:-') + '...'
    return out


def _load_js_var(path: Path, var_name: str):
    txt = path.read_text(encoding='utf-8').strip()
    prefix = f'window.{var_name}='
    if txt.startswith(prefix):
        txt = txt[len(prefix):].rstrip().rstrip(';')
    return json.loads(txt)


def _translators(edition: dict) -> list[str]:
    names = []
    for c in edition.get('contributors') or []:
        if c.get('role') == 'translator' and c.get('name'):
            n = _clean(c['name'])
            if n and n not in names:
                names.append(n)
    return names


def build(root: Path = ROOT) -> Path:
    flags = json.loads((root / 'data/editorial-flags.json').read_text(encoding='utf-8'))
    skip_books = set(flags.get('books', []))
    lib = json.loads((root / 'data/library.json').read_text(encoding='utf-8'))
    guides = _load_js_var(root / 'data/guides.js', 'GUIDES')
    guide_data = _load_js_var(root / 'data/guide.js', 'GUIDE_DATA')
    summa = json.loads((root / 'data/summa.json').read_text(encoding='utf-8'))
    councils = json.loads((root / 'data/councils.json').read_text(encoding='utf-8'))
    epubs = {}
    epubs_path = root / 'data/epubs.json'
    if epubs_path.exists():
        epubs = json.loads(epubs_path.read_text(encoding='utf-8')).get('epubs', {})

    hosted_works = []
    for w in lib.get('works', []):
        if w['id'] in skip_books:
            continue
        live_hosted = [e for e in w.get('editions', []) if e.get('text') and not e.get('retired')]
        if not live_hosted:
            continue
        hosted_works.append((w, live_hosted))

    lines: list[str] = [
        '# Bibliotheca Catholica: Full Markdown Catalog',
        '',
        '> Free, independent digital Catholic reading room hosting verified public-domain editions of classic Catholic works, the Church Fathers, the Summa Theologiae, Ecumenical Councils, and open CC0 bibliographic datasets. Not officially affiliated with the Vatican or any diocese.',
        '',
        f'- Short index: {SITE}/llms.txt',
        f'- Sitemap: {SITE}/sitemap.xml',
        f'- Sources and credits (checksums and rights basis): {SITE}/credits/',
        f'- Open data (CC0 1.0): {SITE}/data/',
        f'- Licensing split (code AGPL, open data CC0, site writing CC BY 4.0, hosted texts public domain in the USA): {SITE}/licensing/',
        f'- Total hosted works listed below: {len(hosted_works)}',
        '',
        '## How to Cite',
        '',
        f'- Work: {SITE}/work/<id>/ (stable id, as listed below).',
        f'- Chapter or story page of an edition with a chapter map: {SITE}/work/<id>/ch/<slug>/ or {SITE}/work/<id>/story/<slug>/.',
        f'- Summa Theologiae article: {SITE}/summa/<part>/q<N>/a<N>/ (part is 1, 1-2, 2-2, 3, or supp). Summa pages have no paragraph anchors.',
        '- Paragraph: on chapter and story pages each paragraph has id="reading-p-N" (N is its block number in the hosted text), so a link ends in #reading-p-N.',
        '- Edition label: name the edition as its page credits it, for example "Bibliotheca Catholica edition (Place: Publisher, Year)" or "Project Gutenberg #3296". The Edition field of each work below is that label.',
        f'- Each hosted edition has a record on {SITE}/credits/ with its rights basis, source, SHA-256 checksum, and provenance JSON link ({PROV_BASE}<edition-id>.json).',
        '',
        '## Open Data and Feeds',
        '',
        f'- Open data hub (CC0 1.0): {SITE}/data/',
        f'- Dataset manifest: {SITE}/data/open/manifest.json',
        f'- Master catalog JSON (CC0 1.0): {SITE}/data/library.json',
        f'- Atom feed of recently added works: {SITE}/feed.xml',
        f'- OPDS catalog of published EPUBs: {SITE}/opds.xml',
        '',
        '## Guides',
        '',
    ]

    for slug, g in guides.items():
        title = _clean(g.get('title'))
        # Extract lede text from guide HTML as concise description if present
        m = re.search(r'<p class="lede">(.*?)</p>', g.get('html', ''), re.S)
        desc = _first_sentence(re.sub(r'<[^>]+>', '', m.group(1))) if m else ''
        url = f'{SITE}/guides/{slug}/'
        lines.append(f'- [{title}]({url})' + (f': {desc}' if desc else ''))

    lines.extend([
        '',
        '## Hosted Works',
        '',
    ])

    for w, live_hosted in hosted_works:
        e = live_hosted[0]
        wid = w['id']
        title = _clean(w.get('title'))
        author = _clean(w.get('author'))
        url = f'{SITE}/work/{wid}/'
        langs = sorted({_clean(ed.get('language')) for ed in live_hosted if ed.get('language')})
        trans = []
        for ed in live_hosted:
            for t in _translators(ed):
                if t not in trans:
                    trans.append(t)
        has_epub = any(ed['id'] in epubs for ed in live_hosted)
        has_parallel = any((root / 'data/parallel' / f"{ed['id']}.json").exists() for ed in live_hosted)
        parts = [f'By {author}']
        if trans:
            parts.append('trans. ' + ', '.join(trans))
        if langs:
            parts.append('Languages: ' + ', '.join(langs))
        if has_parallel:
            parts.append('Parallel Latin available')
        if has_epub:
            parts.append('EPUB available')
        parts.append('Edition: ' + _clean(e.get('label') or e['id']))
        prov = f'{PROV_BASE}{e["id"]}.json'
        desc = _first_sentence(w.get('description'))
        entry = f'- [{title}]({url}) | ' + ' | '.join(parts) + f' | Provenance: {prov}'
        if desc:
            entry += f' | {desc}'
        lines.append(entry)

    lines.extend([
        '',
        '## Summa Theologiae',
        '',
        f'- [Summa Theologiae Index]({SITE}/summa/): Free online English edition of St. Thomas Aquinas\'s Summa Theologiae, one page per question and article.',
    ])
    for part in summa.get('parts', []):
        p_slug = part['slug']
        p_name = _clean(part['name'])
        p_latin = _clean(part.get('latin'))
        nq = len(part.get('questions', []))
        lines.append(f'- [Summa Theologiae: {p_name} ({p_latin})]({SITE}/summa/{p_slug}/): {nq} questions.')
        for tr in part.get('treatises', []):
            qs = tr.get('questions', [])
            if not qs:
                continue
            first_q, last_q = qs[0], qs[-1]
            t_title = _clean(tr.get('title'))
            lines.append(f'  - [{t_title}]({SITE}/summa/{p_slug}/q{first_q}/): Questions {first_q} to {last_q}.')

    lines.extend([
        '',
        '## Ecumenical Councils',
        '',
        f'- [Ecumenical Councils Hub]({SITE}/councils/): Chronological guide to the 21 ecumenical councils recognized by the Catholic Church.',
    ])
    for c in councils.get('councils', []):
        cname = _clean(c.get('name'))
        cyears = _clean(str(c.get('years', '')))
        csum = _first_sentence(c.get('summary'))
        line = f'- {c["n"]}. {cname} ({cyears})'
        if c.get('work'):
            line += f' | Hosted text: {SITE}/work/{c["work"]}/'
        if csum:
            line += f' | {csum}'
        lines.append(line)

    lines.extend([
        '',
        '## Reading Lists',
        '',
    ])
    for lst in guide_data.get('lists', []):
        lid = lst.get('id')
        lt = _clean(lst.get('t'))
        ld = _first_sentence(lst.get('d'))
        if lid and lt:
            lines.append(f'- [{lt}]({SITE}/reading/{lid}/)' + (f': {ld}' if ld else ''))

    lines.extend([
        '',
        '## Edition Guides',
        '',
    ])
    for ed in guide_data.get('editions', []):
        eid = ed.get('id')
        et = _clean(ed.get('t'))
        ea = _clean(ed.get('a'))
        if eid and et:
            lines.append(f'- [{et}]({SITE}/editions/{eid}/)' + (f' by {ea}' if ea else ''))

    out_path = root / 'llms-full.txt'
    content = '\n'.join(lines) + '\n'
    out_path.write_text(content, encoding='utf-8')
    print(f'llms-full.txt: {len(hosted_works)} hosted works, {len(guides)} guides ({len(content):,} bytes)')
    return out_path


if __name__ == '__main__':
    build()
