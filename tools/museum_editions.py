"""Museum Editions: a second, museum-art cover and a plate page for chosen hosted works.

Data: data/museum-editions.json. Images: assets/museum/<workId>-cover-art.webp and <workId>-plate.webp.
The cover is drawn in HTML and CSS (spine plus art), so adding a title needs data and two images only.
Static pages only; the library lists and the standard covers are untouched.
"""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape


def load():
    return json.loads((ROOT / 'data/museum-editions.json').read_text())['editions']


def by_work():
    return {m['workId']: m for m in load()}


def credit_line(m):
    a = m['art']
    return ('<cite>' + E(a['title']) + '</cite>. ' + E(a['artist']) + ', ' + E(a['date']) + ', ' + E(a['medium']) + '. '
            + '<a href="' + E(a['url']) + '" target="_blank" rel="noopener">' + E(a['holder']) + '</a> (' + E(a['accession']) + '). ' + E(a['license']) + '.')


def cover_html(m, w, cls='mcover'):
    return ('<div class="' + cls + '" role="img" aria-label="Museum cover of ' + E(w['title']) + ' by ' + E(w['author']) + '">'
            '<div class="mc-spine"><span class="mc-title">' + E(m['spineTitle']) + '</span><span class="mc-author">' + E(w['author']) + '</span></div>'
            '<img class="mc-art" src="/assets/museum/' + E(m['workId']) + '-cover-art.webp" width="800" height="1600" alt="' + E(m['art']['alt']) + '" decoding="async"></div>')


def work_line(m):
    """One quiet line for the work page."""
    return ('<p class="museum-line">Museum edition. The same text, with a cover from ' + E(m['art']['artist']) + '\u2019s <cite>' + E(m['art']['title'])
            + '</cite> (' + E(m['art']['holder'].split(',')[0]) + '). <a href="/museum-editions/' + E(m['workId']) + '/">See the museum cover</a>.</p>')


def edition_page(m, w):
    a = m['art']
    wid = m['workId']
    line = ''
    if m.get('line'):
        line = ('<blockquote class="museum-quote"><p>' + E(m['line']) + '</p>'
                + ('<footer lang="la"><i>' + E(m['lineLatin']) + '</i></footer>' if m.get('lineLatin') else '') + '</blockquote>')
    body = ('<div class="page-head"><div class="eyebrow">Museum edition</div><h1>' + E(w['title']) + '</h1><p class="lede">' + E(w['author'])
            + '. The same text as the standard edition, with a cover and plate from a museum collection.</p></div>'
            '<div class="museum-grid"><div>' + cover_html(m, w) + '<p class="museum-cap">' + credit_line(m) + '</p></div>'
            '<div class="museum-text">' + line
            + '<p>' + E(a.get('fit', '')) + ' Nothing in the book changes: the words, the checksum and the edition record are the standard ones. Only the cover is different.</p>'
            + ('<p>' + E(m['note']) + '</p>' if m.get('note') else '')
            + '<p><a class="museum-go" href="/work/' + E(wid) + '/">Open the work page</a> · <a href="/#/read/' + E(wid) + '/' + E(m['editionId']) + '">Read it here</a></p>'
            '<p class="museum-small">Museum images are open-access works. The museum does not endorse this site. Credits are on the <a href="/credits/#museum-' + E(wid) + '">credits page</a>.</p></div></div>'
            '<h2>Plate</h2><figure class="museum-plate"><img src="/assets/museum/' + E(wid) + '-plate.webp" alt="' + E(a['alt']) + '" loading="lazy" decoding="async">'
            '<figcaption>' + credit_line(m) + '</figcaption></figure>'
            '<h2>Title page</h2><div class="museum-title-page"><p class="mt-kicker">Bibliotheca Catholica</p><p class="mt-title">' + E(w['title']) + '</p><p class="mt-author">' + E(w['author']) + '</p>'
            '<p class="mt-rule"></p><p class="mt-note">Museum edition. Cover: ' + E(a['title']) + ', ' + E(a['artist']) + ', ' + E(a['holder'].split(',')[0]) + '.</p></div>')
    return body


def index_page(libw):
    rows = []
    for m in load():
        w = libw[m['workId']]
        rows.append('<li class="museum-card"><a href="/museum-editions/' + E(m['workId']) + '/">' + cover_html(m, w, 'mcover mc-small') + '<span class="mc-name">' + E(w['title']) + '</span><span class="mc-by">' + E(w['author']) + '</span></a></li>')
    return ('<div class="page-head"><div class="eyebrow">Preview</div><h1>Museum Editions</h1><p class="lede">A small, curated line: the same hosted texts, each with a cover from an open-access museum work. The standard covers stay as they are.</p></div>'
            '<ul class="museum-list">' + ''.join(rows) + '</ul>')


def credit_items(libw):
    return ''.join('<li id="museum-' + E(m['workId']) + '">Museum cover of ' + E(libw[m['workId']]['title']) + ': ' + credit_line(m) + '</li>' for m in load())
