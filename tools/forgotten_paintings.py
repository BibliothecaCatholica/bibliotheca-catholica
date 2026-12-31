"""Paintings brought to light: one static page of sacred paintings, shown large with their credits (Micah, Dec 24 2026).
Source: data/forgotten-paintings.json, images in assets/forgotten-paintings/. Additions only: a painting here never replaces one
on another page. A `note` is written only where a source (the Commons file page or a named source) says it. A museum that is not
confirmed is left out of the credit rather than guessed. `layout` sets the rhythm down the page: full, pair (two in a row), left or
right (the painting beside its caption), hero (opens the page; its credit is under the band)."""
import html, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
E = html.escape
INTRO = ('Twenty-five sacred paintings, from the Prado and the Kunsthistorisches Museum in Vienna to country churches and private collections, '
         'each shown large with its painter, where it hangs and its license. The photographs are public domain, except one that carries a Creative Commons license and names its photographer.')


def load():
    return json.loads((ROOT / 'data/forgotten-paintings.json').read_text())['paintings']


def validate():
    bad = []
    for p in load():
        if not (ROOT / 'assets/forgotten-paintings' / p['img']).exists():
            bad.append(p['id'] + ': image missing')
        for k in ('title', 'artist', 'license', 'commons', 'alt', 'layout'):
            if not p.get(k):
                bad.append(p['id'] + ': no ' + k)
        if 'not confirmed' in json.dumps(p).lower():
            bad.append(p['id'] + ': says "not confirmed"; leave the holder out instead')
        t = json.dumps(p, ensure_ascii=False)
        if '\u2014' in t or '\u2013' in t:
            bad.append(p['id'] + ': dash in copy')
    if sum(1 for p in load() if p['layout'] == 'hero') != 1:
        bad.append('exactly one hero painting')
    return bad


def credit_line(p):
    s = '<cite>' + E(p['title']) + '</cite>, ' + E(p['artist']) + (', ' + E(p['date']) if p.get('date') else '') + '. ' \
        + ((E(p['holder']) + (' (' + E(p['accession']) + ')' if p.get('accession') else '') + '. ') if p.get('holder') else '') + E(p['license']) + '.'
    ph = p.get('photo')
    if ph:
        s += ' Photograph by ' + E(ph['by']) + ', <a href="' + E(ph['url']) + '" target="_blank" rel="noopener">' + E(ph['license']) \
            + '</a>, via Wikimedia Commons; ' + E(ph['change']) + '.'
    return s


def hero(p):
    f = 'hero-saraceni'
    return ('<div class="v2 fp-hero"><header class="v2-hero"><figure class="v2-art below"><img src="/assets/forgotten-paintings/' + f + '-1000.webp" srcset="/assets/forgotten-paintings/' + f
            + '-640.webp 640w, /assets/forgotten-paintings/' + f + '-1000.webp 1000w, /assets/forgotten-paintings/' + f + '-1400.webp 1400w" sizes="(max-width: 900px) 100vw, 54vw" alt="'
            + E(p['alt']) + '" width="1400" height="1048" fetchpriority="high" decoding="async"></figure>'
            '<div class="v2-in"><div class="v2-txt"><div class="v2-eye">Paintings</div><h1>Paintings brought to light</h1><p class="fp-lede">' + E(INTRO) + '</p></div>'
            '<p class="v2-credit">' + credit_line(p) + '</p></div></header></div>')


def figure(p, first=False):
    return ('<img src="/assets/forgotten-paintings/' + E(p['img']) + '" alt="' + E(p['alt']) + '" width="' + str(p['w']) + '" height="' + str(p['h']) + '"'
            + ('' if first else ' loading="lazy"') + ' decoding="async">')


def caption(p):
    links = ['<a href="/saints/' + E(s['id']) + '/">' + E(s['name']) + '</a>' for s in p.get('saints', [])]
    return ('<figcaption><p class="fp-credit">' + credit_line(p) + '</p>'
            + ('<p class="fp-note">' + E(p['note']) + '</p>' if p.get('note') else '')
            + ('<p class="fp-saints">Also on the page for ' + ', '.join(links) + '</p>' if links else '') + '</figcaption>')


def item(p, first=False):
    return '<figure class="fp-item fp-' + p['layout'] + '" id="' + E(p['id']) + '">' + figure(p, first) + caption(p) + '</figure>'


def body():
    out, ps, i = [], [p for p in load() if p['layout'] != 'hero'], 0
    while i < len(ps):
        p = ps[i]
        if p['layout'] == 'pair' and i + 1 < len(ps) and ps[i + 1]['layout'] == 'pair':
            out.append('<div class="fp-row-pair">' + item(p) + item(ps[i + 1]) + '</div>')
            i += 2
        else:
            out.append(item(p, i == 0))
            i += 1
    return '<div class="fp-list">' + ''.join(out) + '</div>'


def index_page():
    h = [p for p in load() if p['layout'] == 'hero'][0]
    return (hero(h) + body()
            + '<p class="small fp-foot">Museums and owners do not endorse this site. If you hold one of these paintings and would like a credit changed or a picture taken down, <a href="/takedown/">tell us</a> and we will do it.</p>')


def credit_items():
    return ''.join('<li id="fp-' + E(p['id']) + '">Paintings brought to light: ' + credit_line(p) + '</li>' for p in load())
