#!/usr/bin/env python3
"""Catholic Encyclopedia (1913), English Wikisource: read the downloaded Page: wikitext and propose reference entries.

Design: docs/REFERENCE-FILES.md (owner decisions of December 7, 2026). Source register id: `ce1913-wikisource`.
The download (`pages.jsonl.gz`, one scanned page a line: title, revid, proofread quality, wikitext) lives on Paladin
under ~/bibliotheca/downloads/reference/ce1913-wikisource/, never in this repository.

Only pages a Wikisource editor marked Proofread (quality 3) or Validated (quality 4) are used. Every string this module
proposes is cut from `page_text()` of its page, so the check in tools/reference/check_reference.py can find it there
letter for letter.

    python3 tools/reference/ce1913.py SRC_DIR OUT_DIR      # writes persons-proposed.json and latin-proposed.tsv
    python3 tools/reference/ce1913.py --assemble OUT_DIR LABELS.tsv TITLE_LABELS.tsv JOB   # writes data/reference/ files
"""
import collections, gzip, json, re, sys, unicodedata
from pathlib import Path

SOURCE = 'ce1913-wikisource'
MIN_QUALITY = 3
KEEP_FIRST = {'sc', 'smallcaps', 'small-caps', 'uc', 'nowrap', 'i', 'em', 'larger', 'smaller', 'x-larger', 'x-smaller',
              'c', 'center', 'centre', 'right', 'left', 'u', 'hws', 'hwe', 'bold', 'b', 'nop', 'fs', 'font-size'}
KEEP_LAST = {'lang', 'polytonic', 'greek', 'hebrew'}


def pages(src):
    with gzip.open(Path(src) / 'pages.jsonl.gz', 'rt', encoding='utf-8') as f:
        for line in f:
            yield json.loads(line)


def _template(m):
    parts = [p.strip() for p in m.group(1).split('|')]
    name = parts[0].lower().replace('_', ' ').strip()
    args = [p for p in parts[1:] if '=' not in p and not re.fullmatch(r'[\d.]+(em|px|%)?', p)]
    if not args:
        return ' ' if name in ('gap', 'nop', 'dhr', 'br') else ''
    if name in KEEP_LAST:
        return args[-1]
    if name in KEEP_FIRST or name.startswith('sc'):
        return args[0]
    if name in ('hws', 'hwe'):
        return args[0]
    return ''


def wikitext_to_text(t, keep_italics=False):
    """Plain text of one page body: headers and footers, tags, templates and links removed. With keep_italics, the ''
    markers stay (bold markers ''' always go) so italic spans can be found."""
    t = re.sub(r'<noinclude>.*?</noinclude>', '', t, flags=re.S)
    t = re.sub(r'<ref[^>/]*/>', '', t)
    t = re.sub(r'<section[^>]*/>', '\n', t)
    t = re.sub(r'<br\s*/?>', ' ', t)
    t = re.sub(r'</?[a-zA-Z][^>]*>', '', t)
    for _ in range(6):
        t2 = re.sub(r'\{\{([^{}]*)\}\}', _template, t)
        if t2 == t:
            break
        t = t2
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r'\[https?://\S+ ([^\]]*)\]', r'\1', t)
    t = t.replace('&nbsp;', ' ').replace('&#32;', ' ')
    t = t.replace("'''", '')
    if not keep_italics:
        t = t.replace("''", '')
    return re.sub(r'[ \t]+', ' ', t)


def page_text(p):
    """The text a proposed string must occur in: the page body with all markup removed."""
    return wikitext_to_text(p['text'])


SECTION = re.compile(r'<section\s+begin\s*=\s*"?([^"/>]+?)"?\s*/>(.{0,1500})', re.S)
LEAD = re.compile(r"^\s*(?:\{\{[^{}]*\}\}\s*)*'''(.+?)'''(.*)", re.S)
LANG = {'lat': 'la', 'latin': 'la', 'ital': 'it', 'it': 'it', 'italian': 'it', 'span': 'es', 'sp': 'es', 'spanish': 'es',
        'fr': 'fr', 'french': 'fr', 'ger': 'de', 'germ': 'de', 'german': 'de', 'ir': 'ga', 'irish': 'ga', 'gael': 'ga',
        'gr': 'grc', 'greek': 'grc', 'port': 'pt', 'portuguese': 'pt', 'dutch': 'nl', 'flem': 'nl', 'pol': 'pl',
        'hung': 'hu', 'bohem': 'cs', 'arab': 'ar', 'syr': 'syr', 'heb': 'he', 'welsh': 'cy', 'eng': 'en', 'english': 'en'}
