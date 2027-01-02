"""Opt-in presentation only. Never alter source characters or paragraph indexes.

Mirror renderReadingBlock() in scripts/library.js. No inferred prose/verse rules.
"""
import html
import re


def validate_formatting(edition, blocks):
    f = edition.get('readerFormatting')
    if not f:
        return
    assert f['sha256'] == edition['sha256'], 'Stale reader formatting'
    assert f['note'] and f['evidence'].startswith('https://')
    previous = -1
    for lo, hi in f['proseRanges']:
        assert 0 <= lo <= hi < len(blocks) and lo > previous
        previous = hi
    seen = set()
    for verse in f['verse']:
        i, starts = verse['block'], verse['lineStarts']
        assert i not in seen and any(lo <= i <= hi for lo, hi in f['proseRanges'])
        seen.add(i)
        assert starts[0] == 0 and starts == sorted(set(starts))
        assert all(isinstance(x, int) and 0 <= x < len(blocks[i]) for x in starts)
        # Break at a word boundary, without removing the original whitespace.
        assert all(blocks[i][x-1].isspace() and not blocks[i][x].isspace() for x in starts[1:])

    previous = {}
    for item in f.get('emphasis', []):
        i, a, b = item['block'], item['start'], item['end']
        assert any(lo <= i <= hi for lo, hi in f['proseRanges'])
        assert 0 <= a < b <= len(blocks[i]) and a >= previous.get(i, 0)
        assert blocks[i][a:b] == item['text']
        previous[i] = b
        assert not any(v['block'] == i for v in f['verse']), 'Separate verse/emphasis in this pilot'


def structure_for(edition):
    """The structured-text pilot's roles for this edition (data/structured/*.json from tools/structure_text.py),
    only when built from this exact TXT. Roles are presentation only: the text still comes from the TXT."""
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    for p in sorted((root / 'data/structured').glob('*.json')):
        d = json.loads(p.read_text())
        if d.get('edition') == edition.get('id') and d['txt']['sha256'] == edition.get('sha256') and d['gate']['passed']:
            return {'sha256': d['txt']['sha256'], 'source': 'data/structured/' + p.name,
                    'roles': [[b['block'], b['role']] for b in d['blocks'] if b['role'] != 'paragraph'],
                    'front': (d.get('presentation') or {}).get('front', []),
                    'em': (d.get('emphasis') or {}).get('spans', [])}
    return None


def with_structure(edition):
    """A copy of the edition with its structure roles attached (for data/library.js and the static pages)."""
    s = structure_for(edition)
    return dict(edition, structure=s) if s else edition


def auto_layout_for(edition):
    """Automatic display-only layout (tools/auto_layout.py) for this edition, only when built from this exact TXT."""
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / 'data/auto-layout' / (str(edition.get('id')) + '.json')
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    return d if d.get('sha256') == edition.get('sha256') else None


def with_auto_layout(edition):
    a = auto_layout_for(edition)
    return dict(edition, autoLayout=a) if a else edition


def structure_em(edition, index):
    """Italics from the structure file (Story of a Soul: its own HTML's <i> spans), as (start, end, marked)."""
    s = edition.get('structure')
    if not s or s['sha256'] != edition.get('sha256'):
        return []
    return [(x[1], x[2], len(x) > 3) for x in s.get('em', []) if x[0] == index]


def _no_overlap(spans):
    out, at = [], 0
    for x in sorted(spans, key=lambda x: (x[0], x[1])):
        if x[0] >= at:
            out.append(x)
            at = x[1]
    return out


LEAD_APOSTROPHE = {'tis', 'twas', 'twere', 'twill', 'twould', 'em', 'gainst', 'neath', 'mid', 'midst', 'tween', 'twixt', 'scape', 'cause', 'un', 'til', 'ere'}
_OPEN_BEFORE = ' \n\t([{\u2014\u2013'
_CLOSE_AFTER = ' \n\t.,;:!?)]}\u2014\u2013*\u2020\u2021'


