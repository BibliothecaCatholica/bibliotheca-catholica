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


def corrected_note(a):
    if not a.get('corrected'):
        return ''
    return (' Colour lightly corrected; <a href="' + E(a['url']) + '" target="_blank" rel="noopener">see the museum\'s original</a>.')


def credit_line(m):
    a = m['art']
    return ('<cite>' + E(a['title']) + '</cite>. ' + E(a['artist']) + ', ' + E(a['date']) + ', ' + E(a['medium']) + '. '
            + '<a href="' + E(a['url']) + '" target="_blank" rel="noopener">' + E(a['holder']) + '</a> (' + E(a['accession']) + '). '
            + (('<a href="' + E(a['license_url']) + '" target="_blank" rel="noopener">' + E(a['license']) + '</a>') if a.get('license_url') else E(a['license'])) + '.' + corrected_note(a) + (' ' + E(a['note']) if a.get('note') else ''))


def cover_html(m, w, cls='mcover'):
    return ('<div class="' + cls + '" role="img" aria-label="Museum cover of ' + E(w['title']) + ' by ' + E(w['author']) + '">'
            '<div class="mc-spine"><span class="mc-title">' + E(m['spineTitle']) + '</span><span class="mc-author">' + E(w['author']) + '</span></div>'
            '<img class="mc-art" src="/assets/museum/' + E(m['workId']) + '-cover-art.webp" width="800" height="1600" alt="' + E(m['art']['alt']) + '" decoding="async"></div>')


def work_line(m):
    """One quiet line for the work page."""
    return ('<p class="museum-line">Museum edition. The same text, with a cover from ' + E(m['art']['artist']) + '\u2019s <cite>' + E(m['art']['title'])
            + '</cite> (' + E(m['art']['holder'].split(',')[0]) + '). <a href="/museum-editions/' + E(m['workId']) + '/">See the museum cover</a>.</p>')


def about_html(m):
    """Two short paragraphs of reading text: what the painting shows, and a line or two quoted from the hosted book."""
    if not (m.get('aboutArt') and m.get('aboutText')):
        return ''
    return ('<section class="museum-about" aria-labelledby="ma-h"><h2 id="ma-h">About this edition</h2>'
            '<p>' + E(m['aboutArt']) + '</p><p>' + E(m['aboutText']) + '</p></section>')


