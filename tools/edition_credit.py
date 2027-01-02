"""The credit mark of a hosted edition: one source of wording for every place it appears (owner decision, December 2026;
docs/PROJECT-RULES.md rule 16, docs/HOSTED-EDITIONS.md "The credit mark").

From an edition record in data/library.json (editionCredit, contributors, translation, source, id, and its work's id) this
returns the credit in three sizes, with the wording approved in the mockup (credit-mockup-v2):

  * the full block (EPUB front page and colophon, reading page colophon),
  * the short line (under each EPUB chapter; the PDF page footer),
  * the plain-text block (top and bottom of the credited download, data/texts/ itself is never touched).

Three versions, chosen from what editionCredit says (rule 16: the credit says only what we did):
  ours         "transcribed from <printing>": "Text read from a scan ... then checked and corrected" is said only here.
               "checked against", "edited from", and "prepared from <source>" (not Gutenberg) say only what editionCredit says.
  gutenberg    "prepared from Project Gutenberg #N": the license and notices stay with the text.
  translation  the edition has `translation`: the existing label, editionCredit, and the CC BY 4.0 request. No license changes.
An edition with no editionCredit has no credit text and nothing about a printing: credit() returns None.

The credit is a request, not a license term (LICENSING.md section 4). It is never put inside the book's sentences.
scripts/library.js mirrors creditReuse(); tests/test_edition_credit.py checks that the words agree."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://bibliothecacatholica.com'
HOST = 'bibliothecacatholica.com'
EDITION_YEAR = 2026
NAME = 'Bibliotheca Catholica'
TR_LABEL = 'Translation: Bibliotheca Catholica, machine-assisted draft, not human-reviewed. Check against the original.'  # same words as TR_LABEL in scripts/library.js
TR_REVIEWED = 'Translation: Bibliotheca Catholica, machine-assisted, reviewed by a person.'
PD = 'The work is in the public domain in the United States, and we claim no copyright in it.'
KEEP_OURS = 'If you share or host this edition, or even one chapter, please keep this credit with it.'  # same words as REUSE_OURS in scripts/library.js
PD_PG = 'Public domain in the United States. The Project Gutenberg license and notices stay with this text.'
KEEP_PG = 'If you share or host it, or one chapter, please keep these credits with it.'  # same words as REUSE_PG in scripts/library.js
CC_BY = 'This translation is licensed CC BY 4.0: please credit Bibliotheca Catholica, link to this edition, and say if you changed it.'
RULE = '-' * 72  # the plain-text download's separator

_LIB = {}


def library():
    if not _LIB:
        _LIB['d'] = json.loads((ROOT / 'data/library.json').read_text())
        _LIB['ed'] = {e['id']: (w, e) for w in _LIB['d']['works'] for e in w['editions']}
    return _LIB['d']


def edition_index():
    library()
    return _LIB['ed']


def work_url(wid):
    return '%s/work/%s/' % (SITE, wid)


def work_path(wid):
    return '%s/work/%s/' % (HOST, wid)


def original_language(e):
    """The language of the text a translation of ours was made from (the edition named in translation.of)."""
    t = e.get('translation')
    if not t:
        return ''
    o = edition_index().get(t.get('of'))
    return (o[1].get('language') if o else '') or ''


def kind(e):
    """'translation', 'gutenberg', 'ours' (transcribed from a scan), 'derived' (checked against, edited from, or prepared
    from a source that is not Gutenberg: says only what editionCredit says), or None for an edition with no credit."""
    c = (e.get('editionCredit') or '').strip()
    if not c:
        return None
    if e.get('translation'):
        return 'translation'
    if re.match(r'^Bibliotheca Catholica edition, prepared from Project Gutenberg #\d+', c):
        return 'gutenberg'
    if c.startswith('Bibliotheca Catholica edition, transcribed from'):
        return 'ours'
    return 'derived'


def person(name):
    """'Pusey, E. B. (Edward Bouverie), 1800-1882' -> 'E. B. Pusey'; a name already in reading order is kept."""
    n = re.split(r', (?=\d)', name.strip())[0]
    n = re.sub(r'\s*\([^)]*\)', '', n).strip()
    m = re.fullmatch(r'([^,]+), ([^,]+)', n)
    return m.group(2) + ' ' + m.group(1) if m else n


def oxford(items):
    items = list(items)
    if len(items) <= 2:
        return ' and '.join(items)
    return ', '.join(items[:-1]) + ', and ' + items[-1]


def translators(e):
    return [person(c['name']) for c in e.get('contributors') or [] if c.get('role', '').lower().startswith('translator')]


def split_printing(tail):
    """(year, printing) from the last parenthesis of an editionCredit's source that holds a year: '(Edinburgh: T. & T.
    Clark, 1873)' -> ('1873', 'Edinburgh: T. & T. Clark'). Only the first printing of a list ('; ') is read. None when the
    credit gives no single dated printing."""
    groups = re.findall(r'\(([^()]*\b\d{4}\b[^()]*)\)', tail)
    if not groups:
        return None
    seg = groups[-1].split(';')[0].strip()
    m = re.search(r'\b(\d{4})\b(?!.*\b\d{4}\b)', seg)
    if not m or not re.search(r'[A-Za-z]', seg[:m.start()]):
        return None
    return m.group(1), re.sub(r'[,\s]+$', '', seg[:m.start()]).strip()


def pg_credits(e, text=None):
    """The transcriber named on the 'Credits:' line of the Project Gutenberg header, if the text has one."""
    if text is None:
        p = ROOT / e['text']
        text = p.read_text(encoding='utf-8-sig', errors='replace')[:6000] if p.exists() else ''
    m = re.search(r'^Credits:[ \t]*(.+?)[ \t]*$', text[:6000], re.M)
    if not m:
        return ''
    # Strip stray C1 control bytes (e.g. \x8a in PG #45811 header) without touching stored text bytes.
    return ''.join(ch for ch in m.group(1) if not (0x80 <= ord(ch) <= 0x9F or ord(ch) < 0x20)).strip()


def pg_checked(c):
    """('the 1838 printing (Oxford; ...)', whole phrase) for 'and checked against the printing (Oxford, 1838)'."""
    m = re.search(r'and checked against the (printings?) \((.*)\)\s*$', c)
    if not m:
        return ''
    y = re.fullmatch(r'(.*?),\s*(\d{4})', m.group(2)) if m.group(1) == 'printing' else None
    if y:
        return 'the %s printing (%s)' % (y.group(2), y.group(1))
    return 'the %s (%s)' % (m.group(1), m.group(2))


def credit(w, e, text=None):
    """The credit of an edition as a dict, or None for an edition with no editionCredit.

    keys: kind, url, para (the full block's paragraphs, plain text, in order), cite (plain), cite_html (with the title in
    italics, escaped), line (short line), footer (PDF page footer, after the page number), top and bottom (plain-text download),
    credit_text (schema.org creditText), reuse (the reading page's one sentence)."""
    k = kind(e)
    if not k:
        return None
    c = e['editionCredit'].strip().rstrip('.')
    wid = w['id']
    url, path = work_url(wid), work_path(wid)
    trs = translators(e)
    tr_line = 'Translation by %s.' % oxford(trs) if trs and k != 'translation' else ''
    author, title = w['author'], w['title']
    if k == 'translation':
        reviewed = (e.get('translation') or {}).get('humanReviewed')
        lang = original_language(e)
        label = TR_REVIEWED if reviewed else TR_LABEL
        reuse = CC_BY + (' The %s original is in the public domain in the United States.' % lang if lang else '')
        para = [label, c + '.', reuse]
        cite_tail = 'English translation by Bibliotheca Catholica (machine-assisted), %d.' % EDITION_YEAR
        cite_post = ', ' + cite_tail
        line = 'Translation by Bibliotheca Catholica, machine-assisted draft%s · CC BY 4.0 · %s' % ('' if reviewed else ', not human-reviewed', path)
        footer = 'Translation by Bibliotheca Catholica, machine-assisted draft · CC BY 4.0'
        top = [label, 'Licensed CC BY 4.0: please credit Bibliotheca Catholica, link to this edition, and say if you changed it.', path]
        bottom = ['Translation by Bibliotheca Catholica (machine-assisted), CC BY 4.0.', path]
        credit_text = ' '.join([c + '.', 'Licensed CC BY 4.0.'])
    elif k == 'gutenberg':
        n = re.match(r'^Bibliotheca Catholica edition, prepared from Project Gutenberg #(\d+)', c).group(1)
        by = pg_credits(e, text)
        checked = pg_checked(c)
        first = 'Prepared by Bibliotheca Catholica from Project Gutenberg eBook #%s%s%s.' % (
            n, ' (transcribed by %s)' % by if by else '', ' and checked against %s' % checked if checked else '')
        our = ' Our work: %s.' % ('checking against the printing' if checked else 'preparing the text from the eBook')
        reuse = KEEP_PG
        para = [first + our]
        if tr_line:
            para.append(tr_line)
        para.append(PD_PG + ' ' + KEEP_PG)
        cite_post = '. Prepared by Bibliotheca Catholica from Project Gutenberg #%s.' % n
        line = 'Prepared by Bibliotheca Catholica from Project Gutenberg #%s · %s' % (n, path)
        footer = 'Bibliotheca Catholica · from Project Gutenberg #%s' % n
        top = ['Prepared by Bibliotheca Catholica from Project Gutenberg eBook #%s%s%s.' % (
            n, ' (transcribed by %s)' % by if by else '', ', checked against %s' % checked if checked else ''),
            'The Project Gutenberg license below stays with this text. Please keep these credits with any copy.', path]
        bottom = ['Prepared by Bibliotheca Catholica from Project Gutenberg #%s.' % n, path]
        credit_text = first + our
    else:
        reuse = KEEP_OURS
        if k == 'ours':
            tail = c[len('Bibliotheca Catholica edition, transcribed from'):].strip()
            one = split_printing(tail)
            if one:
                scan = 'Text read from a scan of the %s printing (%s), then checked and corrected by Bibliotheca Catholica.' % one
            else:
                scan = 'Text read from scans of %s, then checked and corrected by Bibliotheca Catholica.' % re.sub(r'^the (?=Internet Archive scan)', '', tail)
            first = 'Bibliotheca Catholica edition. ' + scan
        else:  # checked against, edited from, prepared from a non-Gutenberg source: only what editionCredit says
            first = c + '.'
        para = [first]
        if tr_line:
            para.append(tr_line)
        para.append(PD + ' ' + KEEP_OURS)
        cite_post = ''
        line = 'Bibliotheca Catholica edition · %s' % path
        footer = 'Bibliotheca Catholica edition · ' + HOST
        top = [first, tr_line, 'Public domain in the United States; please keep this credit with any copy.', path]
        top = [x for x in top if x]
        bottom = ['Bibliotheca Catholica edition. Please keep this credit with any copy.', path]
        credit_text = ' '.join(x for x in (first, tr_line) if x)
    # Cite as: Author, Title[, trans. X]. Bibliotheca Catholica edition, 2026. url  (the mockup's form)
    tr_cite = ', trans. %s' % oxford(trs) if trs and k != 'translation' else ''
    if k == 'translation':
        cite = 'Cite as: %s, %s%s %s' % (author, title, cite_post, url)
    elif k == 'gutenberg':
        cite = 'Cite as: %s, %s%s.%s %s' % (author, title, tr_cite, cite_post[1:], url)
    else:
        cite = 'Cite as: %s, %s%s. Bibliotheca Catholica edition, %d. %s' % (author, title, tr_cite, EDITION_YEAR, url)
    return {'kind': k, 'url': url, 'para': para, 'cite': cite, 'line': line, 'footer': footer, 'top': top, 'bottom': bottom,
            'credit_text': credit_text, 'reuse': reuse, 'title': title, 'author': author, 'tr_cite': tr_cite, 'cite_tail': cite_post}


def cite_html(c, esc):
    """The 'Cite as' line with the title in italics. esc is the caller's HTML escaper."""
    k = c['kind']
    if k == 'translation':
        return 'Cite as: %s, <i>%s</i>%s %s' % (esc(c['author']), esc(c['title']), esc(c['cite_tail']), esc(c['url']))
    if k == 'gutenberg':
        return 'Cite as: %s, <i>%s</i>%s.%s %s' % (esc(c['author']), esc(c['title']), esc(c['tr_cite']), esc(c['cite_tail'][1:]), esc(c['url']))
    return 'Cite as: %s, <i>%s</i>%s. Bibliotheca Catholica edition, %d. %s' % (esc(c['author']), esc(c['title']), esc(c['tr_cite']), EDITION_YEAR, esc(c['url']))


def reuse_sentence(e):
    """The one sentence the reading page's colophon adds (mirror: creditReuse() in scripts/library.js)."""
    k = kind(e)
    if k == 'translation':
        lang = original_language(e)
        return CC_BY + (' The %s original is in the public domain in the United States.' % lang if lang else '')
    return {'gutenberg': KEEP_PG, 'ours': KEEP_OURS, 'derived': KEEP_OURS}.get(k, '')


def wrap(s, width=72):
    import textwrap
    return textwrap.fill(s, width=width, break_long_words=False, break_on_hyphens=False)


def credited_text(w, e, raw):
    """The plain-text download of an edition with a credit: the credit block at top and bottom, the stored text between
    them byte for byte. Returns bytes, or None for an edition with no credit (its download is the stored file)."""
    c = credit(w, e, raw[:6000].decode('utf-8-sig', errors='replace'))
    if not c:
        return None
    top = wrap(' '.join(c['top'][:-1])) + '\n' + c['top'][-1] + '\n'
    bottom = wrap(' '.join(c['bottom'][:-1])) + '\n' + c['bottom'][-1] + '\n'
    sep = RULE.encode() + b'\n'
    body = raw if raw.endswith(b'\n') else raw + b'\n'
    return top.encode('utf-8') + sep + body + sep + bottom.encode('utf-8')


def credited_path(e):
    """Where the build writes the credited download: /downloads/credited/<edition id>.txt (not the stored text)."""
    return 'downloads/credited/%s.txt' % e['id']


def jsonld(w, e, c=None):
    """Book JSON-LD fields for a credited edition (tools/build_static.py work page): creditText, publisher, and where
    recorded isBasedOn and translator."""
    c = c or credit(w, e)
    if not c:
        return {}
    org = {'@id': SITE + '/#organization'}
    out = {'creditText': c['credit_text'], 'publisher': org}
    if c['kind'] == 'translation':
        out['translator'] = org
        o = edition_index().get((e.get('translation') or {}).get('of'))
        if o:
            out['isBasedOn'] = {'@type': 'Book', 'name': o[0]['title'], 'inLanguage': o[1].get('language') or 'Latin'}
    elif c['kind'] == 'gutenberg' and e.get('source', '').startswith('https://www.gutenberg.org/'):
        out['isBasedOn'] = {'@type': 'Book', 'name': e.get('sourceTitle') or w['title'], 'url': e['source']}
    return out


def archive_record(w, e, raw):
    """The credit fields of the bibliotheca-texts manifest and provenance record. The exported text bytes are not changed."""
    c = credit(w, e, raw[:6000].decode('utf-8-sig', errors='replace'))
    if not c:
        return None
    return {'kind': c['kind'], 'text': ' '.join(c['para']), 'line': c['line'], 'citeAs': c['cite'][len('Cite as: '):], 'url': c['url'],
            'request': 'The credit is a request, not a license term. Please keep it with any copy.'}
