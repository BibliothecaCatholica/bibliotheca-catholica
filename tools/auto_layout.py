#!/usr/bin/env python3
"""Automatic, display-only layout for hosted editions (step 2a, PR #24).

Automatic, display-only prose reflow and underscore italics are allowed on hosted editions under fixed safeguards.
This tool applies those safeguards and writes, per
hosted edition, which blocks may reflow and which _underscored_ spans render as emphasis. No character of any hosted
text changes: renderers still take every character from data/texts/, and the underscores stay in the TXT, the
download, and the page text (hidden on screen only).

The rule, for each blank-line block of the TXT body (between the START and END markers when present):
  * Single-line blocks are untouched.
  * A block is left exactly as today if any non-first line is indented, any line is all capitals, or it contains a
    run of three or more spaces between words.
  * Otherwise it reflows only if every line break is a wrap: the line (as it stands in the file, first-line indent
    included) plus one space plus the next line's first word reaches the file's wrap width (98th percentile of its
    non-blank line lengths) minus 14 characters.
  * Where a pinned Gutenberg HTML exists for the edition (data/sources/gutenberg-html/), a block reflows only if the
    HTML also marks it as an ordinary paragraph (a <p> without line breaks).
  * Paired _underscores_ inside one block render as emphasis (a block whose underscores do not pair cleanly gets none).
  * Project Gutenberg's =bold= pairs show in bold with the signs hidden, and its "[Illustration]" placeholders are
    hidden (a caption stays); see bold_spans() and picture_spans(). The characters stay in the page, as the underscores do.
  * Scan-verified formatting (readerFormatting in data/library.json, Orthodoxy Chapter IV) takes precedence: those
    blocks are left to it.
  * Excluded by name: Divine Comedy, The Ballad of the White Horse, Poems of Gerard Manley Hopkins, The Dream of
    Gerontius, The Legends of Saint Patrick. Every other edition is on; its coverage (share of multi-line blocks
    reflowed) is listed in the report. Known verse the rule misreads is kept by block (KEEP). An excluded work
    still gets its italics and hidden marks, and nothing else (em_only_layout()).

Output: data/auto-layout/<edition>.json (bound to the TXT's SHA-256) for each edition that is on, and
data/auto-layout/report.json (counts per edition, exclusions, the spot-check sample). Part of `npm run build`.

  python3 tools/auto_layout.py
"""
import gzip, hashlib, html, json, random, re, sys, unicodedata
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/auto-layout'
EXCLUDE = {
    'divine-comedy': 'Divine Comedy (verse)',
    'ballad-white-horse': 'The Ballad of the White Horse (verse)',
    'hopkins-poems': 'Poems of Gerard Manley Hopkins (verse)',
    'dream-gerontius': 'The Dream of Gerontius (verse)',
    'legends-of-saint-patrick': 'The Legends of Saint Patrick (verse)',
    'prudentius-eulalia': 'Prudentius, Peristephanon III (verse)',
    'jerome-isaiah-prologue': 'Jerome, Isaiah prologue (Latin collation)',
}
# Known verse the rule cannot tell from prose: keep the file's own line breaks.
KEEP = {('pg-130', 123): 'known verse (quoted stanza)', ('pg-1695', 22): 'known verse (last stanza of the dedication)'}
MARGIN = 14
START = re.compile(r'\*\*\* ?START OF (THE |THIS )?(PROJECT GUTENBERG|HOSTED TEXT)', re.I)
END = re.compile(r'\*\*\* ?END OF (THE |THIS )?(PROJECT GUTENBERG|HOSTED TEXT)', re.I)
LABEL = 'Automatic layout: wrapped lines are joined and _underscored_ words shown in italics for easier reading. The text is unchanged; turn on Original line breaks in the Aa menu to see the file as it is.'


def raw_blocks(raw):
    """The reader's blocks (splitText in scripts/library.js) with the raw form kept, so a first-line indent counts."""
    out = []
    for p in re.split(r'\n\s*\n', raw.replace('\r', '')):
        if p.strip():
            out.append((p.strip(), p.strip('\n')))
    return out


def wrap_width(raw):
    L = sorted(len(l.rstrip()) for l in raw.replace('\r', '').split('\n') if l.strip())
    return L[int(0.98 * (len(L) - 1))] if L else 0