PERSON = re.compile(r'\b(b\.|born|d\.|died|fl\.|flourished)\s', re.I)
TITLED = re.compile(r'\b(Saint|Blessed|Venerable|Pope|Antipope|Cardinal)\b')
NOT_PERSON = re.compile(r'^(Diocese|Archdiocese|Vicariate|Prefecture|Abbey|Abbeys|Monastery|Council|Councils|Synod|Order|Orders|'
                        r'Congregation|Church|Cathedral|University|College|Province|Kingdom|Feast|Feasts|Saints|Popes)\b')


def _variants(after):
    """Variant spellings printed in the first parenthesis right after the headword: '(also Aistulf, Astulph)',
    '(Lat. Aidanus)'. Returns [(form, lang)]."""
    m = re.search(r"\(([^()]{1,200})\)", after[:160])
    if not m or re.search(r"\b(b\.|born|d\.|died)\s", after[:m.start()]):
        return []
    out = []
    for piece in re.split(r',|;|\bor\b|\band\b', m.group(1)):
        piece = re.sub(r'^\s*(also|called|surnamed|or|and|properly|more correctly|sometimes)\b\s*', '', piece.strip(), flags=re.I)
        lang = None
        lm = re.match(r'^([A-Z][a-z]{1,10})\.?\s+(.*)$', piece)
        if lm and lm.group(1).lower().rstrip('.') in LANG:
            lang, piece = LANG[lm.group(1).lower().rstrip('.')], lm.group(2)
        piece = piece.strip(' .:')
        if not piece or not piece[0].isupper() or len(piece.split()) > 5 or re.search(r'\d', piece):
            continue
        out.append((piece, lang))
    return out


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def propose_persons(src):
    """One candidate per article lead that reads like a person: a bold headword followed, in the first 400 characters,
    by a birth, death or floruit mark, or a headword with Saint, Blessed, Pope and the like. A local model gives a
    second, independent sort later; only candidates both sorts call a person are kept."""
    out = []
    for p in pages(src):
        if (p.get('quality') or 0) < MIN_QUALITY:
            continue
        text = page_text(p)
        for m in SECTION.finditer(p['text']):
            section, body = m.group(1).strip(), m.group(2)
            lead = LEAD.match(re.sub(r'<[^>]+>', '', body))
            if not lead:
                continue
            head = wikitext_to_text(lead.group(1)).strip(' ,.')
            after = wikitext_to_text(lead.group(2))
            if not head or len(head) > 80 or NOT_PERSON.match(head) or head not in text:
                continue
            first = after[:400]
            rule = bool(PERSON.search(first)) or bool(TITLED.search(head))
            fm = re.match(r"\s*,?\s*([A-Z][^,;:()\d]{1,60}?)\s*[,(;]", after)
            forenames = fm.group(1).strip() if fm and len(fm.group(1).split()) <= 5 and fm.group(1).strip() in text else None
            if forenames and re.match(r"^(Saint|Pope|Blessed|Archbishop|Bishop|Abbot|King|Queen|Emperor|Cardinal|an?|the)\b", forenames, re.I):
                forenames = None
            vs = [(f, l) for f, l in _variants(after) if f in text and f != head]
            out.append({'section': section, 'page': p['title'], 'revid': p['revid'], 'quality': p['quality'],
                        'headword': head, 'forenames': forenames, 'variants': vs, 'rule': rule, 'lead': (head + after)[:320].replace('\n', ' ')})
    return out


ITALIC = re.compile(r"''(.+?)''", re.S)
WORD = re.compile(r"[A-Za-zÀ-ÿæœÆŒſ]+")
LATIN_STRONG = set('est sunt quae quod qui cum ad ut sed atque enim autem vero ejus eius eorum earum nobis vobis omnes omnium '
                   'omnibus dei domini christi sancti sanctae sanctorum ecclesiae esse fuit erat sit non ex ab sub quam quibus '
                   'cujus cuius nostri nostra nostrae deo deum dominus christus ecclesia libri liber opera quoque nisi ergo '
                   'tamen igitur etiam hujus huius ipse ipsa ipsum unde ubi apud contra inter super secundum'.split())
OTHER_LANG = set('le la les des du un une und der die das ein eine il lo gli della delle di del dei degli los las y el una '
                 'con por para nel nella sur pour avec dans zur zum von für über ist'.split())