def typo_marks(t):
    """Display-only typographic marks for a block (December 20, 2026): {offset: (length, glyph)} for a straight quotation
    mark or apostrophe whose direction is certain from its neighbours, and for a double hyphen standing for a dash.
    Anything doubtful is left as the file has it. The file's own characters stay in the page (class tqs, zero size on
    screen), so the block's text, offsets, notes, and highlights are unchanged. Mirror: typoMarks() in scripts/library.js."""
    n, M, i = len(t), {}, 0

    def sp(c): return c in (' ', '\n', '\t')

    def dg(c): return c != '' and '0' <= c <= '9'

    def al(c): return c != '' and c.lower() != c.upper()

    def prev(i):
        i -= 1
        while i >= 0 and t[i] == '_':
            i -= 1
        return (t[i], i) if i >= 0 else ('', -1)

    def nxt(i):
        while i < n and t[i] == '_':
            i += 1
        return (t[i], i) if i < n else ('', n)

    def opens(c, k):   # the character before a mark lets a quotation open
        return c == '' or c in _OPEN_BEFORE or (c == '-' and k >= 1 and t[k - 1] == '-')

    def closes(c, k):  # the character after a mark lets a quotation close
        return c == '' or c in _CLOSE_AFTER or (c == '-' and k + 1 < n and t[k + 1] == '-')

    # A numbered paragraph's own number ("2. We are to keep in mind"), set in the rubric colour: kind 'n'.
    k = 0
    while k < 3 and k < n and dg(t[k]):
        k += 1
    if 0 < k and n >= 80 and t[k:k + 2] == '. ' and (('A' <= t[k + 2] <= 'Z') or (t[k + 2] in '"\'\u201c\u2018' and 'A' <= t[k + 3:k + 4] <= 'Z')):
        M[0] = (k + 1, '', 'n')
        i = k + 1
    while i < n:
        c = t[i]
        # A note call in running text, raised: "[12]" after the start of the block, or an asterisk or dagger closing a word: kind 's'.
        if c == '[' and i > 0:
            k = i + 1
            while k < n and k - i <= 3 and dg(t[k]):
                k += 1
            if k > i + 1 and k < n and t[k] == ']':
                M[i] = (k + 1 - i, '', 's')
                i = k + 1
                continue
        if c in '*\u2020\u2021' and i > 0 and (al(t[i - 1]) or dg(t[i - 1]) or t[i - 1] in '.,;:!?\'")\u201d\u2019') \
                and (i + 1 == n or t[i + 1] in ' \n\t.,;:!?)\u201d\u2019"\''):
            M[i] = (1, '', 's')
            i += 1
            continue
        if c == '-' and i + 1 < n and t[i + 1] == '-' and (i == 0 or t[i - 1] != '-') and (i + 2 >= n or t[i + 2] != '-'):
            if not (i > 0 and dg(t[i - 1]) and i + 2 < n and dg(t[i + 2])):
                M[i] = (2, '\u2014')
            i += 2
            continue
        if c == '"':
            (p, pk), (x, xk) = prev(i), nxt(i + 1)
            o = opens(p, pk) and x != '' and not sp(x)
            cl = closes(x, xk) and p != '' and not sp(p)
            if o != cl:
                M[i] = (1, '\u201c' if o else '\u201d')
        elif c == "'":
            (p, pk), (x, xk) = prev(i), nxt(i + 1)
            if al(p) and al(x):
                M[i] = (1, '\u2019')
            elif p != '' and not sp(p) and p not in '([{\'"\u201c\u2018' and (closes(x, xk) or x in '"\u201d'):
                M[i] = (1, '\u2019')
            elif (opens(p, pk) or p in '"\u201c') and (al(x) or dg(x)):
                k = xk
                while k < n and al(t[k]):
                    k += 1
                M[i] = (1, '\u2019' if dg(x) or t[xk:k].lower() in LEAD_APOSTROPHE else '\u2018')
        i += 1
    return M


