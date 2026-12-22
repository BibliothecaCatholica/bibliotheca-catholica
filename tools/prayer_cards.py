"""Saint prayer cards: a museum painting on the front, a short prayer on the back, printed free from the browser.

Data: data/prayer-cards.json. Images: assets/prayer-cards/<saintId>.webp (900x1260, 5:7).
One renderer serves the static pages (/prayer-cards/, the saint profile and author-page block) and
build_saints.py, which copies each card's fields into data/saints.js for the in-app saint pages.
"""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape


def load():
    return json.loads((ROOT / 'data/prayer-cards.json').read_text())['cards']


def by_saint():
    return {c['saintId']: c for c in load()}


def validate(saints, libw):
    ids = set()
    for c in load():
        i = c['saintId']
        if i in ids:
            raise SystemExit('prayer_cards: duplicate ' + i)
        ids.add(i)
        if i not in saints:
            raise SystemExit('prayer_cards: unknown saint ' + i)
        if not (ROOT / 'assets/prayer-cards' / (i + '.webp')).exists():
            raise SystemExit('prayer_cards: missing image for ' + i)
        a, p = c['art'], c['prayer']
        for k in ('title', 'artist', 'date', 'holder', 'accession', 'license', 'url', 'alt'):
            if not a.get(k):
                raise SystemExit('prayer_cards: %s art needs %s' % (i, k))
        if a['license'] not in ('Public domain', 'CC0'):
            raise SystemExit('prayer_cards: %s art licence must be Public domain or CC0' % i)
        if not p.get('lines') or not p.get('source') or not p.get('kind'):
            raise SystemExit('prayer_cards: %s prayer needs kind, lines and source' % i)
        if p.get('workId') and p['workId'] not in libw:
            raise SystemExit('prayer_cards: %s unknown work %s' % (i, p['workId']))


def credit_line(c):
    a = c['art']
    return ('<cite>' + E(a['title']) + '</cite>. ' + E(a['artist']) + ', ' + E(a['date']) + ', ' + E(a['medium']) + '. '
            + '<a href="' + E(a['url']) + '" target="_blank" rel="noopener">' + E(a['holder']) + '</a> (' + E(a['accession']) + '). ' + E(a['license']) + '.')


def plain_credit(c):
    a = c['art']
    return '%s. %s, %s. %s (%s). %s.' % (a['title'], a['artist'], a['date'], a['holder'], a['accession'], a['license'])


def prayer_html(c):
    L = c['prayer']['lines']
    if len(L) == 1:
        return '<p class="pc-text">\u201c' + E(L[0]) + '\u201d</p>'
    return '<p class="pc-text pc-verse">' + ''.join('<span>' + E(x) + '</span>' for x in L) + '</p>'


def front(c, eager=False):
    return ('<div class="pc-face pc-front"><img src="/assets/prayer-cards/' + E(c['saintId']) + '.webp" width="900" height="1260" alt="' + E(c['art']['alt'])
            + '" decoding="async"' + ('' if eager else ' loading="lazy"') + '><span class="pc-cap">SAINT ' + E(c['name']).upper() + '</span></div>')


def back(c):
    p = c['prayer']
    long = ' pc-long' if sum(len(x) for x in p['lines']) > 150 else ''
    return ('<div class="pc-face pc-back' + long + '"><p class="pc-kind">' + E(p['kind']) + '</p>' + prayer_html(c)
            + '<p class="pc-source">' + E(p['source']) + '</p><p class="pc-credit">' + E(plain_credit(c)) + '<br>Free to read at bibliothecacatholica.com</p></div>')


def pair(c, eager=False):
    return '<div class="pc-pair">' + front(c, eager) + back(c) + '</div>'


def tile(c, libw):
    p = c['prayer']
    sid = c['saintId']
    src = ''
    if p.get('workId') and p['workId'] in libw:
        src = ' <a href="/work/' + E(p['workId']) + '/">Read it here</a>.'
    return ('<section class="pc-tile" id="' + E(sid) + '" aria-labelledby="pc-' + E(sid) + '"><h2 id="pc-' + E(sid) + '">' + E(c['name']) + '</h2>' + pair(c)
            + '<p class="pc-note">' + E(p.get('note', '')) + src + '</p>'
            + '<p class="pc-links"><a href="' + saint_href(sid) + '">All about ' + E(c['name']) + '</a> \u00b7 <button type="button" class="btn ghost" data-print-card="' + E(sid) + '">Print this card</button></p>'
            + '<p class="pc-art">' + credit_line(c) + '</p></section>')


LANDING_LINE = '<p class="home-today pc-landing"><span class="k">Pray</span> <a href="/prayer-cards/">Pray with the saints: free printable prayer cards</a></p>'
_SAINTS = {}


def saint_href(sid):
    s = _SAINTS.get(sid)
    return '/author/' + s['author_id'] + '/' if s and s['tier'] == 1 and s.get('author_id') else '/saints/' + sid + '/'


def set_saints(saints):
    _SAINTS.clear()
    _SAINTS.update({s['id']: s for s in saints})


def index_page(libw):
    return ('<div class="page-head"><div class="eyebrow">Prayer cards</div><h1>Pray with the saints</h1>'
            '<p class="lede">A keepsake card for each saint: a museum painting on the front and a short prayer on the back. The words are copied exactly from a named printing, and most come from books we host. Free to print, as many as you like.</p></div>'
            '<p class="pc-actions"><button type="button" class="btn ghost" data-print-card="all">Print all cards</button></p>'
            '<div class="pc-grid">' + ''.join(tile(c, libw) for c in load()) + '</div>'
            '<p class="pc-small">Use your browser\u2019s print command (or the buttons) and choose card or A6 size; the front and back print on separate sheets. Museum images are open-access works. The museums do not endorse this site. Credits are on each card and on the <a href="/credits/#images">credits page</a>.</p>')


def saint_block(sid, h='h2'):
    """A small block for a saint's page: the card beside a link to print it. '' when the saint has no card."""
    c = by_saint().get(sid)
    if not c:
        return ''
    p = c['prayer']
    return ('<section class="pc-block" aria-label="Prayer card"><' + h + '>Pray with ' + E(c['name']) + '</' + h + '><div class="pc-block-row">' + front(c)
            + '<div class="pc-block-text"><p class="pc-kind">' + E(p['kind']) + '</p>' + prayer_html(c) + '<p class="pc-source">' + E(p['source']) + '</p>'
            '<p><a href="/prayer-cards/#' + E(sid) + '">See and print the card</a></p></div></div></section>')


def credit_items(libw=None):
    return ''.join('<li id="card-' + E(c['saintId']) + '">Prayer card of ' + E(c['name']) + ': ' + credit_line(c) + ' Prayer: ' + E(c['prayer']['source']) + '.</li>' for c in load())


def js_fields():
    """Fields copied into data/saints.js so the in-app saint pages can draw the same block."""
    return {c['saintId']: {'name': c['name'], 'kind': c['prayer']['kind'], 'lines': c['prayer']['lines'], 'source': c['prayer']['source'],
                           'alt': c['art']['alt'], 'credit': plain_credit(c)} for c in load()}
