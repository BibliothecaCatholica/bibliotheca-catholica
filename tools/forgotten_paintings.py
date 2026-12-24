"""Paintings brought to light: one static page of little-known sacred paintings, shown full size with their credits
(Micah, Dec 24 2026). Source: data/forgotten-paintings.json, images in assets/forgotten-paintings/. Additions only: a painting
here never replaces one on another page. A `note` is written only where a source (the Commons file page) says it."""
import html, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
E = html.escape


def load():
    return json.loads((ROOT / 'data/forgotten-paintings.json').read_text())['paintings']


def validate():
    bad = []
    for p in load():
        if not (ROOT / 'assets/forgotten-paintings' / p['img']).exists():
            bad.append(p['id'] + ': image missing')
        for k in ('title', 'artist', 'holder', 'license', 'commons', 'alt'):
            if not p.get(k):
                bad.append(p['id'] + ': no ' + k)
        t = json.dumps(p, ensure_ascii=False)
        if '\u2014' in t or '\u2013' in t:
            bad.append(p['id'] + ': dash in copy')
    return bad


def credit_line(p):
    s = '<i>' + E(p['title']) + '</i>, ' + E(p['artist']) + (', ' + E(p['date']) if p.get('date') else '') + '. ' + E(p['holder']) \
        + (' (' + E(p['accession']) + ')' if p.get('accession') else '') + '. ' + E(p['license']) + '.'
    ph = p.get('photo')
    if ph:
        s += ' Photograph by ' + E(ph['by']) + ', <a href="' + E(ph['url']) + '" target="_blank" rel="noopener">' + E(ph['license']) \
            + '</a>, via Wikimedia Commons; ' + E(ph['change']) + '.'
    return s


def plain_credit(p):
    s = p['title'] + ', ' + p['artist'] + (', ' + p['date'] if p.get('date') else '') + '. ' + p['holder'] + (' (' + p['accession'] + ')' if p.get('accession') else '') + '. ' + p['license'] + '.'
    ph = p.get('photo')
    return s + ((' Photograph by ' + ph['by'] + ', ' + ph['license'] + ', via Wikimedia Commons; ' + ph['change'] + '.') if ph else '')


def tile(p, first=False):
    saint_links = ['<a href="/saints/' + E(s['id']) + '/">' + E(s['name']) + '</a>' for s in p.get('saints', [])]
    return ('<figure class="fp-item" id="' + E(p['id']) + '"><img src="/assets/forgotten-paintings/' + E(p['img']) + '" alt="' + E(p['alt'])
            + '" width="' + str(p['w']) + '" height="' + str(p['h']) + '"' + ('' if first else ' loading="lazy"') + '>'
            '<figcaption><p class="fp-credit">' + credit_line(p) + '</p>'
            + ('<p class="fp-note">' + E(p['note']) + '</p>' if p.get('note') else '')
            + ('<p class="fp-saints">Also on the page for ' + ', '.join(saint_links) + '</p>' if saint_links else '')
            + '</figcaption></figure>')


def index_page():
    ps = load()
    return ('<div class="page-head"><div class="eyebrow">Paintings</div><h1>Paintings brought to light</h1>'
            '<p class="lede">' + str(len(ps)) + ' sacred paintings that most people will never see: in small churches, in private hands, or known only from a small dark photograph. '
            'Each is shown as large as the best public-domain photograph allows, with its painter, where it hangs and its license. Where a painting is not yet placed on a saint\u2019s page, it lives here.</p></div>'
            '<div class="fp-list">' + ''.join(tile(p, i == 0) for i, p in enumerate(ps)) + '</div>'
            '<p class="small">Photographs are public domain unless a credit says otherwise. Museums and owners do not endorse this site. If you hold one of these paintings and would like a credit changed or a picture taken down, <a href="/takedown/">tell us</a> and we will do it.</p>')


def credit_items():
    return ''.join('<li id="fp-' + E(p['id']) + '">Paintings brought to light: ' + credit_line(p) + '</li>' for p in load())