def _tesc(text, a, b, marks, direct=False):
    """html.escape(text[a:b]) with the typographic marks that start inside the slice."""
    if not marks:
        return html.escape(text[a:b])
    out, at = [], a
    for k in sorted(k for k in marks if a <= k and k + marks[k][0] <= b):
        n, g = marks[k][0], marks[k][1]
        kind, inner = (marks[k][2] if len(marks[k]) > 2 else 'q'), html.escape(text[k:k + n])
        if kind == 's' and len(marks[k]) > 3:  # a note call that has its note: the call links to it (open-access books)
            inner = '<a class="fnref" href="' + html.escape(marks[k][3]) + '" title="Go to the note">' + inner + '</a>'
        out.append(html.escape(text[at:k]) + ('<span class="pn">' + inner + '</span>' if kind == 'n' else '<sup class="nc' + (' sym' if n == 1 else '') + '">' + inner + '</sup>' if kind == 's'
                                             else g if direct else '<span class="tq" data-t="' + g + '"><span class="tqs">' + inner + '</span></span>'))
        at = k + n
    return ''.join(out) + html.escape(text[at:b])


def _emphasis_html(text, spans, marked, marks=None, direct=False):
    """Escape text with <em> spans. marked=True keeps the source's underscores inside the span, hidden on screen;
    marked=None takes it from each (start, end, marked) span."""
    at, parts = 0, []
    for sp in spans:
        a, b = sp[0], sp[1]
        if marked is None:
            m = sp[2]
        else:
            m = marked
        parts.append(_tesc(text, at, a, marks, direct))
        if m == 'h':  # a mark of the file's that is only hidden (a picture placeholder, an equals sign)
            parts.append('<em class="u"><span class="us">' + html.escape(text[a:b]) + '</span></em>')
        elif m == 'b':  # =bold=
            parts.append('<em class="u b"><span class="us">=</span><b>' + _tesc(text, a + 1, b - 1, marks, direct) + '</b><span class="us">=</span></em>')
        elif m:
            parts.append('<em class="u"><span class="us">_</span>' + _tesc(text, a + 1, b - 1, marks, direct) + '<span class="us">_</span></em>')
        else:
            parts.append('<em>' + _tesc(text, a, b, marks, direct) + '</em>')
        at = b
    return ''.join(parts) + _tesc(text, at, len(text), marks, direct)


NAMED = re.compile(r'_?(chapter|book|part|discourse|lecture)\b', re.I)


def block_role(edition, index):
    s = edition.get('structure')
    if not s or s['sha256'] != edition.get('sha256'):
        return ''
    return next((r for b, r in s['roles'] if b == index), '')


_FN_CACHE = {}


def note_tables(a):
    """(calls, notes) from the auto-layout 'fn' list: calls[call block] = [(start, end, note block)], notes[note block] = call block."""
    t = _FN_CACHE.get(id(a))
    if t is None or t[0] is not a:
        calls, notes = {}, {}
        for c, st, en, nb in a.get('fn', []):
            calls.setdefault(c, []).append((st, en, nb))
            notes.setdefault(nb, c)
        t = _FN_CACHE[id(a)] = (a, calls, notes)
    return t[1], t[2]


def has_note_link(edition, index):
    """True when this block is a linked note call's block or a linked note's block (the EPUB and PDF give it an id)."""
    a = edition.get('autoLayout')
    if not a or a.get('sha256') != edition.get('sha256') or not a.get('fn'):
        return False
    calls, notes = note_tables(a)
    return index in calls or index in notes