def all_caps(line):
    letters = [c for c in line if c.isalpha()]
    return len(letters) >= 2 and all(c.isupper() for c in letters)


def decide(raw_block, width):
    """'reflow', or the reason the block stays as it is."""
    lines = raw_block.split('\n')
    if len(lines) < 2:
        return 'single line'
    if any(l[:1].isspace() for l in lines[1:]):
        # December 20, 2026: a paragraph the file sets in from the margin (a quotation, a note's later lines) is still
        # wrapped prose when every later line has the same indent and every break is a wrap. Verse stays: it needs
        # three lines or more here, and a block whose later lines all open with a capital is left as it is.
        ind = {len(l) - len(l.lstrip()) for l in lines[1:]}
        if len(ind) != 1 or len(lines) < 3 or all(l.lstrip()[:1].isupper() or not l.lstrip()[:1].isalpha() for l in lines[1:]):
            return 'indented line'
    if any(all_caps(l) for l in lines):
        return 'all-capitals line'
    if re.search(r'\S {3,}\S', raw_block):
        return 'run of spaces'
    for a, b in zip(lines, lines[1:]):
        first = b.split()[0] if b.split() else ''
        if len(a.rstrip()) + 1 + len(first) < width - MARGIN:
            return 'short line'
    return 'reflow'


HEADING = re.compile(r'^\d{1,3}\. _[^_]+_$')


def hanging_prose(block, raw_block, before, width):
    """Two marks of wrapped prose with a hanging indent that decide() leaves alone (December 22, 2026, The City of God):
    'heading', a numbered chapter heading wholly in italics, and 'argument', the all-capitals summary that follows a
    block reading "ARGUMENT.". Every later line has one indent and every break is a wrap; otherwise ''."""
    lines = raw_block.split('\n')
    if len(lines) < 2 or len({len(l) - len(l.lstrip()) for l in lines[1:]}) != 1:
        return ''
    if any(len(a.rstrip()) + 1 + len(b.split()[0]) < width - MARGIN for a, b in zip(lines, lines[1:])):
        return ''
    if before == 'ARGUMENT.' and all(all_caps(l) for l in lines):
        return 'argument'
    return 'heading' if HEADING.match(block) else ''


NOTE = re.compile(r'^(\[(Note|Footnote)\b|\[\d{1,3}\] \S|[*\u2020\u2021] ?[A-Za-z0-9(])')
BREAK = re.compile(r'^[*\u2042 \t]+$')
PARA_MIN = 160


def block_kind(block, raw_block):
    """Display-only kind of a body block, from the file's own marks (December 20, 2026), or ''. No character changes;
    the reader only adds a class. 'break': a row of asterisks. 'note': a block the file itself marks as a note
    ("[Note: ...]", "[Footnote 3: ...]", "[3] ...", or a short line led by an asterisk or dagger). 'caps': a short
    block set wholly in capitals (a heading in the printed book), without aligned columns. 'para': a long one-line
    paragraph that opens with a letter (our own transcriptions keep one paragraph to a line, so the reflow rule never
    names them prose)."""
    if START.search(block) or END.search(block):
        return ''
    if BREAK.match(block):
        return 'break' if block.count('*') >= 3 or '\u2042' in block else ''
    lines = raw_block.split('\n')
    if NOTE.match(block) and (len(block) <= 1500 if block[0] == "[" else (len(lines) == 1 and len(block) < 240)):
        return 'note'
    if len(block) <= 400 and all(all_caps(l) for l in lines) and not re.search(r'\S {3,}\S', raw_block):
        return 'caps'  # lines the file centres with spaces are centred by the page instead; aligned columns stay
    if len(lines) == 1 and len(block) >= PARA_MIN and re.match(r'["\'\u201c\u2018(]?[A-Za-z]', block) \
            and not re.match(r'[IVXLC]+\. ', block):  # a numbered paragraph keeps its plain indent and takes no drop cap
        return 'para'
    return ''


def set_in(raw_block):
    """True when every line of a block starts two or more spaces in from the margin: the file's own mark of a
    quotation. Used only for blocks the reflow rule already found to be wrapped prose."""
    lines = raw_block.split('\n')
    return len(lines) > 1 and all(len(l) - len(l.lstrip()) >= 2 for l in lines)


