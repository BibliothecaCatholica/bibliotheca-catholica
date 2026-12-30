"""Saint prayer cards: a museum painting on the front, a short prayer on the back, printed free from the browser.

Data: data/prayer-cards.json. Images: assets/prayer-cards/<saintId>.webp (900x1260, 5:7).
One renderer serves the static pages (/prayer-cards/, the saint profile and author-page block) and
build_saints.py, which copies each card's fields into data/saints.js for the in-app saint pages.
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape


def load():
    cards = json.loads((ROOT / 'data/prayer-cards.json').read_text())['cards']
    for c in cards:
        c.setdefault('id', c['saintId'])
    return cards


def by_saint():
    """saintId -> list of that saint's cards, in display order (Aquinas has two)."""
    out = {}
    for c in load():
        if not c.get('noSaintPage'):
            out.setdefault(c['saintId'], []).append(c)
    return out


def validate(saints, libw):
    ids = set()
    for c in load():
        i = c['id']
        if i in ids:
            raise SystemExit('prayer_cards: duplicate ' + i)
        ids.add(i)
        if c['saintId'] not in saints and not c.get('noSaintPage'):
            raise SystemExit('prayer_cards: unknown saint ' + c['saintId'])
        if not (ROOT / 'assets/prayer-cards' / (i + '.webp')).exists():
            raise SystemExit('prayer_cards: missing image for ' + i)
        a, p = c['art'], c['prayer']
        for k in ('title', 'artist', 'date', 'license', 'alt') + (() if a.get('noHolder') else ('holder', 'accession', 'url')):
            if not a.get(k):
                raise SystemExit('prayer_cards: %s art needs %s' % (i, k))
        if a['license'] not in ('Public domain', 'CC0'):
            raise SystemExit('prayer_cards: %s art licence must be Public domain or CC0' % i)
        if not p.get('lines') or not p.get('source') or not p.get('kind'):
            raise SystemExit('prayer_cards: %s prayer needs kind, lines and source' % i)
        if p.get('workId') and p['workId'] not in libw:
            raise SystemExit('prayer_cards: %s unknown work %s' % (i, p['workId']))


def _acc(a, esc=False):
    n = a.get('accession')
    if not n or n in ('-', 'no number given'):
        return ''
    return ' (' + (E(n) if esc else n) + ')'


def unlink(html_):
    """Credit text without its outside links: the links live on /credits/ only (owner, December 30, 2026)."""
    return re.sub(r'<a href="https?://[^"]*"[^>]*>(.*?)</a>', r'\1', html_)


def credit_line(c, linked=False):
    s = _credit_line(c)
    return s if linked else unlink(s)


def _credit_line(c):
    a = c['art']
    if a.get('noHolder'):
        return '<cite>' + E(a['title']) + '</cite>. ' + E(a['artist']) + ', ' + E(a['date']) + ', ' + E(a['medium']) + '. ' + E(a['license']) + '.' + ((' ' + E(a['note'])) if a.get('note') else '') + ((' <a href="' + E(a['photoUrl']) + '" target="_blank" rel="noopener">Photo file page</a>.') if a.get('photoUrl') else '')
    return ('<cite>' + E(a['title']) + '</cite>. ' + E(a['artist']) + ', ' + E(a['date']) + ', ' + E(a['medium']) + '. '
            + '<a href="' + E(a['url']) + '" target="_blank" rel="noopener">' + E(a['holder']) + '</a>' + _acc(a, True) + '. ' + E(a['license']) + '.' + ((' ' + E(a['note'])) if a.get('note') else ''))


def plain_credit(c):
    a = c['art']
    if a.get('noHolder'):
        return '%s. %s, %s. %s.%s' % (a['title'], a['artist'], a['date'], a['license'], (' ' + a['note']) if a.get('note') else '')
    return '%s. %s, %s. %s%s. %s.%s' % (a['title'], a['artist'], a['date'], a['holder'], _acc(a), a['license'], (' ' + a['note']) if a.get('note') else '')