def latin_spans(p):
    """Italic spans on a proofread page that read as Latin: at least two distinct strong Latin words and no marker of
    French, Italian, Spanish or German. Titles and phrases with a single Latin marker are left out (too easily another
    language)."""
    t = wikitext_to_text(p['text'], keep_italics=True)
    for m in ITALIC.finditer(t):
        span = m.group(1).replace('\n', ' ').strip()
        words = [w.lower() for w in WORD.findall(span)]
        if len(words) < 2:
            continue
        strong = {w for w in words if w in LATIN_STRONG}
        if len(strong) >= 2 and not any(w in OTHER_LANG for w in words):
            yield span


def propose_latin(src):
    """Latin word forms from Latin italic spans: form -> (count, first page, revid)."""
    forms = collections.OrderedDict()
    for p in pages(src):
        if (p.get('quality') or 0) < MIN_QUALITY:
            continue
        text = page_text(p)
        for span in latin_spans(p):
            for w in WORD.findall(span):
                if len(w) < 3 or not re.search(f'(?<![A-Za-zÀ-ÿæœÆŒſ]){re.escape(w)}(?![A-Za-zÀ-ÿæœÆŒſ])', text):
                    continue
                c = forms.get(w)
                forms[w] = (c[0] + 1, c[1], c[2]) if c else (1, p['title'], p['revid'])
    return forms


TITLE_PREFIX = 'Catholic Encyclopedia (1913)/'
TITLE_SKIP = re.compile(r'^(Diocese|Archdiocese|Vicariate|Prefecture|Abbey|Abbacy|Abbeys|Monastery|Council|Councils|Synod|'
                        r'Order|Orders|Congregation|Church|Cathedral|University|College|Province|Kingdom|Feast|Feasts|'
                        r'Popes|Sisters|Brothers|School|Schools|Society|Institute|Religious|Sacred|Holy|Our Lady)\b')


def titles(src):
    with gzip.open(Path(src) / 'titles.jsonl.gz', 'rt', encoding='utf-8') as f:
        return [json.loads(line) for line in f]


def propose_titles(src):
    """Article titles (typed by Wikisource editors, all volumes) that may name a person. Two local models each sort
    them; only titles both call a person are kept."""
    out = []
    for r in titles(src):
        name = re.sub(r'\s*\([^()]*\)\s*$', '', r['title'][len(TITLE_PREFIX):]).strip()
        if not name or not name[0].isupper() or TITLE_SKIP.match(name):
            continue
        out.append({'title': r['title'], 'revid': r['revid'], 'name': name})
    return out


def kind(head):
    if re.search(r'\bPope\b', head):
        return 'pope'
    if re.search(r'\b(Saint|Saints|St\.)\b', head):
        return 'saint'
    if re.search(r'Blessed|Bl[.]', head):
        return 'blessed'
    return 'other'