def ranges_of(idx):
    out = []
    for i in idx:
        if out and out[-1][1] == i - 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return out


def underscore_spans(text):
    """Paired _underscores_ in one block: [(start, end)] with both underscores inside the span, or [] if they do not
    pair cleanly. Runs of two or more underscores (rules, blanks) are not markers and leave the block alone."""
    if re.search(r'__', text):
        return []
    marks = [m.start() for m in re.finditer(r'_', text)]
    if not marks or len(marks) % 2:
        return []
    spans = []
    for a, b in zip(marks[::2], marks[1::2]):
        before = text[a - 1] if a else ' '
        after = text[b + 1] if b + 1 < len(text) else ' '
        inner = text[a + 1:b]
        if before.isalnum() or after.isalnum() or not inner.strip() or inner[0].isspace() or inner[-1].isspace():
            return []
        spans.append((a, b + 1))
    return spans


PICTURE = re.compile(r'\[Illustration(?::\s*)?')
BOLD = re.compile(r'(?<![=\w])=(?=[^\s=])([^=]{1,200}?)(?<=[^\s=])=(?![=\w])')
EM_ONLY_LABEL = 'Automatic layout: _underscored_ words are shown in italics and picture placeholders are hidden. The text is unchanged.'


def bold_spans(text):
    """Project Gutenberg's =bold= marks in one block (December 30, 2026): [(start, end, kind)]. 'b' shows the words in
    bold with both equals signs hidden; where the words carry _underscores_ of their own, only the two signs are hidden
    ('h') and the italics stand. A block with an odd number of equals signs, or one sign that is not part of a clean
    pair, is left exactly as it is."""
    n = text.count('=')
    if not n or n % 2:
        return []
    found = list(BOLD.finditer(text))
    if 2 * len(found) != n:
        return []
    out = []
    for m in found:
        if '_' in m.group(1):
            out += [(m.start(), m.start() + 1, 'h'), (m.end() - 1, m.end(), 'h')]
        else:
            out.append((m.start(), m.end(), 'b'))
    return out


def picture_spans(B, s, t):
    """Project Gutenberg's picture placeholders (December 30, 2026): {block: [(start, end, 'h')]} hides "[Illustration]"
    whole, and the "[Illustration: " and the closing "]" around a caption, which stays. A caption may run over several
    blocks (at most six); a placeholder that never closes, or that holds another bracket, is left as it is. Second
    value: the blocks that are nothing but a bare placeholder."""
    spans, bare = {}, []
    for i in range(s, t):
        b = B[i]
        for m in PICTURE.finditer(b):
            close, nxt = b.find(']', m.end()), b.find('[', m.end())
            if close >= 0 and (nxt < 0 or nxt > close):
                if close == m.end():
                    spans.setdefault(i, []).append((m.start(), close + 1, 'h'))
                    if m.start() == 0 and close + 1 == len(b):
                        bare.append(i)
                else:
                    spans.setdefault(i, []).extend([(m.start(), m.end(), 'h'), (close, close + 1, 'h')])
            elif close < 0 and nxt < 0:
                for j in range(i + 1, min(i + 7, t)):
                    if '[' in B[j]:
                        break
                    if ']' in B[j]:
                        if B[j].count(']') == 1 and B[j].endswith(']'):
                            spans.setdefault(i, []).append((m.start(), m.end(), 'h'))
                            if m.start() == 0 and m.end() == len(b):
                                bare.append(i)
                            spans.setdefault(j, []).append((len(B[j]) - 1, len(B[j]), 'h'))
                        break
    return spans, bare


def display_marks(e, B, s, t, skip=()):
    """[[block, start, end, kind]] for the layout file's 'marks', and the bare-placeholder blocks."""
    pics, bare = picture_spans(B, s, t)
    out = []
    for i in range(s, t):
        if i in skip:
            continue
        got = list(pics.get(i, []))
        if e['id'].startswith(('pg-', 'fp-')):  # our own transcriptions carry no =bold= marks; a stray = there is the scan's
            got += bold_spans(B[i])
        out += [[i, a, b, k] for a, b, k in sorted(got)]
    return out, [i for i in bare if i not in skip]


