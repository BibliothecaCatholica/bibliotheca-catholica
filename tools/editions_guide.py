"""The page "How we make our editions" (/guides/how-we-make-our-editions/), one hosted book followed from an old printing to the page a reader sees.

Every figure is read from the edition's own records (data/library.json, data/sources/<id>.json, data/epubs.json, data/pdfs.json) when the
guide is built, so the page cannot drift from them. Counts of editions are rounded down to the nearest ten so data/guides.js does not change
with every hosted book. The example is The Dark Night of the Soul (ia-darknightofsoul00sain-ne, the edition read again from the page images; it replaced ia-darknightofsoul00sain). The page image is page 82 of that printing, from the
Internet Archive scan, cropped: public domain. Wording follows docs/PROJECT-RULES.md rules 12, 13, and 16: it says only what was done, never
"proofread" for a text that was not, and it names no other website.
"""
from html import escape as E
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EID = 'ia-darknightofsoul00sain-ne'
SLUG = 'how-we-make-our-editions'
URL = '/guides/' + SLUG + '/'
TITLE = 'How We Make Our Editions'
DESC = 'How one hosted book goes from a named old printing to the page you read: scan, transcription, page check, credit, and downloads, with a real page shown.'
LEDE_LINK = '<a href="' + URL + '">How we make our editions</a>'


def _j(p):
    return json.loads((ROOT / p).read_text())


