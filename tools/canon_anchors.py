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
    s = re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    if len(s) > 34:  # cut at a word, not in the middle of one
        s = s[:34].rsplit('-', 1)[0]
    return s.strip('-')


def is_group_heading(t):
    t = t.strip()
    letters = [c for c in t if c.isalpha()]
    return (6 <= len(t) <= 110 and len(letters) >= 5 and sum(c.isupper() for c in letters) / len(letters) > 0.85
            and not CANON.match(t) and not re.match(r'^(SESSION|CHAPTER|\[Page|THE (COUNCIL|VATICAN|\w+ GENERAL))', t, re.I)
            and not re.search(r'COUNCIL|SYNOD', t))


NUMBERED = re.compile(r'^\s*(?:\[Page [^\]]*\]\s*)*(\d{1,3})\.\s+If any', re.I)  # Trent session V: "1. If any one does not confess ..."


def canon_anchors(blocks, start, end):
    """{block index: (id, number, group title or '')} for the canons that open in blocks start..end."""
    raw, group = [], ''
    for i in range(start, end + 1):
        t = blocks[i]
        if is_group_heading(t):
            group = t.strip().rstrip('.')
            continue
        if '\n' in t:  # a decree heading and its first canon in one block ("ON PENANCE\nCANON I.-If any one ...")
            head, rest = t.split('\n', 1)
            if is_group_heading(head) and (CANON.match(rest) or NUMBERED.match(rest)):
                group, t = head.strip().rstrip('.'), rest
        m = CANON.match(t)
        if m:
            tok = m.group(1)
            if not tok.isdigit() and 'l' in tok:  # a lower-case l in a numeral is an OCR I ("CANON lI"); canon 50 is not a canon number
                tok = tok.replace('l', 'I')
            raw.append([i, to_int(tok), group])
            continue
        m = NUMBERED.match(t)
        if m:
            raw.append([i, int(m.group(1)), group])
    for k in range(1, len(raw) - 1):  # one canon whose numeral the OCR garbled ("CANON 11" for II) between its neighbours' numbers
        a, b, c = raw[k - 1], raw[k], raw[k + 1]
        if a[2] == b[2] == c[2] and c[1] == a[1] + 2 and b[1] != a[1] + 1:
            b[1] = a[1] + 1
    found, used = {}, {}
    for i, n, g in raw:
        base = (slug(g) + '-' if g and slug(g) else '') + 'canon-' + str(n)
        used[base] = used.get(base, 0) + 1
        found[i] = (base if used[base] == 1 else base + '-' + str(used[base]), n, g)
    return found


def mark(paragraph_html, anchor_id):
    """Put the empty anchor span just inside the opening <p ...> tag."""
    j = paragraph_html.index('>') + 1
    return paragraph_html[:j] + '<span id="' + html.escape(anchor_id) + '" class="canon-anchor"></span>' + paragraph_html[j:]


def index_html(found, minimum=3, prefix=''):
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
        out.append('<ul>' + ''.join('<li><a href="' + html.escape(prefix) + '#' + html.escape(aid) + '">Canon ' + str(n) + '</a></li>' for aid, n in groups[g]) + '</ul>')
    out.append('</nav>')
    return ''.join(out)


_COUNCIL_OF = {'council-of-trent': 'Council of Trent', 'dogmatic-constitutions-of-the-first-vatican-council': 'First Vatican Council'}


def search_title(part_title, work_id, found):
    """(page title, description sentence) in the words a reader searches for, e.g. "Council of Trent, Seventh Session: canons on
    baptism, confirmation". Works that hold several councils already name the council in the part title."""
    prefix = _COUNCIL_OF.get(work_id)
    head = (prefix + ', ' if prefix and prefix.lower() not in part_title.lower() else '') + part_title
    if work_id.endswith('with-history-and-commentary'):
        head += ' with history and commentary'
    groups, n_all = [], 0
    for i in sorted(found):
        _, n, g = found[i]
        n_all += 1
        label = re.sub(r'^(on|of|concerning)\s+(the\s+)?', '', g.strip().rstrip('.'), flags=re.I).lower() if g else ''
        if label and label not in groups:
            groups.append(label)
    if groups:
        names = ', '.join(groups[:-1]) + (' and ' if len(groups) > 1 else '') + groups[-1]
        return head + ': canons on ' + names, head + ': ' + str(n_all) + ' canons on ' + names + '.'
    return head + ': ' + str(n_all) + ' canons', head + ': the ' + str(n_all) + ' canons in English.'
