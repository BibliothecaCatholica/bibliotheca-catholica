"""A short "About this council" box at the top of each hosted council section page (Micah, Dec 22: every council gets an introduction
from hosted sources). The summary is the one already written for /councils/ (data/councils.json); the box adds the council's
years and links to the hosted introductions, histories and the other hosted editions of the same council. Nothing here is
quoted from a source, so nothing can drift from it; every link goes only to a part that is hosted (data/text-pages.json)."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape
PERCIVAL = 'seven-ecumenical-councils'
PERCIVAL_PREFIX = {'First Nicaea': 1, 'First Constantinople': 2, 'Ephesus': 3, 'Chalcedon': 4, 'Second Constantinople': 5,
                   'Third Constantinople': 6, 'Second Nicaea': 7}
SCHROEDER = ('disciplinary-decrees-of-the-general-councils', 'disciplinary-decrees-with-history-and-commentary')
BOOK_LABEL = {
    PERCIVAL: 'Percival\'s historical introduction and the acts',
    SCHROEDER[0]: 'Schroeder\'s canons alone',
    SCHROEDER[1]: 'Schroeder\'s canons with history and commentary',
}


def _councils():
    return {c['n']: c for c in json.loads((ROOT / 'data/councils.json').read_text(encoding='utf-8'))['councils']}


def council_of(wid, items, x):
    """The council number a part of a hosted work belongs to, or None."""
    k = items.index(x)
    if wid == PERCIVAL:
        return PERCIVAL_PREFIX.get(x['title'].split(':')[0])
    if wid in SCHROEDER:
        return 8 + k if k < 11 else None
    for c in _councils().values():
        if c['work'] == wid:
            return c['n']
    return None


def _links(n, TPD):
    out = []
    for wid in (PERCIVAL, *SCHROEDER, 'council-of-trent', 'dogmatic-constitutions-of-the-first-vatican-council'):
        d = TPD.get(wid)
        if not d:
            continue
        parts = d['items']
        if wid == PERCIVAL and 1 <= n <= 7:
            mine = [p for p in parts if PERCIVAL_PREFIX.get(p['title'].split(':')[0]) == n]
            intro = next((p for p in mine if p['title'].endswith('Introduction')), None)
            if intro:
                out.append((BOOK_LABEL[wid], 'work/' + wid + '/' + d['kind'] + '/' + intro['slug']))
            elif mine:
                out.append((BOOK_LABEL[wid], 'work/' + wid + '/' + d['kind'] + '/' + mine[0]['slug']))
        elif wid in SCHROEDER and 8 <= n <= 18 and len(parts) > n - 8:
            out.append((BOOK_LABEL[wid], 'work/' + wid + '/' + d['kind'] + '/' + parts[n - 8]['slug']))
        elif wid == 'council-of-trent' and n == 19:
            out.append(('The Canons and Decrees of the Council of Trent, all sessions', 'work/' + wid + '/'))
        elif wid.startswith('dogmatic-constitutions') and n == 20:
            out.append(('The two dogmatic constitutions of the First Vatican Council', 'work/' + wid + '/'))
    return out


def box(wid, items, x, TPD, here_route):
    n = council_of(wid, items, x)
    c = _councils().get(n) if n else None
    if not c:
        return ''
    links = [(label, route) for label, route in _links(n, TPD) if route.rstrip('/') != here_route.rstrip('/') and not (route.startswith('work/' + wid + '/') and wid not in (PERCIVAL, *SCHROEDER))]
    return ('<aside class="council-about" aria-label="About this council"><h2>About the ' + E(c['name']) + ' (' + E(c['years']) + ')</h2>'
            '<p>' + E(c['summary']) + '</p>'
            + ('<p class="small">Also on this site: ' + ' · '.join('<a href="/' + E(r) + '">' + E(l) + '</a>' for l, r in links) + '.</p>' if links else '')
            + '<p class="small"><a href="/councils/">All twenty-one councils, in order</a></p></aside>')