def assemble(proposed_dir, labels, title_labels, root, job):
    """Write data/reference/persons.json and data/reference/latin/forms.tsv from the proposals. A person is kept only
    if the rule above and the local model's independent sort (LABELS: TSV of page, section, P or N) both call it one."""
    proposed_dir, root = Path(proposed_dir), Path(root)
    model = {}
    for line in Path(labels).read_text(encoding='utf-8').splitlines():
        parts = line.split('\t')
        if len(parts) == 3:
            model[(parts[0], parts[1])] = parts[2].strip()
    saints = json.loads((root / 'data/saints-aliases.json').read_text(encoding='utf-8'))['aliases']
    authors = {a['name'].lower(): a['id'] for a in json.loads((root / 'data/catholic-hub.json').read_text(encoding='utf-8'))['authors']}
    norm = lambda s: re.sub(r'[^a-z ]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip()
    entries, seen = [], set()
    for c in json.loads((proposed_dir / 'persons-proposed.json').read_text(encoding='utf-8')):
        if not c['rule'] or model.get((c['page'], c['section'])) != 'P':
            continue
        vol_page = re.sub(r'^Page:Catholic Encyclopedia, volume (\d+)\.djvu/(\d+)$', r'v\1-p\2', c['page'])
        i = slug(c['headword']) or slug(c['section'])
        if i in seen:
            i = f'{i}-{vol_page}'
        seen.add(i)
        loc = f"{c['page']}#{c['section']}"
        n = norm(c['headword'].replace(',', ' '))
        flipped = ' '.join(reversed([x.strip() for x in c['headword'].split(',', 1)])) if ',' in c['headword'] else ''
        entries.append({
            'id': i, 'domain': 'persons', 'canonical': c['headword'], 'forenames': c.get('forenames'), 'kind': kind(c['headword']),
            'links': {'wikidata': None, 'saint': saints.get(n) or (saints.get(norm(flipped)) if flipped else None),
                      'author': authors.get(c['headword'].lower()) or (authors.get(flipped.lower()) if flipped else None)},
            'variants': [{'form': f, 'lang': l or 'en', 'type': 'language' if l and l != 'en' else 'spelling',
                          'src': SOURCE, 'loc': loc, 'revid': c['revid']} for f, l in c['variants']],
            'sources': [{'src': SOURCE, 'loc': loc, 'revid': c['revid']}],
            'added': {'job': job}})
    both = {line.split('\t')[0] for line in Path(title_labels).read_text(encoding='utf-8').splitlines() if line.strip()}
    have = {e['canonical'] for e in entries}
    for c in json.loads((proposed_dir / 'titles-proposed.json').read_text(encoding='utf-8')):
        name = c['name']
        if c['title'] not in both or name in have:
            continue
        have.add(name)
        i = slug(name) or slug(c['title'])
        if i in seen:
            i = f'{i}-{c["revid"]}'
        seen.add(i)
        entries.append({
            'id': i, 'domain': 'persons', 'canonical': name, 'forenames': None, 'kind': kind(name),
            'links': {'wikidata': None, 'saint': saints.get(norm(name)), 'author': authors.get(name.lower())},
            'variants': [], 'sources': [{'src': SOURCE, 'loc': c['title'], 'revid': c['revid']}], 'added': {'job': job}})
    excluded = {l.split('\t')[0] for l in (root / 'data/reference/excluded.tsv').read_text(encoding='utf-8').splitlines()[1:]}
    entries = [e for e in entries if e['canonical'] not in excluded]
    used = set()
    for e in entries:  # two articles can give the same slug: number the later ones
        base, n = e['id'], 2
        while e['id'] in used:
            e['id'], n = f'{base}-{n}', n + 1
        used.add(e['id'])
    entries.sort(key=lambda e: e['id'])
    ref = root / 'data/reference'
    (ref / 'latin').mkdir(parents=True, exist_ok=True)
    with open(ref / 'persons.json', 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n "about": "Persons from sourced references (docs/REFERENCE-FILES.md). Names and variants only; facts stay in '
                'data/saints.json and data/catholic-hub.json. Generated by tools/reference/ce1913.py; checked by '
                'tools/reference/check_reference.py.",\n "entries": [\n')
        f.write(',\n'.join('  ' + json.dumps(e, ensure_ascii=False) for e in entries))
        f.write('\n ]\n}\n')
    rows = []
    for line in (proposed_dir / 'latin-proposed.tsv').read_text(encoding='utf-8').splitlines()[1:]:
        form, _n, page, rev = line.split('\t')
        if form not in excluded:
            rows.append((form, page, rev))
    rows.sort()
    with open(ref / 'latin/forms.tsv', 'w', encoding='utf-8', newline='\n') as f:
        f.write('form\tlemma\tsource_id\tlocator\trevid\n')
        for form, page, rev in rows:
            f.write(f'{form}\t\t{SOURCE}\t{page}\t{rev}\n')
    print(json.dumps({'persons': len(entries), 'variants': sum(len(e['variants']) for e in entries), 'latin': len(rows),
                      'linkedSaints': sum(1 for e in entries if e['links']['saint']),
                      'linkedAuthors': sum(1 for e in entries if e['links']['author'])}))


def main(src, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    persons = propose_persons(src)
    (out / 'persons-proposed.json').write_text(json.dumps(persons, ensure_ascii=False, indent=0))
    latin = propose_latin(src)
    (out / 'titles-proposed.json').write_text(json.dumps(propose_titles(src), ensure_ascii=False, indent=0))
    with open(out / 'latin-proposed.tsv', 'w', encoding='utf-8') as f:
        f.write('form\tcount\tpage\trevid\n')
        for w, (n, page, rev) in latin.items():
            f.write(f'{w}\t{n}\t{page}\t{rev}\n')
    print(json.dumps({'persons_candidates': len(persons), 'persons_rule': sum(x['rule'] for x in persons),
                      'latin_forms': len(latin)}))


if __name__ == '__main__':
    if sys.argv[1] == '--assemble':  # --assemble PROPOSED_DIR LABELS.tsv TITLE_LABELS.tsv JOB
        assemble(sys.argv[2], sys.argv[3], sys.argv[4], Path(__file__).resolve().parents[2], sys.argv[5])
    else:
        main(sys.argv[1], sys.argv[2])