def edition_page(m, w):
    a = m['art']
    wid = m['workId']
    main = m.get('titleMain') or w['title']
    sub = m.get('titleSub') or ''
    quote = ''
    if m.get('line'):
        quote = ('<blockquote class="museum-quote"><p>' + E(m['line']) + '</p>'
                 + ('<footer lang="la"><i>' + E(m['lineLatin']) + '</i></footer>' if m.get('lineLatin') else '')
                 + ('<footer>' + E(m['lineRef']) + '</footer>' if m.get('lineRef') else '') + '</blockquote>')
    notes = ''
    if m.get('workNote'):
        notes += '<p><span class="mt-k">A note on the work</span> ' + E(m['workNote']) + '</p>'
    if m.get('textSource'):
        notes += '<p><span class="mt-k">Text</span> ' + E(m['textSource']) + '</p>'
    back = ('<p class="kc-quote">\u201c' + E(m['line']) + '\u201d</p><p class="kc-by">' + (E(m['lineRef']) + '. ' if m.get('lineRef') else '') + E(w['author']) + ', ' + E(w['title']) + '</p>'
            + ('<p class="kc-la" lang="la"><i>' + E(m['lineLatin']) + '</i></p>' if m.get('lineLatin') else '')
            if m.get('line') else '<p class="kc-quote">' + E(main) + '</p><p class="kc-by">' + E(w['author']) + '</p>')
    short = a['holder'].split(',')[0]
    return ('<div class="museum-page"><div class="page-head"><div class="eyebrow">Museum edition</div><h1>' + E(w['title']) + '</h1><p class="lede">' + E(w['author'])
            + '. The same text as our free reading edition, with a museum cover.</p></div>'
            '<div class="museum-grid"><div>' + cover_html(m, w) + '<p class="museum-cap">' + credit_line(m) + '</p></div>'
            '<div class="museum-text">' + quote
            + '<p>' + E(a.get('fit', '')) + '</p>'
            + '<p><a class="museum-go" href="/work/' + E(wid) + '/">Open the work page</a> \u00b7 <a href="/#/read/' + E(wid) + '/' + E(m['editionId']) + '">Read it here</a> \u00b7 <a href="/museum-editions/' + E(wid) + '/#keepsake" class="museum-jump">Printable card</a></p>'
            '<p class="museum-small">Museum images are open-access works. The museum does not endorse this site. Credits are on the <a href="/credits/#museum-' + E(wid) + '">credits page</a>.</p></div></div>'
            + about_html(m)
            + '<section class="museum-band" aria-labelledby="mp-h"><h2 id="mp-h" class="sr-only">Plate</h2><figure class="museum-plate"><img src="/assets/museum/' + E(wid) + '-plate.webp" alt="' + E(a['alt']) + '" loading="lazy" decoding="async">'
            '<figcaption><cite>' + E(a['title']) + '</cite>, ' + E(a['artist']) + ', ' + E(a['date']) + '.<br>' + E(a.get('credit') or a['holder']) + ' (' + E(a['accession']) + '). ' + E(a['license'].split(' (')[0]) + '.' + corrected_note(a) + '</figcaption></figure></section>'
            '<section class="museum-title-sec" aria-labelledby="mt-h"><h2 id="mt-h" class="sr-only">Title page</h2><div class="museum-title-page"><p class="mt-kicker">Bibliotheca Catholica \u00b7 Museum edition</p>'
            '<p class="mt-title">' + E(main) + '</p>' + ('<p class="mt-sub">' + E(sub) + '</p>' if sub else '') + '<p class="mt-mark" aria-hidden="true">\u2720</p><p class="mt-author">' + E(w['author']) + '</p>'
            + ('<div class="mt-notes">' + notes + '</div>' if notes else '') + '</div></section>'
            '<section class="keepsake" id="keepsake" aria-labelledby="kc-h"><h2 id="kc-h">Free printable card</h2>'
            '<p class="kc-help">A keepsake to print, free. Use your browser\u2019s print command (or the button) and choose card or A6 size; the front and back print on separate sheets.</p>'
            '<p class="kc-actions"><button type="button" class="btn ghost" data-print="1">Print the card</button></p>'
            '<div class="kc-pair"><div class="kc-face kc-front"><img src="/assets/museum/' + E(wid) + '-plate.webp" alt="" decoding="async"><span class="kc-cap">' + E(a['title']).upper() + '</span></div>'
            '<div class="kc-face kc-back">' + back + '<p class="kc-credit">' + E(a['title']) + ', ' + E(a['artist']) + ', ' + E(a['date']) + '. ' + E(short) + ' (' + E(a['accession']) + '). ' + E(a['license'].split(' (')[0]) + '.' + (' Colour lightly corrected.' if a.get('corrected') else '') + '<br>Free to read at bibliothecacatholica.com</p></div></div></section></div>')


def index_page(libw):
    rows = []
    for m in load():
        w = libw[m['workId']]
        rows.append('<li class="museum-card"><a href="/museum-editions/' + E(m['workId']) + '/">' + cover_html(m, w, 'mcover mc-small') + '<span class="mc-name">' + E(w['title']) + '</span><span class="mc-by">' + E(w['author']) + '</span></a></li>')
    import site_copy
    return (site_copy.with_art('museum-editions', '<div class="page-head"><div class="eyebrow">Museum Editions</div><h1>Museum Editions</h1><p class="lede">A small, curated line: the same hosted texts, each with a cover from an open-access museum work.</p></div>')
            + '<ul class="museum-list">' + ''.join(rows) + '</ul>')


def credit_items(libw):
    return ''.join('<li id="museum-' + E(m['workId']) + '">Museum cover of ' + E(libw[m['workId']]['title']) + ': ' + credit_line(m) + '</li>' for m in load())