def reading_block(edition, text, index, anchor=False, direct=False, fnhref=None):
    """direct=True (EPUB and PDF): a curled mark or dash is written in place of the file's character instead of drawn by CSS.
    Mirror of renderReadingBlock() in scripts/library.js. Precedence: scan-verified readerFormatting for the blocks
    it covers, then automatic layout (autoLayout); every character of the block is kept, in order."""
    f = edition.get('readerFormatting')
    active = bool(f) and f['sha256'] == edition['sha256']
    verse = next((v for v in f['verse'] if v['block'] == index), None) if active else None
    prose = active and any(lo <= index <= hi for lo, hi in f['proseRanges'])
    vem = [(x['start'], x['end']) for x in (f.get('emphasis', []) if active else []) if x['block'] == index]
    verified = bool(verse or prose or vem)
    a = edition.get('autoLayout')
    auto = bool(a) and not verified and a['sha256'] == edition['sha256']
    if auto:
        prose = any(lo <= index <= hi for lo, hi in a['reflow'])
    sem = [] if verified else structure_em(edition, index)
    role = block_role(edition, index)
    # Display-only kinds from the file's own marks (auto_layout.block_kind): a class only, where nothing else names the block
    kind = next((k for k, rs in sorted(a.get('kinds', {}).items()) if any(lo <= index <= hi for lo, hi in rs)), '') \
        if auto and not role and not verse else ''
    # display-only quotation marks and dashes, where automatic layout is on and nothing else designs the block
    marks = typo_marks(text) if auto and not a.get('emOnly') and not verse and not vem and role not in ('contents', 'chapter') else {}
    # Linked notes (modern open-access books; auto-layout 'fn'): a call goes to its note, the note's number back to the text.
    # fnhref(block) gives the link to a block (default: its in-page anchor); every character stays, in order.
    fnh = fnhref or (lambda b: '#reading-p-%d' % b)
    back = None
    if auto and a.get('fn'):
        calls, notes = note_tables(a)
        for st, en, nb in calls.get(index, []):
            if st in marks and len(marks[st]) > 2 and marks[st][2] == 's' and marks[st][0] == en - st:
                marks[st] = tuple(marks[st][:3]) + (fnh(nb),)
        if index in notes:
            back = fnh(notes[index])
    cls = ' '.join(x for x in (('reading-' + role) if role else '', 'reading-verse' if verse else 'reading-prose' if prose else '',
                               ('reading-' + kind) if kind else '',
                               # a heading that already names itself ("CHAPTER I.", "Part I") gets no second label
                               'ch-named' if role == 'chapter' and NAMED.match(text) else '',
                               # a block that opens with an editorial mark such as "[Page 53]" gets no drop cap (Trent, 2026-11-20)
                               # so does a block that opens with a display quotation mark: the drop cap would take the mark alone
                               'lead-mark' if (text.startswith('[Page ') or (anchor and re.match(r'\[\d+\]',text)) or 0 in marks) and not role else '',
                               'numbered' if 0 in marks and len(marks[0]) > 2 and not role else '') if x)
    if verse:
        starts = verse['lineStarts'] + [len(text)]
        content = ''.join('<span class="verse-line">'+html.escape(text[a:b])+'</span>' for a, b in zip(starts, starts[1:]))
    elif role == 'chapter' and re.match(r'^[IVXLC]+\.? \S', text):
        # Part D chapter opener: the numeral and the title in their own spans; every character is kept, in order
        n = text.index(' ')
        content = '<span class="ch-n">' + html.escape(text[:n]) + '</span> <span class="ch-t">' + html.escape(text[n + 1:]) + '</span>'
    elif vem:
        content = _emphasis_html(text, vem, False)
    elif auto or sem:
        spans = ([(s, e, True) for b, s, e in a['em'] if b == index] + [(s, e, k) for b, s, e, k in a.get('marks', []) if b == index] if auto else []) + sem
        content = _emphasis_html(text, _no_overlap(spans), None, marks, direct)
    else:
        content = html.escape(text)
    if back:
        m = re.match(r'\[\d{1,3}\]', text)
        if m and content.startswith(html.escape(m.group(0))):
            content = '<a class="fnback" href="' + html.escape(back) + '" title="Back to the text">' + html.escape(m.group(0)) + '</a>' + content[len(html.escape(m.group(0))):]
    return '<p'+(' id="reading-p-'+str(index)+'"' if anchor else '')+(' class="'+cls+'"' if cls else '')+'>'+content+'</p>'


def formatting_note(edition):
    f = edition.get('readerFormatting')
    if not f:
        return ''
    return '<p class="small text-formatting">'+html.escape(f['note'])+' <a href="'+html.escape(f['evidence'])+'" target="_blank" rel="noopener">Formatting witness</a></p>'