def _tens(n):
    return 'more than %d' % (n // 10 * 10)


def kinds(lib):
    """Counts of hosted (not retired) editions by what their credit line says, from data/library.json."""
    k = dict(transcribed=0, prepared_checked=0, prepared=0, translated=0, plain=0)
    for w in lib['works']:
        for e in w['editions']:
            if e.get('retired') or not e.get('text'):
                continue
            c = e.get('editionCredit') or ''
            if c.startswith('Translated by'):
                k['translated'] += 1
            elif 'transcribed from' in c:
                k['transcribed'] += 1
            elif 'prepared from' in c and 'checked against' in c:
                k['prepared_checked'] += 1
            elif 'prepared from' in c:
                k['prepared'] += 1
            elif not c:
                k['plain'] += 1
    return k


def excerpt():
    """Paragraphs 8 and 9 of page 82, exactly as the hosted TXT has them."""
    t = (ROOT / ('data/texts/' + EID + '.txt')).read_text()
    a = t.index('8. In the second place, the pain of the soul')
    b = t.index('\n\nCHAPTER VI.', a)
    return t[a:b].split('\n\n')  # [para 8, para 9]


def figure():
    p8, p9 = excerpt()
    assert p9.startswith('9. This was the experience of Job'), p9[:40]
    p9h = '<mark class="slip">9.</mark>' + E(p9[2:])
    return ('<figure class="make-fig"><div class="make-pair">'
            '<div class="make-scan"><img src="/assets/editions/dark-night-page-82.jpg" width="860" height="887" loading="lazy" '
            'alt="Part of page 82 of the 1908 printing: paragraph 8, and paragraph 9, which begins with a printed numeral 9."></div>'
            '<blockquote class="make-text" lang="en"><p>' + E(p8) + '</p><p>' + p9h + '</p></blockquote></div>'
            '<figcaption>Left: the top of page 82 of the 1908 printing, from the Internet Archive scan. Right: the same two paragraphs as our text file holds them, running on to the next page. '
            'The page number and running head are removed, and the footnotes are kept apart as notes after the paragraph. The printed numeral 9 (marked) and the dagger after \u201cgreatness\u201d read as printed. '
            'The earlier edition of this book read that 9 as the letter g, among other slips, so it was replaced by this one, read again from the page images.</figcaption></figure>')


def html():
    lib = _j('data/library.json')
    r = _j('data/sources/' + EID + '.json')
    ep = _j('data/epubs.json')['epubs'][EID]
    pdf = _j('data/pdfs.json')['pdfs'].get(EID)  # a PDF is named only once one exists for this edition
    w = next(x for x in lib['works'] if any(e['id'] == EID for e in x['editions']))
    e = next(e for e in w['editions'] if e['id'] == EID)
    v = r['volumes'][0]
    g = r['readGate']
    k = kinds(lib)
    n = lambda x: format(x, ',')
    rate = format(r['readRate'] * 100, '.2f') + '%'
    cover = '/assets/covers/' + EID + '.webp'
    work = '/work/' + w['id'] + '/'
    rec = '/credits/#ed-' + EID
    return (
        '<div class="guide-page make-page"><div class="page-head"><div class="eyebrow">Guides · Editions</div>'
        '<h1>How we make our editions</h1>'
        '<p class="lede">Every book here starts as a named, dated, public domain printing. This page follows one of them, ' + E(w['title']) + ', from the old page to the page you read, and then says plainly where our other editions differ.</p></div>'
        '<section class="guide-section">'
        '<figure class="make-cover"><img src="' + cover + '" width="320" height="480" alt="The painted cover of our edition of ' + E(w['title']) + '." loading="lazy">'
        '<figcaption>' + E(w['title']) + ', ' + E(w['author']) + '. <a href="' + work + '">Open the book</a>.</figcaption></figure>'
        '<ol class="make-steps">'
        '<li><h2>The printing</h2><p>We begin by naming the exact printing: ' + E(w['title']) + ', translated by David Lewis, with an introductory essay by Benedict Zimmerman, O.C.D. '
        '(' + E(v['publisher']) + ', London, ' + str(v['year']) + '). The title page, the publisher, the place, and the year have to be read on the page image, because the named printing is what makes the text public domain here. '
        'The work was first published in 1618, and this printing is of 1908. We do not host a book whose printing we cannot name and date.</p></li>'
        '<li><h2>The scan</h2><p>We work from a public scan of that printing, ' + '<a href="' + E(v['url']) + '" target="_blank" rel="noopener">' + E(v['identifier']) + '</a>'
        ' at the Internet Archive, digitized by the Gumberg Library of Duquesne University. We keep the OCR file we started from, and its checksum, in the book’s record.</p></li>'
        '<li><h2>Our transcription</h2><p>Optical character recognition turns the page images into text. For this book we read every page image again, block by block, with an OCR engine, and kept the engine\u2019s reading. '
        'Running heads, page numbers, and library stamps are removed, footnotes are kept apart as notes after the paragraph they belong to, chapter and stanza numerals are kept as headings, and words split at line ends are rejoined. '
        'Four pages (107, 108, 133, and 134) had no such reading and come from the Internet Archive\u2019s text, and the index is left out with a note. '
        'OCR reads the page. Across our editions an AI model may correct a doubtful word against the page image, and every such change is logged. No AI model writes a word from memory or from another edition.</p>' + figure() + '</li>'
        '<li><h2>The page check</h2><p>We score the text before it is hosted. The score is the share of words that are known words, meaning they appear in our vocabulary built from texts that were proofread, or were checked against the page image. '
        'For this edition it is ' + rate + ' of ' + n(r['words']) + ' words, with ' + str(r['unknownWords']) + ' unknown words flagged in the text. '
        'A book must reach 99.5% to be hosted.</p>'
        '<p class="make-caution">This score is a floor for the text, not proofreading. It cannot see a misreading that happens to spell another real word, or a stray mark, or a lost numeral. No edition of ours is called proofread unless it was.</p></li>'
        '<li><h2>Corrections</h2><p>Where a page image shows that the reading went wrong, the fix is made against that same image and written down. For this book two such fixes are logged: the contents page, which the reading had lost, was put back, and one paragraph split across a page turn was joined. '
        'A Greek footnote was checked on the page image: all but two marks read as printed, and the two that are hard to tell at the scan\u2019s size stand as the reading gave them. '
        'The text file itself never changes once it is hosted, because its checksum is pinned. A correction becomes a new edition, and the older one stays on file with a pointer to its replacement.</p></li>'
        '<li><h2>The credit</h2><p>Each edition carries one quiet line, and it says only what we did: &ldquo;' + E(e['editionCredit']) + '.&rdquo; The full record, with the rights basis, the source, and the SHA-256 of the exact file, is on <a href="' + rec + '">Sources and credits</a>.</p></li>'
        '<li><h2>The cover</h2><p>The cover is a painting made for this edition, and it is recorded on the credits page like every other image.</p></li>'
        '<li><h2>The free downloads</h2><p>Reading here comes first. The same text is also free as an <a href="' + E(ep['url']) + '">EPUB</a>, ' + ('a <a href="' + E(pdf['url']) + '">PDF</a>, and ' if pdf else 'and ') + 'a plain <a href="' + E(e['text']) + '">text file</a>, '
        'each carrying the credit line. The EPUB is checked with EPUBCheck when it is built.</p></li>'
        '</ol></section>'
        '<section class="guide-section"><h2>Our editions are not all made the same way</h2>'
        '<p>The credit line on each book tells you which kind it is. This is our general standard. Where a book differs, its own notes say so.</p>'
        '<ul>'
        '<li><strong>Transcribed from a scan</strong> (' + _tens(k['transcribed']) + ' editions): made the way this page describes, from a named printing.</li>'
        '<li><strong>Prepared from another text</strong> (' + _tens(k['prepared_checked'] + k['prepared']) + ' editions): a text from Project Gutenberg or a similar source that we structured for reading. Where the credit says &ldquo;checked against&rdquo; a printing, the text was compared word by word with a dated scan of that printing and agreed at 95% or better. The comparison is a measure of agreement, not a proofread.</li>'
        '<li><strong>Machine-assisted translations</strong> (' + (str(k['translated']) + ' so far' if k['translated'] < 10 else _tens(k['translated'])) + '): a language model drafts them beside a Latin, French, or Italian original that we transcribed ourselves. They are labelled as drafts that no person has reviewed, and they are checked by script and by sample, not read through by a person. Read the original beside them.</li>'
        '<li><strong>Texts kept as their source published them</strong> (' + _tens(k['plain']) + ' editions, mostly Project Gutenberg files): we do not claim them as our own work, and they keep their source’s notices.</li>'
        '</ul></section>'
        '<section class="guide-section"><h2>If you find a mistake</h2>'
        '<p>Tell us, as <a href="/policy/">our policy page</a> describes, naming the edition and the passage. We confirm it on the page image, fix it in a new edition, and say so on the record.</p>'
        '<p>A hosted text never changes. A correction is a new edition with the next version number, and the one it replaces stays open at its own address. So a copied citation names the version it was taken from, and a paragraph link always opens the text it was copied from. Each edition\'s record in <a href="/credits/">Sources and credits</a> keeps its corrections log: the version, the date, and what changed, written only from what our records can show.</p>'
        '<h2>Continue</h2><ul>'
        '<li><a href="/credits/">Sources and credits, every edition and checksum</a></li>'
        '<li><a href="/guides/verified-edition-standard/">The verified edition standard</a></li>'
        '<li><a href="/rights/">Rights and permissions</a></li></ul></section></div>')