def em_only_layout(w, e):
    """A verse work (EXCLUDE) keeps every line as the file has it. Its layout file, written only where there is
    something to show, carries nothing but the italics and the hidden marks: no reflow, no kinds but 'mark', no
    display quotation marks."""
    raw = (ROOT / e['text']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == e['sha256'], e['id'] + ': TXT changed'
    B = [b for b, r in raw_blocks(raw.decode('utf-8-sig'))]
    s = next((i + 1 for i, b in enumerate(B) if START.search(b)), 0)
    t = next((i for i, b in enumerate(B) if END.search(b)), len(B))
    f = e.get('readerFormatting')
    if f and f.get('sha256') == e['sha256']:
        return None
    em = [[i, a, b] for i in range(s, t) for a, b in underscore_spans(B[i])]
    marks, bare = display_marks(e, B, s, t)
    if not em and not marks:
        return None
    return {'edition': e['id'], 'work': w['id'], 'sha256': e['sha256'], 'emOnly': True, 'label': EM_ONLY_LABEL,
            'body': [s, t - 1], 'reflow': [], 'em': em, **({'marks': marks} if marks else {}),
            **({'kinds': {'mark': ranges_of(bare)}} if bare else {}),
            'stats': {'emphasisSpans': len(em), 'marks': len(marks)}}


def fold(s):
    s = unicodedata.normalize('NFKD', html.unescape(s))
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace('æ', 'ae').replace('œ', 'oe').replace('—', ' ').replace('--', ' ')
    return ' '.join(re.findall(r"[a-z0-9]+", s))


class Paras(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.cur = [], None

    def handle_starttag(self, tag, attrs):
        if tag in ('p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'pre', 'blockquote') and self.cur is None:
            self.cur = [tag, '', 0]
        elif tag == 'br' and self.cur is not None:
            self.cur[2] += 1
            self.cur[1] += ' '

    def handle_endtag(self, tag):
        if self.cur is not None and tag == self.cur[0]:
            self.out.append(tuple(self.cur))
            self.cur = None

    def handle_data(self, d):
        if self.cur is not None:
            self.cur[1] += d


def html_records():
    recs = {}
    for p in sorted((ROOT / 'data/sources/gutenberg-html').glob('*.json')):
        r = json.loads(p.read_text())
        recs['pg-%d' % r['id']] = r
    return recs


def html_ordinary(rec):
    """Folded-text keys of the blocks the pinned HTML marks as ordinary paragraphs (and of everything it marks)."""
    data = gzip.decompress((ROOT / rec['file']).read_bytes())
    assert hashlib.sha256(data).hexdigest() == rec['sha256'], rec['file'] + ' does not match its record'
    doc = data.decode('utf-8')
    a, b = doc.find('*** START OF'), doc.find('*** END OF')
    p = Paras()
    p.feed(doc[a:b] if a > 0 and b > a else doc)
    ordinary = {fold(t) for tag, t, br in p.out if tag == 'p' and br == 0 and fold(t)}
    return ordinary


NOTE_OPEN = re.compile(r'^\[(\d{1,3})\] \S')
NOTE_CALL = re.compile(r'\[(\d{1,3})\]')


def open_access_book(e):
    """True for a modern book under its own open license (source kind open-access-book): its notes are linked."""
    p = ROOT / 'data/sources' / (e['id'] + '.json')
    return p.exists() and json.loads(p.read_text()).get('kind') == 'open-access-book'


def note_continuations(B, s, t):
    """Blocks that carry a note on after its first paragraph: the long blocks right after a "[n] text" block that are followed by the
    next "[n] text" block (a run that ends in anything else is body text)."""
    out, i = set(), s
    while i < t:
        if NOTE_OPEN.match(B[i]):
            j = i + 1
            while j < t and not NOTE_OPEN.match(B[j]) and len(B[j]) >= 80 and not B[j].startswith('***'):
                j += 1
            if j < t and j > i + 1 and NOTE_OPEN.match(B[j]):
                out.update(range(i + 1, j))
            i = j
        else:
            i += 1
    return out


def heading_kinds(e, B, s, t):
    """{block: kind} for the sub-headings the publisher's EPUB marks (data/sources/open-access/<id>.headings.json, written by
    tools/open_access_epub.py --headings): the heading's level picks subhead, subhead2 or subhead3. Matched to the TXT from the end
    backwards, word for word, so a heading that the book's own contents list repeats is found in the text and not in the list."""
    p = ROOT / 'data/sources/open-access' / (e['id'] + '.headings.json')
    if not p.exists():
        return {}
    out, at = {}, t - 1
    for level, text in reversed(json.loads(p.read_text())):
        j = at
        while j >= s and B[j].replace('_', '') != text:
            j -= 1
        if j < s:
            continue  # not found: leave it as a paragraph
        out[j] = 'subhead' + ('' if level <= 2 else '2' if level == 3 else '3')
        at = j - 1
    return out


def note_links(B, s, t):
    """[[call block, start, end, note block]] for each "[n]" call in running text that has its "[n] text" note block later in the
    same book (notes follow their chapter and the numbers start again in the next one). A call or a note with no partner stays plain."""
    pending, out = {}, []
    for i in range(s, t):
        m = NOTE_OPEN.match(B[i])
        if m:
            q = pending.get(m.group(1))
            if q:
                c = q.pop(0)
                out.append([c[0], c[1], c[2], i])
            continue
        for m in NOTE_CALL.finditer(B[i]):
            if m.start() > 0:
                pending.setdefault(m.group(1), []).append((i, m.start(), m.end()))
    return out


def edition_layout(w, e, recs):
    raw = (ROOT / e['text']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == e['sha256'], e['id'] + ': TXT changed'
    text = raw.decode('utf-8-sig')
    RB = raw_blocks(text)
    B = [b for b, r in RB]
    s = next((i + 1 for i, b in enumerate(B) if START.search(b)), 0)
    t = next((i for i, b in enumerate(B) if END.search(b)), len(B))
    width = wrap_width(text)
    f = e.get('readerFormatting')
    verified = set()
    if f and f.get('sha256') == e['sha256']:
        for lo, hi in f['proseRanges']:
            verified.update(range(lo, hi + 1))
        verified.update(v['block'] for v in f['verse'])
        verified.update(x['block'] for x in f.get('emphasis', []))
    ordinary = html_ordinary(recs[e['id']]) if e['id'] in recs else None
    reflow, kept, reasons, multi, screen, arguments = [], [], {}, 0, [], []
    for i in range(s, t):
        d = decide(RB[i][1], width)
        if d == 'single line':
            continue
        multi += 1
        hanging = hanging_prose(B[i], RB[i][1], B[i - 1].strip() if i else '', width)
        if i in verified:
            d = 'scan-verified formatting'
        elif (e['id'], i) in KEEP:
            d = KEEP[(e['id'], i)]
        elif d == 'reflow' and ordinary is not None and fold(B[i]) not in ordinary:
            d = 'not an ordinary paragraph in the pinned HTML'
        elif hanging and d != 'reflow':
            d = 'reflow'
            screen.append(i)  # on screen only: the published EPUB and PDF keep the file's lines (build_epub.py)
            if hanging == 'argument':
                arguments.append(i)
        if d == 'reflow':
            reflow.append(i)
        else:
            kept.append(i)
            reasons[d] = reasons.get(d, 0) + 1
    em = [[i, a, b] for i in range(s, t) if i not in verified for a, b in underscore_spans(B[i])]
    marks, bare = display_marks(e, B, s, t, verified)
    ranges = []
    for i in reflow:
        if ranges and ranges[-1][1] == i - 1:
            ranges[-1][1] = i
        else:
            ranges.append([i, i])
    share = len(reflow) / multi if multi else 0.0
    kinds, flowed, unflowed = {}, set(reflow), {}
    oa = open_access_book(e)
    note_more = note_continuations(B, s, t) if oa else set()
    heads = heading_kinds(e, B, s, t) if oa else {}
    for i in range(s, t):
        k = '' if i in verified else block_kind(B[i], RB[i][1])
        if i in heads and i not in verified:
            k = heads[i]
        if oa and k != 'break' and not k.startswith('subhead') and i not in verified and (NOTE_OPEN.match(B[i]) or i in note_more):
            k = 'note'  # a long scholarly note, and the paragraphs that carry it on, are still notes
        if i in arguments:
            if k:
                unflowed[str(i)] = k  # what the block is where the screen-only layout is left out
            k = 'argument'
        if not k and i in flowed and i not in screen and set_in(RB[i][1]):
            k = 'quote'
        if i in bare:
            k = 'mark'  # a bare picture placeholder: the reader closes the gap it would leave (styles.css)
        if not k and screen and i not in verified and HEADING.match(B[i]):
            k = 'summary'  # a chapter's italic heading: no drop cap on its number (styles.css)
        if k:
            kinds.setdefault(k, []).append(i)
    if len(kinds.get('quote', [])) > 0.4 * max(1, len(reflow) - len(screen)):
        del kinds['quote']  # a file that sets every paragraph in from the margin has no quotations to show
    kinds = {k: ranges_of(v) for k, v in sorted(kinds.items())}
    from reader_formatting import structure_for
    st = structure_for(e)
    fn = note_links(B, s, t) if oa else []  # linked notes: only for the modern open-access books
    return {
        **({'structure': st} if st else {}),  # roles and italics from data/structured/ for editions without chapter pages
        'edition': e['id'], 'work': w['id'], 'sha256': e['sha256'], 'wrapWidth': width, 'threshold': width - MARGIN,
        'body': [s, t - 1], 'reflow': ranges, 'em': em, **({'marks': marks} if marks else {}),
        **({'kinds': kinds} if kinds else {}),
        **({'fn': fn} if fn else {}),
        **({'screenOnly': screen} if screen else {}),
        **({'unflowedKinds': unflowed} if unflowed else {}),
        'stats': {'multiLineBlocks': multi, 'reflowed': len(reflow), 'kept': len(kept), 'share': round(share, 3),
                  'keptBecause': dict(sorted(reasons.items())), 'emphasisSpans': len(em),
                  'pinnedHtml': e['id'] in recs},
    }, reflow


def build(write=True):
    lib = json.loads((ROOT / 'data/library.json').read_text())
    recs = html_records()
    report = {'note': 'Generated by tools/auto_layout.py. Display-only layout; no hosted text changes.',
              'rule': {'wrapWidth': '98th percentile of the file\'s non-blank line lengths', 'margin': MARGIN,
                       'keep': ['%s block %d: %s' % (k[0], k[1], v) for k, v in sorted(KEEP.items())]},
              'label': LABEL, 'editions': {}, 'excluded': {}, 'spotCheck': []}
    files, pool = {}, []
    for w in lib['works']:
        for e in w['editions']:
            if not e.get('text'):
                continue
            if w['id'] in EXCLUDE:
                report['excluded'][e['id']] = EXCLUDE[w['id']]
                lay = em_only_layout(w, e)
                if lay:
                    files[e['id']] = lay
                continue
            lay, reflow = edition_layout(w, e, recs)
            st = lay['stats']
            row = dict(work=w['title'], **{k: st[k] for k in ('multiLineBlocks', 'reflowed', 'kept', 'share', 'emphasisSpans', 'pinnedHtml', 'keptBecause')})
            report['editions'][e['id']] = row
            files[e['id']] = lay
            pool += [(e['id'], i) for i in reflow]
    rnd = random.Random(20261114)
    report['spotCheck'] = [{'edition': ed, 'block': i} for ed, i in sorted(rnd.sample(pool, min(20, len(pool))))]
    if write:
        OUT.mkdir(parents=True, exist_ok=True)
        keep = set(files) | {'report'}
        for p in OUT.glob('*.json'):
            if p.stem not in keep:
                p.unlink()
        for k, v in files.items():
            (OUT / (k + '.json')).write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')) + '\n')
        (OUT / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n')
    return files, report


if __name__ == '__main__':
    files, rep = build()
    on = rep['editions']
    print('auto layout: %d editions on (%d blocks reflowed, %d kept, %d emphasis spans); %d excluded by name'
          % (len(on), sum(r['reflowed'] for r in on.values()), sum(r['kept'] for r in on.values()),
             sum(r['emphasisSpans'] for r in on.values()), len(rep['excluded'])))