def prayer_html(c):
    L = c['prayer']['lines']
    if c['prayer'].get('paragraphs'):
        return '<div class="pc-text pc-paras">' + ''.join('<p>' + E(x) + '</p>' for x in L) + '</div>'
    if len(L) == 1:
        t = L[0]
        end = c['prayer'].get('ending')
        body = '<p class="pc-text"><span class="pc-drop">' + E(t[:1]) + '</span>' + E(t[1:]) + '</p>'
        if end:
            return '<div class="pc-pbox">' + body + '<p class="pc-ending">' + E(end) + '</p></div>'
        return body
    return '<p class="pc-text pc-verse">' + ''.join('<span>' + E(x) + '</span>' for x in L) + '</p>'


def front(c, eager=False):
    return ('<div class="pc-face pc-front"><img src="/assets/prayer-cards/' + E(c['id']) + '.webp" width="900" height="1260" alt="' + E(c['art']['alt'])
            + '" decoding="async"' + ('' if eager else ' loading="lazy"') + '><span class="pc-cap">' + E(c.get('caption') or 'SAINT ' + c['name'].upper()) + '</span></div>')


CROSS = '<svg class="pc-cross" viewBox="0 0 14 22" width="14" height="22" aria-hidden="true"><path d="M6 0h2v6h6v2H8v14H6V8H0V6h6z" fill="#b08a2e"/></svg>'


def back(c):
    p = c['prayer']
    n = sum(len(x) for x in p['lines'])
    long = ' pc-long' if n > 430 else ' pc-mid2' if n > 300 else ' pc-mid' if n > 190 else ''
    lead = ''
    if p.get('lead'):
        lead = '<p class="pc-lead">\u201c' + E(p['lead']['text']) + '\u201d <span>' + E(p['lead']['source']) + '</span></p>'
    return ('<div class="pc-face pc-back' + long + '">' + lead + CROSS + '<p class="pc-kind">' + E(p['kind']) + '</p>' + prayer_html(c)
            + '<p class="pc-source">' + E(p['source']) + '</p><p class="pc-credit">' + E(plain_credit(c)) + '<br>Free to read at bibliothecacatholica.com</p></div>')


def pair(c, eager=False):
    return '<div class="pc-pair">' + front(c, eager) + back(c) + '</div>'


def long_tile(c):
    """A full-length prayer (Aquinas before and after Mass): the card front beside the whole prayer, and a print-ready PDF."""
    p = c['prayer']
    cid = c['id']
    return ('<section class="pc-tile pc-longtile" id="' + E(cid) + '" aria-labelledby="pc-' + E(cid) + '"><div class="pc-pair">' + front(c) + '</div><div class="pc-prayer"><p class="pc-kind">' + E(p['kind']) + '</p>'
            '<h2 id="pc-' + E(cid) + '">' + E(c['title']) + '</h2><p class="pc-attr">' + E(p['attribution']) + '</p>' + prayer_html(c)
            + '<p class="pc-source">' + E(p['source']) + '</p><p class="pc-note">' + E(p.get('note', '')) + '</p>'
            + '<p class="pc-links"><a href="' + saint_href(c['saintId']) + '">All about ' + E(c['name']) + '</a> \u00b7 <a class="btn ghost" href="' + E(c['pdf']) + '" download>Print-ready PDF (US Letter, both cards)</a></p>'
            + '<p class="pc-art">' + credit_line(c) + '</p></div></section>')


_SEEN_TILES = set()
_SEEN_NAMES = {}


def tile(c, libw):
    if c['prayer'].get('paragraphs'):
        return long_tile(c)
    p = c['prayer']
    sid = c['saintId']
    uid = sid
    if sid in _SEEN_TILES:  # a saint with two cards: every id on the page stays unique
        uid = c.get('id') or sid + '-2'
    _SEEN_TILES.add(uid)
    label = ' aria-labelledby="pc-' + E(uid) + '"'
    if _SEEN_NAMES.get(c['name']):  # two cards for one name: each landmark needs its own name
        label = ' aria-label="' + E(c['name']) + ', card ' + str(_SEEN_NAMES[c['name']] + 1) + '"'
    _SEEN_NAMES[c['name']] = _SEEN_NAMES.get(c['name'], 0) + 1
    src = ''
    if p.get('workId') and p['workId'] in libw:
        src = ' <a href="/work/' + E(p['workId']) + '/">Read it here</a>.'
    return ('<section class="pc-tile" id="' + E(uid) + '"' + label + '><h2 id="pc-' + E(uid) + '">' + E(c['name']) + '</h2>' + pair(c)
            + '<p class="pc-note">' + E(p.get('note', '')) + src + '</p>'
            + '<p class="pc-links">' + ((('<a href="/work/' + E(p['workId']) + '/">Read the Book of ' + E(c['name']) + '</a>') if p.get('workId') else '') if c.get('noSaintPage') else '<a href="' + saint_href(sid) + '">All about ' + E(c['name']) + '</a>') + ('' if c.get('noSaintPage') and not p.get('workId') else ' \u00b7 ') + '<button type="button" class="btn ghost" data-print-card="' + E(uid) + '">Print this card</button></p>'
            + '<p class="pc-art">' + credit_line(c) + '</p></section>')


