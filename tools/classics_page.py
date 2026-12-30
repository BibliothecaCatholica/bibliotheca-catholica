"""HTML for /classics/, "The classics the Church read". One source for the app (SITE_COPY.classics in data/site-copy.js,
written by tools/build_static.py) and the static page. The shelf is data/classics-shelf.json; tests/test_classics.py checks
that every quotation stands word for word in a hosted text. No em-dashes or en-dashes in our own copy (AGENTS.md rule 5)."""
from html import escape
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def E(s):return escape(str(s),quote=True)
TITLE='The classics the Church read'
EYEBROW='Bibliotheca Catholica'
LEDE='The pagan writers that Augustine, Aquinas, Dante, and Newman learned from, quoted, and answered. They are here so you can read what they read.'
INTRO=('Each quotation is taken word for word from a book we host, and links to the page where it stands. '
       'These are not Catholic books. They are what the Church\u2019s writers had on their desks.')
DESC='The pagan writers Augustine, Aquinas, Dante, and Newman learned from, with a quotation from a hosted book for each, and where to read them.'
def load():return json.loads((ROOT/'data/classics-shelf.json').read_text())['authors']
def _quote(q):
    lines='<br>'.join(E(x) for x in q['text'].split('\n'))
    return ('<figure class="cl-quote"><blockquote>\u201c'+lines+'\u201d</blockquote><figcaption><a href="'+E(q['url'])+'">'+E(q['cite'])+'</a></figcaption></figure>')
def _status(a):
    r=a.get('readHere')
    if r:return '<div class="cl-state">Read here: <a href="'+E(r['url'])+'">'+E(r['label'])+'</a></div>'
    return ''  # no "Coming soon" lines (Dec 30, 2026): an author without a hosted book shows quotations only
def row(a):
    return ('<li class="cl-row" id="'+E(a['id'])+'"><div class="cl-who"><h3 class="cl-name">'+E(a['name'])+'</h3><div class="cl-dates">'+E(a['dates'])+'</div></div>'
            '<div class="cl-qs">'+''.join(_quote(q) for q in a['quotes'])+'</div>'
            '<div class="cl-meta"><div class="cl-used"><span>Used by</span> '+' \u00b7 '.join(E(x) for x in a['usedBy'])+'</div>'
            '<div class="cl-works">'+E(a['works'])+'</div>'+_status(a)+'</div></li>')
def head():
    return '<div class="page-head"><div class="eyebrow">'+EYEBROW+'</div><h1>'+E(TITLE)+'</h1><p class="lede">'+E(LEDE)+'</p></div>'
def shelf():
    return '<div class="cl"><h2>The shelf</h2><p class="cl-intro">'+E(INTRO)+'</p><ul>'+''.join(row(a) for a in load())+'</ul></div>'
