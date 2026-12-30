"""The councils by subject: /councils/subjects/ (Micah, Dec 22: baptism, Eucharist, grace, the papacy and so on, each linked to the
exact canon). Built from data/council-subjects.json, which lists for each subject either a whole decree by its own heading (`group`,
exact: Trent's decrees say "On Baptism") or one canon picked by hand (`canon` and the `phrase` that is quoted). Every row quotes the
hosted words (the opening of a canon, or the sentence with the phrase); nothing is summarised. `problems()` lists any entry whose
part, canon, group or phrase is not in the hosted text, and tests/test_council_subjects.py fails on any. Oldest council first.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import canon_anchors as CA  # noqa: E402
import council_intro as CI  # noqa: E402

E = html.escape
TITLE = 'The Councils by Subject'
DESC = 'What the ecumenical councils laid down on baptism, the Eucharist, penance, marriage, grace and the papacy, with each canon linked in the hosted text.'
LEDE = 'What the councils laid down on one subject, with every canon linked to its place in the hosted text. Oldest council first.'
VISIBLE = 3
WORDS = 18
STOP = re.compile(r'^(NOTES?\.?|Elenchus\.?)$', re.I)
NUMERAL = re.compile(r'^\s*(?:\[Page [^\]]*\]\s*)*(?:CANON|Canon)\s+[IVXLCl\d]+\.?[\s.\-:\u2013\u2014]*|^\s*(?:\[Page [^\]]*\]\s*)*\d{1,3}\.\s+')


def _load():
    T = json.loads((ROOT / 'data/text-pages.json').read_text(encoding='utf-8'))['works']
    lib = {w['id']: w for w in json.loads((ROOT / 'data/library.json').read_text(encoding='utf-8'))['works']}
    return T, lib


def _blocks(T, lib, wid):
    d = T[wid]
    e = next(x for x in lib[wid]['editions'] if x['id'] == d['edition'])
    return d, (ROOT / 'data/texts' / (e['id'] + '.txt')).read_text(encoding='utf-8').split('\n\n')


def _span(B, found, i, x):
    """Text of the canon that opens at block i: that block, and the blocks after it up to the next canon, NOTES, or heading."""
    ks = sorted(found)
    nxt = next((k for k in ks if k > i), x['end'] + 1)
    parts = []
    for k in range(i, min(nxt, x['end'] + 1)):
        b = B[k].strip()
        if k > i and (STOP.match(b) or CA.is_group_heading(b)):
            break
        parts.append(b.split('\n', 1)[1] if (k == i and '\n' in b and CA.is_group_heading(b.split('\n', 1)[0])) else b)
    return ' '.join(parts)


def _words(text, n=WORDS):
    w = text.split()
    return ' '.join(w[:n]) + (' …' if len(w) > n else '')


def _quote(text, n=32):
    """The claim a canon states, then its closing words ("let him be anathema."). Trent's canons name an error and then condemn it,
    so an excerpt that stops before the condemnation could be read as the Church's own view. A claim longer than n words is cut
    with a mark, and the closing words still follow."""
    text = ' '.join(re.sub(r'\[Page [^\]]*\]', ' ', text).split())
    m = re.search(r'[;,:\s]*(let (?:him|them) be (?:be )?anathema\.?)\s*$', text, re.I)
    if not m:
        w = text.split()
        return ' '.join(w[:n]) + (' …' if len(w) > n else '')
    claim, tail = text[:m.start()].rstrip(' ;,:'), m.group(1)
    w = claim.split()
    return (' '.join(w) if len(w) <= n + 8 else ' '.join(w[:n]) + ' …') + '; ' + tail if len(w) <= n + 8 else ' '.join(w[:n]) + ' … ' + tail


def _sentence(text, phrase):
    """The sentence of `text` that holds `phrase` (case-insensitive), trimmed to a readable length; None if absent."""
    text = ' '.join(re.sub(r'\[Page [^\]]*\]', ' ', text).split())
    m = re.search(re.escape(phrase), text, re.I)
    if not m:
        return None
    a = max(text.rfind('. ', 0, m.start()), text.rfind('? ', 0, m.start()))
    b = min([x for x in (text.find('. ', m.end()), text.find('; ', m.end())) if x >= 0] or [len(text)])
    s = text[a + 2 if a >= 0 else 0:b + 1].strip()
    w = s.split()
    if len(w) > 34:  # keep the phrase in view
        k = len(' '.join(w[:len(w)]).split(phrase, 1)[0].split())
        lo = max(0, min(k - 10, len(w) - 34))
        s = ('… ' if lo else '') + ' '.join(w[lo:lo + 34]) + ' …'
    return s


def _span_to(text, phrase, to, exact=False):
    """The words from the start of the sentence that holds `phrase` through the first `to` after it (both in the hosted text), so a
    creed or a long sentence is quoted whole rather than cut at its first semicolon; None if either is absent."""
    text = ' '.join(re.sub(r'\[Page [^\]]*\]', ' ', text).split())
    m = re.search(re.escape(phrase), text, re.I)
    e = re.search(re.escape(to), text[m.end():], re.I) if m else None
    if not e:
        return None
    a = max(text.rfind('. ', 0, m.start()), text.rfind('? ', 0, m.start()))
    end = m.end() + e.end()
    if text[end:end + 1] == '.':
        end += 1
    if exact:
        a = m.start() - 2
    out = text[a + 2 if a >= 0 else 0:end].strip().lstrip('"').lstrip()
    return out + ('' if text[end:end + 1] in ('', '.', '"') or out.endswith('.') else ' \u2026')


def resolve(subjects=None):
    """[(subject, [row...]), ...] and the list of problems. A row is {'council': n, 'order': (n, part index, canon),
    'where', 'what', 'href', 'canons': [(number, quote, href)]}."""
    data = subjects or json.loads((ROOT / 'data/council-subjects.json').read_text(encoding='utf-8'))['subjects']
    T, lib = _load()
    cache, problems, out = {}, [], []
    for s in data:
        rows = []
        for en in s['entries']:
            wid, part = en['work'], en['part']
            if wid not in T:
                problems.append((s['id'], 'work not hosted: ' + wid))
                continue
            if wid not in cache:
                cache[wid] = _blocks(T, lib, wid)
            d, B = cache[wid]
            idx = next((k for k, x in enumerate(d['items']) if x['slug'] == part), None)
            if idx is None:
                problems.append((s['id'], 'no part ' + part))
                continue
            x = d['items'][idx]
            found = CA.canon_anchors(B, x['start'], x['end'])
            href = '/work/' + wid + '/' + d['kind'] + '/' + part + '/'
            n = CI.council_of(wid, d['items'], x) or 99
            where = x['title'] if wid != 'council-of-trent' else 'Council of Trent, ' + x['title']
            if 'passage' in en:
                # One passage picked by hand from any hosted work (a creed, a Father, a catechism): the first paragraph of the part
                # that holds `passage`, linked at its own paragraph anchor (reading-p-N, N = the block number in the hosted text).
                k = next((i for i in range(x['start'], x['end'] + 1) if en['passage'].lower() in ' '.join(B[i].split()).lower()), None)
                Bk = re.sub(r'\[\d+\]', '', B[k]) if k is not None else None   # footnote numbers from the scan
                q = _span_to(Bk, en['passage'], en['to'], en.get('exact')) if (k is not None and en.get('to')) else (_sentence(Bk, en['passage']) if k is not None else None)
                if q and ' '.join(Bk.split()).lower().startswith(en['passage'].lower()) and Bk.lstrip()[:1].islower() and not q.startswith('\u2026'):
                    q = '\u2026 ' + q   # the paragraph opens mid-sentence (a page break in the scan), so the quotation does too
                q = re.sub(r'\[\d+\]', '', q) if q else q   # footnote numbers from the scan
                if q:
                    q = re.sub(r'"\s+([^"]*?)\s+"', lambda m: '\u201c' + m.group(1) + '\u201d', q)   # a scan's spaced quotation marks: " The Word " becomes a curly pair
                    q = re.sub(r'(?<!\w)"(?=\w)', '\u201c', q)
                    q = re.sub(r'(?<=\w)"', '\u201d', q)
                    q = re.sub(r"(?<=\w)'(?=\w)", '\u2019', q)
                for a, b in en.get('fix', []):
                    q = q.replace(a, b) if q else q   # a line-break hyphen the printing does not have (checked on the page image)
                if not q:
                    problems.append((s['id'], 'passage %r not in %s' % (en['passage'], part)))
                    continue
                la = None
                if en.get('latin'):
                    # the Latin of the same sentence, from a hosted Latin text (data/parallel/texts/...), start to end
                    L = en['latin']
                    LB = ' '.join((ROOT / L['file']).read_text(encoding='utf-8').split('\n\n')[L['block']].split())
                    a = LB.find(L['from'])
                    b = LB.find(L['to'], a) if a >= 0 else -1
                    if a < 0 or b < 0:
                        problems.append((s['id'], 'Latin %r not in %s block %d' % (L['from'], L['file'], L['block'])))
                    else:
                        la = LB[a:b + len(L['to'])]
                rows.append({'latin': la, 'order': (n if n != 99 else 0, idx, 0), 'year': en.get('year', 9999), 'yearText': en.get('yearText', ''), 'where': en.get('where', x['title']),
                             'what': en.get('what', ''), 'label': en.get('label', ''), 'href': href,
                             'canons': [('', q, href + '#reading-p-' + str(k))], 'single': True, 'passage': True})
                continue
            if 'group' in en:
                sel = [(i, v) for i, v in sorted(found.items()) if en['group'].lower() in v[2].lower()]
                if not sel:
                    problems.append((s['id'], 'no canons under ' + en['group'] + ' in ' + part))
                    continue
                g = sel[0][1][2]
                what = re.sub(r'^(on|of|concerning)\s+(the\s+)?', '', g.strip().rstrip('.'), flags=re.I)
                what = what[:1].upper() + what[1:].lower() if what.isupper() else what
                cs = []
                for i, (aid, num, _) in sel:
                    body = NUMERAL.sub('', _span(B, found, i, x))
                    cs.append((str(num), _quote(body), href + '#' + aid))
                rows.append({'order': (n, idx, 0), 'where': where, 'what': 'On ' + what[:1].lower() + what[1:], 'href': href, 'canons': cs})
            else:
                hit = next(((i, v) for i, v in found.items() if v[1] == en['canon']), None)
                if not hit:
                    problems.append((s['id'], 'no canon %s in %s' % (en['canon'], part)))
                    continue
                i, (aid, num, _) = hit
                text = NUMERAL.sub('', _span(B, found, i, x))
                q = _sentence(text, en['phrase'])
                if not q:
                    problems.append((s['id'], 'phrase %r not in canon %s of %s' % (en['phrase'], num, part)))
                    continue
                rows.append({'order': (n, idx, num), 'year': en.get('year', 9999), 'where': where, 'what': 'Canon %d' % num, 'href': href,
                             'canons': [(str(num), q, href + '#' + aid)], 'single': True})
        rows.sort(key=(lambda r: (r['year'], r['order'])) if s.get('order') == 'date' else (lambda r: r['order']))
        if s.get('order') == 'date':
            for r in rows:
                r['yearLabel'] = r.get('yearText') or ('AD %d' % r['year'] if r['year'] < 9999 else '')
        out.append((s, rows))
    return out, problems


def problems():
    return resolve()[1]


def _row_html(r):
    if r.get('single'):
        n, q, h = r['canons'][0]
        lab = r.get('label') or ('Canon ' + n + '.' if n else '')
        yr = (r['yearLabel'] + ' \u00b7 ') if r.get('yearLabel') else ''
        la = ('<p class="sg-latin" lang="la"><a href="' + E(h) + '">' + E(r['latin']) + '</a></p>') if r.get('latin') else ''
        return ('<li class="sg-row' + (' has-la' if la else '') + '"><p class="sg-where"><a href="' + E(r['href']) + '">' + E(yr + r['where']) + '</a></p>'
                '<p class="sg-quote"><a href="' + E(h) + '">' + ('<b>' + E(lab) + '</b> ' if lab else '') + E(q) + '</a></p>' + la + '</li>')
    cs = ['<li><a href="' + E(h) + '"><b>' + E(n) + '.</b> ' + E(q) + '</a></li>' for n, q, h in r['canons']]
    head, rest = cs[:VISIBLE], cs[VISIBLE:]
    more = ('<details class="sg-more"><summary>Show all ' + str(len(cs)) + '</summary><ol start="' + str(VISIBLE + 1) + '">' + ''.join(rest) + '</ol></details>') if rest else ''
    return ('<li class="sg-row"><p class="sg-where"><a href="' + E(r['href']) + '">' + E(r['where']) + '</a> <span>' + E(r['what']) + '</span></p>'
            '<ol class="sg-canons">' + ''.join(head) + '</ol>' + more + '</li>')


def body():
    res, prob = resolve()
    nav = ''.join('<a href="#sg-' + E(s['id']) + '">' + E(s['title']) + '</a>' for s, rows in res if rows)
    secs = ''
    for s, rows in res:
        if rows:
            secs += ('<section class="sg-subject" id="sg-' + E(s['id']) + '"><h2>' + E(s['title']) + '</h2>' +
                     ('<p class="sg-desc">' + E(s['note']) + '</p>' if s.get('note') else '') +
                     '<ul class="sg-list">' + ''.join(_row_html(r) for r in rows) + '</ul></section>')
    return ('<div class="page-head has-art plain-band sg-head"><div class="eyebrow">Church Documents</div><h1>' + E(TITLE) + '</h1>'
            '<p class="lede">' + E(LEDE) + '</p><p class="sg-form">Trent\'s canons name an error and then condemn it.</p></div>'
            '<div class="sg-body"><nav class="sg-nav" aria-label="Subjects">' + nav + '</nav>' + secs +
            '<p class="small sg-note">Quoted words are the hosted text. Subjects are chosen by hand; a canon that is not listed may still touch the subject. '
            'The Second Vatican Council is linked on <a href="/councils/">the councils page</a>, not hosted here. '
            '<a href="/magisterium/trinity/">The Trinity, in its own page</a> '
            '<a href="/councils/">All twenty-one councils</a></p></div>')


# --- Church Documents, one page per teaching: /magisterium/trinity/ (Micah, Dec 30: "The Trinity", a full-width painting, the passages, nothing explained)
LATIN_MIN = 5   # the switch appears only when at least this many passages have their Latin (Micah via the coordinator, Dec 30: a switch that works for one in six would feel broken)
PAGE_ORDER = ['trinity', 'eucharist', 'our-lady', 'papacy']   # the order of the teachings on /magisterium/


def _pages():
    return json.loads((ROOT / 'data/church-documents.json').read_text(encoding='utf-8'))['pages']


def page_ids():
    return [k for k in PAGE_ORDER if k in _pages()]


def page_meta(page):
    return _pages()[page]


def page_href(page):
    return '/magisterium/' + page + '/'


def page_data(page='trinity'):
    m = _pages()[page]
    return {'id': page, 'title': m['title'], 'order': m.get('order'), 'entries': m['entries']}


def page_problems(page=None):
    return [p for k in ([page] if page else page_ids()) for p in resolve([page_data(k)])[1]]


def page_body(page='trinity'):
    m = page_meta(page)
    res, prob = resolve([page_data(page)])
    s, rows = res[0]
    a = m['art']
    pre = a['prefix']
    ss = ', '.join('/assets/hero/%s-%d.webp %dw' % (pre, w, w) for w in a['sizes'])
    phone = ''
    if a.get('phone'):
        phone = ('<source media="(max-width: 720px)" srcset="/assets/hero/%s-640.webp 640w, /assets/hero/%s-1000.webp 1000w, /assets/hero/%s-1500.webp 1500w" sizes="100vw" width="1500" height="1158">'
                 % (a['phone'], a['phone'], a['phone']))
    pic = ('<figure class="cd-hero cd-a' + (' cd-arch' if a.get('arch') else '') + '"><picture>' + phone +
           '<img src="/assets/hero/%s-1000.webp" srcset="%s" sizes="100vw" width="%d" height="%d" fetchpriority="high" decoding="async" alt="%s">'
           '</picture></figure>') % (pre, ss, a['w'], a['h'], E(m['alt']))
    toggle = ('<div class="cd-toggle" role="group" aria-label="Language"><button type="button" data-cd="en" aria-pressed="true">English</button>'
              '<button type="button" data-cd="la" aria-pressed="false">English and Latin</button></div>') if sum(1 for r in rows if r.get('latin')) >= LATIN_MIN else ''
    return (pic + '<div class="page-head has-art plain-band cd-head"><div class="eyebrow">Church Documents</div><h1>' + E(m['title']) + '</h1>' + toggle + '</div>'
            '<div class="sg-body cd-page"><ul class="sg-list">' + ''.join(_row_html(r) for r in rows) + '</ul></div>')


def teachings_links():
    """The line of teaching pages at the top of /magisterium/ (councils_page.MAGISTERIUM_LINK holds the same text; tests keep them in step)."""
    return ''.join('<a href="%s">%s</a>' % (page_href(k), E(page_meta(k)['title'])) for k in page_ids())


if __name__ == '__main__':
    r, p = resolve()
    for s, rows in r:
        print('%-14s %d rows, %d canons' % (s['id'], len(rows), sum(len(x['canons']) for x in rows)))
    print('problems:', p)


def teaching_cards():
    """The teachings as painted arches people can tap: the top of /magisterium/ (tools/build_static.py)."""
    li = ''
    for k in page_ids():
        m = page_meta(k)
        a = m['art']
        li += ('<li><a class="sg-arch" href="%s" aria-label="%s"><img src="/assets/hero/%s-640.webp" width="640" height="%d" decoding="async" alt="" style="object-position:%s;transform:scale(%s)"></a>'
               '<p class="sg-n"><a href="%s">%s</a></p></li>') % (page_href(k), E(m['title']), a['prefix'], round(640 * a['h'] / a['w']), a.get('pos', '50% 22%'), a.get('zoom', 1), page_href(k), E(m['title']))
    return '<ul class="saint-gallery cd-arches">' + li + '</ul>'


HOSTED_DOCUMENTS = [
    ('seven-ecumenical-councils', 'The first seven councils, Nicaea to Nicaea II, in Percival\u2019s translation'),
    ('disciplinary-decrees-of-the-general-councils', 'The canons of the eighth to the eighteenth councils, in Schroeder\u2019s translation'),
    ('council-of-trent', 'The Council of Trent, canons and decrees'),
    ('dogmatic-constitutions-of-the-first-vatican-council', 'The First Vatican Council, Dei Filius and Pastor Aeternus'),
    ('dogmatic-canons-and-decrees', 'Trent, the Immaculate Conception, the Syllabus and the Vatican Council in one volume'),
    ('catechism-of-the-council-of-trent', 'The Roman Catechism, for parish priests, 1566'),
    ('explanation-baltimore-catechism', 'The Baltimore Catechism explained'),
    ('great-encyclical-letters-leo-xiii', 'The encyclicals of Leo XIII, including Rerum Novarum and Satis Cognitum'),
]


def hosted_documents_html(lib):
    """The Church documents we host, one line each (Church Documents page). `lib` is data/library.json."""
    by = {w['id']: w for w in lib['works']}
    li = ''
    for wid, line in HOSTED_DOCUMENTS:
        if wid in by:
            li += '<li><a href="/work/%s/">%s</a> <span class="small">%s</span></li>' % (wid, E(by[wid]['title']), E(line))
    return '<ul class="cd-hosted">' + li + '</ul>'


LANDING_ALT = ("Painting: a monastery on a mountain ledge glows rose and gold in the setting sun above a dark gorge.")


def landing_hero(title, lede):
    """The opening of /magisterium/ (Dec 30, 2026): Church’s Monastery of San Pedro across the full width, the title set on its dark left side."""
    return ('<section class="cd-landing"><picture>'
            '<source media="(max-width: 720px)" srcset="/assets/hero/church-landing-phone-640.webp 640w, /assets/hero/church-landing-phone-1000.webp 1000w, /assets/hero/church-landing-phone-1500.webp 1500w" sizes="100vw" width="1500" height="1543">'
            '<img src="/assets/hero/church-landing-monastery-1400.webp" srcset="/assets/hero/church-landing-monastery-640.webp 640w, /assets/hero/church-landing-monastery-1000.webp 1000w, /assets/hero/church-landing-monastery-1400.webp 1400w, /assets/hero/church-landing-monastery-2000.webp 2000w" sizes="100vw" width="2000" height="858" fetchpriority="high" decoding="async" alt="' + E(LANDING_ALT) + '">'
            '</picture><div class="cd-lt"><div class="eyebrow">Bibliotheca Catholica</div><h1>' + E(title) + '</h1><p>' + E(lede) + '</p></div></section>'
            '<p class="art-credit painted-credit">Frederic Edwin Church, <cite>The Monastery of San Pedro</cite>, 1879. Cleveland Museum of Art, CC0. <a href="/credits/#art-magisterium">Image credits</a></p>')