LANDING_LINE = '<p class="home-today pc-landing"><span class="k">Pray</span> <a href="/prayer-cards/">Pray with the saints: free printable prayer cards</a> · <a href="/paintings-brought-to-light/">Paintings brought to light</a></p>'
_SAINTS = {}


def saint_href(sid):
    s = _SAINTS.get(sid)
    return '/author/' + s['author_id'] + '/' if s and s['tier'] == 1 and s.get('author_id') else '/saints/' + sid + '/'


def set_saints(saints):
    _SAINTS.clear()
    _SAINTS.update({s['id']: s for s in saints})


def index_page(libw):
    import site_copy
    _SEEN_TILES.clear()
    _SEEN_NAMES.clear()
    return (site_copy.with_art('prayer-cards', '<div class="page-head"><div class="eyebrow">Prayer cards</div><h1>Pray with the saints</h1>'
            '<p class="lede">'+str(len(load()))+' keepsake cards, one for each saint shown here, with a museum painting on the front and a short prayer on the back. The words are copied exactly from a named printing, and most come from books we host. Free to print, as many as you like.</p></div>')
            + '<p class="pc-actions"><button type="button" class="btn ghost" data-print-card="all">Print all cards</button></p>'
            '<div class="pc-grid">' + ''.join(tile(c, libw) for c in load()) + '</div>'
            '<p class="pc-small">Use your browser\u2019s print command (or the buttons) and choose card or A6 size; the front and back print on separate sheets. Museum images are open-access works. The museums do not endorse this site. Credits are on each card and on the <a href="/credits/#images">credits page</a>.</p>')


def saint_block(sid, h='h2'):
    """A small block for a saint's page: each card beside a link to print it. '' when the saint has no card."""
    cs = by_saint().get(sid)
    if not cs:
        return ''
    rows = ''
    for c in cs:
        p = c['prayer']
        text = (('<p class="pc-text">' + E(c['title']) + '</p>') if p.get('paragraphs') else prayer_html(c))
        rows += ('<div class="pc-block-row">' + front(c) + '<div class="pc-block-text"><p class="pc-kind">' + E(p['kind']) + '</p>' + text
                 + (('<p class="pc-attr">' + E(p['attribution']) + '</p>') if p.get('paragraphs') else '') + '<p class="pc-source">' + E(p['source']) + '</p>'
                 '<p><a href="/prayer-cards/#' + E(c['id']) + '">' + ('Read the prayer and print the card' if p.get('paragraphs') else 'See and print the card') + '</a></p></div></div>')
    return '<section class="pc-block" aria-label="Prayer cards"><' + h + '>Pray with ' + E(cs[0]['name']) + '</' + h + '>' + rows + '</section>'


def credit_items(libw=None):
    return ''.join('<li id="card-' + E(c['id']) + '">Prayer card ' + ('' if c['id'] == c['saintId'] else '(' + E(c['prayer']['kind'].lower()) + ') ') + 'of ' + E(c['name']) + ': ' + credit_line(c, True) + ' Prayer: ' + E(c['prayer']['source']) + '.</li>' for c in load())


def js_fields():
    """Fields copied into data/saints.js so the in-app saint pages can draw the same block: saintId -> list of cards."""
    out = {}
    for c in load():
        if c.get('noSaintPage'):
            continue
        p = c['prayer']
        out.setdefault(c['saintId'], []).append({'id': c['id'], 'name': c['name'], 'kind': p['kind'], 'title': c.get('title', ''), 'attribution': p.get('attribution', ''),
                                                 'long': bool(p.get('paragraphs')), 'caption': c.get('caption', ''), 'lines': [] if p.get('paragraphs') else p['lines'],
                                                 'source': p['source'], 'alt': c['art']['alt'], 'credit': plain_credit(c)})
    return out
