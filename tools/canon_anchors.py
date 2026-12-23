"""Canon addresses for council texts (December 22, 2026, Micah: every canon has its own address).

A paragraph that opens a canon ("CANON I.-If any one saith ...", or a "CANON 5" heading block) gets an empty
<span id="..."> as its first child, so that /work/council-of-trent/ch/07-seventh-session/#baptism-canon-1 opens at that
canon without JavaScript. The text is not changed. The id is the group the canon sits under (the nearest all-capitals
heading above it, when it is not the council's own name) and the canon number as an Arabic numeral:
`canon-5`, `baptism-canon-1`. `index_html` lists the canons of one section, grouped, for the top of the page.
"""
import html
import re

CANON = re.compile(r'^\s*(?:\[Page [^\]]*\]\s*)*Canon\s+([IVXLC]+|\d+)\b\.?', re.I)
ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100}


def to_int(s):
    if s.isdigit():
        return int(s)
    total, prev = 0, 0
    for ch in reversed(s.upper()):
        v = ROMAN[ch]
        total += -v if v < prev else v
        prev = max(prev, v)
    return total


def slug(s):
    s = re.sub(r'^(canons?|decrees?)\s+', '', s.strip(), flags=re.I)
    s = re.sub(r'^(on|of|concerning|touching)\s+(the\s+)?', '', s, flags=re.I)
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:40].strip('-')


def is_group_heading(t):
    t = t.strip()
    letters = [c for c in t if c.isalpha()]
    return (6 <= len(t) <= 110 and len(letters) >= 5 and sum(c.isupper() for c in letters) / len(letters) > 0.85
            and not CANON.match(t) and not re.match(r'^(SESSION|\[Page|THE (COUNCIL|VATICAN|\w+ GENERAL))', t, re.I)
            and not re.search(r'COUNCIL|SYNOD', t))


def canon_anchors(blocks, start, end):
    """{block index: (id, number, group title or '')} for the canons that open in blocks start..end."""
    found, used, group = {}, {}, ''
    for i in range(start, end + 1):
        t = blocks[i]
        if is_group_heading(t):
            group = t.strip().rstrip('.')
            continue
        m = CANON.match(t)
        if not m:
            continue
        n = to_int(m.group(1))
        base = (slug(group) + '-' if group and slug(group) else '') + 'canon-' + str(n)
        used[base] = used.get(base, 0) + 1
        found[i] = (base if used[base] == 1 else base + '-' + str(used[base]), n, group)
    return found


def mark(paragraph_html, anchor_id):
    """Put the empty anchor span just inside the opening <p ...> tag."""
    j = paragraph_html.index('>') + 1
    return paragraph_html[:j] + '<span id="' + html.escape(anchor_id) + '" class="canon-anchor"></span>' + paragraph_html[j:]


def index_html(found, minimum=3):
    if len(found) < minimum:
        return ''
    groups, order = {}, []
    for i in sorted(found):
        aid, n, g = found[i]
        if g not in groups:
            groups[g] = []
            order.append(g)
        groups[g].append((aid, n))
    out = ['<nav class="canon-index" aria-label="Canons on this page"><h2>Canons on this page</h2>']
    for g in order:
        if g:
            out.append('<h3>' + html.escape(g.title() if g.isupper() else g) + '</h3>')
        out.append('<ul>' + ''.join('<li><a href="#' + html.escape(aid) + '">Canon ' + str(n) + '</a></li>' for aid, n in groups[g]) + '</ul>')
    out.append('</nav>')
    return ''.join(out)
