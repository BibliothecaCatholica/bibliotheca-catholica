"""Answer-first guide pages (December 22, 2026; plan: seo/answer-pages-plan.md).

Each page answers one question a reader would type, in two to four plain sentences, then quotes the exact words of
a hosted text and links to the page where they sit. Page dicts live in tools/answers/<module>.py as PAGES_LIST;
register(PAGES) adds them to tools/guide_pages.PAGES (called at the end of guide_pages.pages()), so data/guides.js,
the static /guides/<slug>/ pages, the sitemap, and llms-full.txt pick them up like every other guide.

Page dict (all keys required unless marked optional; plain text only, no HTML):
  slug          'is-self-defense-lawful-aquinas'  (lowercase, digits, hyphens; unique across all guides)
  title         tab and guide title, about 60 characters
  description   meta description and lede, 120 to 160 characters
  question      the H1: the question a reader would type
  answer        the direct answer, 2 to 4 plain sentences; every claim must rest on a passage below
  passages      [{work, edition, loc, url, quote}] quote copied verbatim from the hosted text (whitespace may differ);
                optional 'edition_id' pins the hosted edition file for non-Summa urls
  context       ['paragraph', ...] what the passage does and does not say
  keep_reading  [{label, url}] real internal links
  edition_note  one line naming the printing; a /credits/ link is added
  eyebrow       (optional) text after "Guides · ", default "Answers"
Inline links in answer and context: [label](/internal/path/). No #anchors, no external or affiliate links,
no em-dashes or en-dashes (tests/test_answer_pages.py checks every module under tools/answers).
"""
import importlib
import pkgutil
import re
from html import escape as E

SLUG = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
LINK = re.compile(r'\[([^\]\n]+)\]\((/[^)\s#]*)\)')
REQUIRED = ('slug', 'title', 'description', 'question', 'answer', 'passages', 'context', 'keep_reading', 'edition_note')
PASSAGE_KEYS = ('work', 'edition', 'loc', 'url', 'quote')


def _inline(s):
    """Escape plain text, then turn [label](/path/) into an internal link."""
    return LINK.sub(lambda m: '<a href="' + m.group(2) + '">' + m.group(1) + '</a>', E(s, quote=False))


def _paras(s):
    return [p.strip() for p in re.split(r'\n\s*\n', s) if p.strip()]


def check(p):
    """Fail the build early on a malformed page dict."""
    for k in REQUIRED:
        if not p.get(k):
            raise ValueError('answer page %r: missing %s' % (p.get('slug'), k))
    if not SLUG.match(p['slug']):
        raise ValueError('answer page: bad slug %r' % p['slug'])
    for i in p['passages']:
        for k in PASSAGE_KEYS:
            if not i.get(k):
                raise ValueError('answer page %s: passage missing %s' % (p['slug'], k))
        if not i['url'].startswith('/') or '#' in i['url']:
            raise ValueError('answer page %s: passage url must be a root path without #: %r' % (p['slug'], i['url']))
    for i in p['keep_reading']:
        if not i.get('label') or not i.get('url', '').startswith('/') or '#' in i['url']:
            raise ValueError('answer page %s: bad keep_reading entry %r' % (p['slug'], i))
    blob = ' '.join(str(v) for v in p.values())
    if '\u2014' in blob or '\u2013' in blob:
        raise ValueError('answer page %s: em-dash or en-dash' % p['slug'])


def render(p):
    """Guide HTML: H1 and lede, the direct answer first, the passage, context, keep reading, the edition note."""
    check(p)
    h = ['<div class="guide-page"><div class="page-head"><div class="eyebrow">Guides · ', E(p.get('eyebrow', 'Answers')), '</div>',
         '<h1>', E(p['question']), '</h1><p class="lede">', E(p['description']), '</p></div>',
         '<section class="guide-section"><p class="answer-summary">', _inline(p['answer']), '</p>',
         '<div class="work-excerpt"><h2>The passage</h2>']
    last = None
    for i in p['passages']:
        key = (i['work'], i['edition'], i['loc'], i['url'])
        if key != last:
            h.append('<p class="small"><cite>' + E(i['work']) + '</cite>, ' + E(i['loc']) + '. ' + E(i['edition'])
                     + '. <a href="' + E(i['url']) + '">Read ' + E(i['loc']) + ' in full</a>.</p>')
            last = key
        h.append('<blockquote>' + ''.join('<p>' + E(x, quote=False) + '</p>' for x in _paras(i['quote'].replace('\r', ''))) + '</blockquote>')
    h.append('</div><h2>In context</h2>' + ''.join('<p>' + _inline(c) + '</p>' for c in p['context']))
    h.append('<h2>Keep reading</h2><ul>' + ''.join('<li><a href="' + E(i['url']) + '">' + E(i['label']) + '</a></li>' for i in p['keep_reading']) + '</ul>')
    h.append('<p class="notice">' + E(p['edition_note']) + ' <a href="/credits/">Sources and credits</a> record each edition and its checksum.</p>')
    h.append('</section></div>')
    return ''.join(h)


def modules():
    """Every module under tools/answers (fathers, summa, councils, and any added later)."""
    import answers
    return [importlib.import_module('answers.' + m.name) for m in pkgutil.iter_modules(answers.__path__)]


def all_pages():
    out = []
    for m in modules():
        out.extend(getattr(m, 'PAGES_LIST', []))
    return out


def register(PAGES):
    """Add every answer page to guide_pages.PAGES (title, desc, html, Article JSON-LD)."""
    import guide_pages
    for p in all_pages():
        if p['slug'] in PAGES and not PAGES[p['slug']].get('answer'):
            raise ValueError('answer page slug already used by another guide: ' + p['slug'])
        PAGES[p['slug']] = {'title': p['title'], 'desc': p['description'], 'html': render(p), 'answer': True,
                            'jsonld': guide_pages._article_ld(p['slug'], p['title'], p['description'])}
    return PAGES
