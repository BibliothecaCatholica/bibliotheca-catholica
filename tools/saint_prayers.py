"""Prayers of the saints: a static page at /prayers-of-the-saints/, grouped by the moment you need them.

Data: data/saint-prayers.json. Only entries with status "live" are shown; "hold" entries wait for a page-scan check.
Every prayer is copied exactly from a named printing; the label says how sure we are the saint wrote it.
"""
import html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape
LABELS = {'own': 'Their own words', 'attributed': 'Attributed', 'unknown': 'Author unknown', 'author': 'Composed by a pope'}
LANDING = ('<p class="councils-link"><a href="/prayers-of-the-saints/">Prayers of the saints</a> '
           '<span class="small">Prayers by the saints, gathered by the moment you need them, each copied exactly from a named printing.</span></p>')
NOT_THEIRS = ('<section class="sp-group sp-notthem"><h2>Often credited to saints, but not theirs</h2><p><b>The Prayer of Saint Francis</b> '
              '(\u201cLord, make me an instrument of Thy peace\u201d) was first printed in a small French devotional magazine, <i>La Clochette</i>, '
              'in December 1912. It is not found in his writings. <b>The Anima Christi</b> is often given to Saint Ignatius, who loved it, but it '
              'was in use in the fourteenth century, long before him. <b>The Memorare</b> is often credited to Saint Bernard of Clairvaux, but its author is unknown.</p></section>')


def load():
    d = json.loads((ROOT / 'data/saint-prayers.json').read_text())['prayers']
    return [p for p in d if p['status'] == 'live']


def validate(libw, card_ids):
    ids = set()
    for p in json.loads((ROOT / 'data/saint-prayers.json').read_text())['prayers']:
        if p['id'] in ids:
            raise SystemExit('saint_prayers: duplicate ' + p['id'])
        ids.add(p['id'])
        if p['level'] not in LABELS:
            raise SystemExit('saint_prayers: bad level ' + p['id'])
        if p['status'] not in ('live', 'hold'):
            raise SystemExit('saint_prayers: bad status ' + p['id'])
        if p.get('workId') and p['workId'] not in libw:
            raise SystemExit('saint_prayers: unknown work ' + p['workId'])
        if p.get('card') and p['card'] not in card_ids:
            raise SystemExit('saint_prayers: unknown card ' + p['card'])
        if not p['paragraphs'] or not p['source']:
            raise SystemExit('saint_prayers: incomplete ' + p['id'])


def _body(p):
    ps = ['<p>' + E(x).replace('\n', '<br>') + '</p>' for x in p['paragraphs']]
    if len(ps) > 1 and sum(len(x) for x in p['paragraphs']) > 900 and not p.get('open'):
        return ps[0] + '<details class="sp-fold"><summary>Show the whole prayer</summary>' + ''.join(ps[1:]) + '</details>'
    return ''.join(ps)


def _item(p, cards):
    c = cards.get(p.get('card'))
    face = ''
    if c:
        face = ('<div class="sp-card"><div class="pc-face pc-front"><img src="/assets/prayer-cards/' + E(c['id']) + '.webp" width="900" height="1260" alt="'
                + E(c['art']['alt']) + '" loading="lazy" decoding="async"><span class="pc-cap">' + E(c.get('caption', '')) + '</span></div></div>')
    acts = '<button type="button" class="sp-act" data-print-prayer="' + E(p['id']) + '">Print this prayer</button>'
    if c:
        acts += '<a href="/prayer-cards/#' + E(c['id']) + '">Print the card</a>'
    if p.get('workId'):
        acts += '<a href="/work/' + E(p['workId']) + '/">Read the book here</a>'
    return ('<article class="sp-item' + (' has-card' if c else '') + '" id="' + E(p['id']) + '">' + face + '<div class="sp-main"><h3>' + E(p['title'])
            + '</h3><p class="sp-meta"><span class="sp-saint">' + E(p['saint']) + '</span> <span class="sp-lv sp-' + p['level'] + '">' + LABELS[p['level']]
            + '</span> ' + E(p['attribution']) + '</p><blockquote class="sp-text">' + _body(p) + '</blockquote><p class="sp-src">' + E(p['source']) + '</p><p class="sp-acts">' + acts + '</p></div></article>')


def index_page(cards):
    ps = load()
    groups = list(dict.fromkeys(p['group'] for p in ps))
    cards = {c['id']: c for c in cards}
    nav = ' \u00b7 '.join('<a href="#g-' + str(i) + '">' + E(g) + '</a>' for i, g in enumerate(groups))
    sec = ''.join('<section class="sp-group" id="g-' + str(i) + '"><h2>' + E(g) + '</h2>' + ''.join(_item(p, cards) for p in ps if p['group'] == g) + '</section>'
                  for i, g in enumerate(groups))
    hero_imgs = ''.join('<img src="/assets/prayer-cards/' + E(i) + '.webp" width="900" height="1260" alt="" decoding="async">' for i in ('aquinas-before-mass', 'aquinas-after-mass') if i in cards)
    return ('<div class="sp-hero"><div class="sp-hero-cards">' + hero_imgs + '</div><div class="sp-hero-t"><div class="eyebrow">Pray</div><h1>Prayers of the saints</h1>'
            '<p class="lede">Prayers by the saints, or handed down under their names, gathered by the moment you need them. Each is copied exactly from a named printing, '
            'and each says plainly how sure we are that the saint wrote it.</p><p><a class="sp-go" href="#g-0">Begin with the prayers for Mass</a></p></div></div>'
            '<p class="sp-nav">' + nav + '</p>' + sec + NOT_THEIRS
            + '<p class="pc-small"><a href="/prayer-cards/">Pray with the saints: printable prayer cards</a> \u00b7 <a href="/prayers/">Common prayers and devotions</a></p>')
