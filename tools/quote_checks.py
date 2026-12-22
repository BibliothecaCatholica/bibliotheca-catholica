#!/usr/bin/env python3
"""Famous sayings, checked against the hosted texts (/quotes/ and /quotes/<id>/).

The source is data/quote-checks.json: the saying as people share it, who it is credited to, optional `hosted` wordings that
must be found word for word in a hosted edition, and `history`, the origin note from our published quote audits. The
verdict on a page is never typed: build_static.py calls compute() against the text-search index (data/search/, built just
before it), so a page says "found", "close", or "not found" from what the hosted texts contain on the day of the build.

  found              the saying itself is in a hosted edition, word for word (case, accents, punctuation ignored)
  found-translation  not as shared, but a hosted wording of it is (listed in `hosted`; the build fails if one is not found)
  close              most of its words occur in order in one hosted paragraph, but not as an exact run
  none               nothing close: "Not found in the books we host"

The wording never says "fake" or "genuine". `history` may say where a saying came from, only as far as our audits do.
Mirror of the matching in scripts/quote-finder.js; tests/test_quote_checks.py pins the verdicts.

    python3 tools/quote_checks.py            print every verdict
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_text_search as B  # noqa: E402

DATA = ROOT / 'data/quote-checks.json'
MAXLOOK = 10
CLOSE_MIN = 0.6
CONTENT_MIN = 0.7   # and the same share of its uncommon words, in order, so a run of common words is not a match
SIZE = 35   # paragraphs per reader section (SIZE in scripts/text-search.js)


def load():
    return json.loads(DATA.read_text(encoding='utf-8'))


class Index:
    """The built text-search index, read from disk."""
    def __init__(self, out=None):
        self.root = Path(out) if out else B.OUT
        self.man = json.loads((self.root / 'manifest.json').read_text(encoding='utf-8'))
        self.stop = set(self.man['stop'])
        self._shards, self._books, self._heads = {}, {}, {}

    def postings(self, w):
        n = B.fnv1a(w) % self.man['shards']
        if n not in self._shards:
            self._shards[n] = json.loads((self.root / 't' / ('%03d.json' % n)).read_text(encoding='utf-8'))
        out = {}
        for part in filter(None, self._shards[n].get(w, '').split(';')):
            k, bl = part.split(':')
            out[int(k, 36)] = B.unb36(bl)
        return out

    def book(self, k):
        if k not in self._books:
            self._books[k] = B.split_blocks((ROOT / self.man['eds'][k]['x'].lstrip('/')).read_bytes())
        return self._books[k]

    def heads(self, k):
        if k not in self._heads:
            p = self.root / 'h' / (self.man['eds'][k]['e'] + '.json')
            self._heads[k] = json.loads(p.read_text(encoding='utf-8')) if p.exists() else []
        return self._heads[k]

    def candidates(self, ws):
        look = list(dict.fromkeys(w for w in ws if w not in self.stop))
        if len(look) > MAXLOOK:
            look = sorted(look, key=lambda w: (-len(w), w))[:MAXLOOK]
        count = {}
        for w in look:
            for k, bl in self.postings(w).items():
                for b in bl:
                    count[(k, b)] = count.get((k, b), 0) + 1
        return count, len(look)


def find_run(para, ws):
    for i in range(len(para) - len(ws) + 1):
        if para[i:i + len(ws)] == ws:
            return i
    return -1


def lcs_len(ws, para):
    prev = [0] * (len(para) + 1)
    for x in ws:
        cur = [0]
        for j, y in enumerate(para, 1):
            cur.append(prev[j - 1] + 1 if x == y else max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]


def best_lcs(ws, pw):
    """Longest common subsequence of ws and a window of the paragraph no longer than twice ws (plus a little), so words
    scattered over a long paragraph are not a match. Mirror: bestLcs() in scripts/quote-finder.js."""
    w = 2 * len(ws) + 4
    if len(pw) <= w:
        return lcs_len(ws, pw)
    step = max(1, len(ws) // 2)
    return max(lcs_len(ws, pw[i:i + w]) for i in range(0, len(pw) - w + step, step))


def all_words(s):
    """Every word, one-letter words included: the index leaves those out, a match must not. Mirror: W() in scripts/quote-finder.js."""
    return B.WORD.findall(B.norm(s))


def search(ix, q, want_close=True, limit=3, work=None):
    """-> ('exact'|'close'|None, [(edition index, block, score)]). Exact needs the words in one run in one paragraph."""
    ws = all_words(q)
    count, n = ix.candidates([w for w in ws if len(w) > 1])
    if not n or len(ws) < 4:
        return None, []
    exact, close = [], []
    for (k, b), c in sorted(count.items(), key=lambda kv: (-kv[1], kv[0])):
        if c == n:
            pw = all_words(ix.book(k)[b])
            if len(ws) >= 3 and find_run(pw, ws) >= 0:
                exact.append((k, b, 1.0))
    if exact:
        exact.sort(key=lambda x: (ix.man['eds'][x[0]]['w'] != work, x[0], x[1]))
        return 'exact', exact[:limit]
    if want_close:
        need = max(2, -(-int(CLOSE_MIN * n * 10) // 10))
        for (k, b), c in sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))[:80]:
            if c < need:
                continue
            pw = all_words(ix.book(k)[b])
            s = best_lcs(ws, pw) / len(ws)
            cw = [w for w in ws if w not in ix.stop]
            cs = best_lcs(cw, [w for w in pw if w not in ix.stop]) / len(cw) if cw else 0
            if s >= CLOSE_MIN and cs >= CONTENT_MIN and len(cw) >= 3:
                close.append((k, b, s))
        close.sort(key=lambda x: (-x[2], x[0], x[1]))
        if close:
            return 'close', close[:limit]
    return None, []


def href(ix, k, b):
    ed = ix.man['eds'][k]
    head = None
    for h in ix.heads(k):
        if h[0] <= b:
            head = h
    if head and len(head) > 3 and head[2] and b <= head[3]:
        return '/' + head[2] + '#reading-p-' + str(b), head[1]
    return '/#/read/%s/%s/%d/%d' % (ed['w'], ed['e'], b // SIZE, b), (head[1] if head else '')


def hit(ix, k, b, score):
    ed = ix.man['eds'][k]
    link, part = href(ix, k, b)
    return {'edition': ed['e'], 'work': ed['w'], 'title': ed['t'], 'author': ed['a'], 'credit': ed.get('c') or ed.get('l', ''),
            'block': b, 'text': ix.book(k)[b], 'href': link, 'part': part, 'score': round(score, 3)}


def compute(item, ix):
    """The verdict for one item: {'status', 'hits', 'hosted': [hit per `hosted` wording]}."""
    kind, got = search(ix, item['saying'], work=item.get('work'))
    if kind == 'exact' and item.get('work'):
        got = [g for g in got if ix.man['eds'][g[0]]['w'] == item['work']]   # a quotation inside another author's book is not the credited work
        kind = 'exact' if got else None
    if kind == 'exact':
        return {'status': 'found', 'hits': [hit(ix, *g) for g in got], 'hosted': []}
    hosted, lines = [], []
    for line in item.get('hosted', []):
        k2, g2 = search(ix, line, want_close=False, limit=20, work=item.get('work'))
        if k2 != 'exact':
            raise SystemExit('quote-checks: hosted wording of %s is not in the hosted texts: %r' % (item['id'], line))
        if item.get('work'):
            g2 = [g for g in g2 if ix.man['eds'][g[0]]['w'] == item['work']]
            if not g2:
                raise SystemExit('quote-checks: hosted wording of %s is not in its credited work %s: %r' % (item['id'], item['work'], line))
        hosted += [hit(ix, *g) for g in g2]
        lines += [line] * len(g2)
    if hosted:
        return {'status': 'found-translation', 'hits': [], 'hosted': hosted, 'lines': lines}
    return {'status': 'none', 'hits': [], 'hosted': []}   # a near passage is not shown on a verdict page: three verdicts only


def compute_all(ix=None):
    ix = ix or Index()
    data = load()
    return data, [(it, compute(it, ix)) for it in data['items']], len(ix.man['eds'])


# ---- pages ----------------------------------------------------------------------------------------------------------
E = html.escape
SITE = 'https://bibliothecacatholica.com'
LABEL = {'found': 'Found in our books, word for word', 'found-translation': 'Found in our books, in different wording',
         'none': 'Not found in the books we host'}
MARK = {'found': '\u2713', 'found-translation': '\u2248', 'none': '\u25cb'}   # check, approximately equal, empty circle: the shape says it too


def marked(text, ws, ctx_before=260, ctx_after=700):
    """The paragraph, cut around the first run of words `ws` (as all_words() splits them), with that run in <mark>. Without a
    run (a close match) it opens the paragraph."""
    t = ' '.join(text.split())
    toks = [(m.start(), m.end(), w) for m in B.WORD.finditer(t) for w in all_words(m.group(0))]
    words_ = [x[2] for x in toks]
    at = find_run(words_, ws) if ws else -1
    if at < 0:
        return E(t if len(t) <= 600 else t[:600].rsplit(' ', 1)[0] + '\u2026')
    a, b = toks[at][0], toks[at + len(ws) - 1][1]
    lo, hi = max(0, a - ctx_before), min(len(t), b + ctx_after)
    if lo > 0:
        sp = t.find(' ', lo)
        lo = sp + 1 if 0 <= sp < a else lo
    if hi < len(t):
        sp = t.rfind(' ', 0, hi)
        hi = sp if sp > b else hi
    return ('\u2026' if lo > 0 else '') + E(t[lo:a]) + '<mark>' + E(t[a:b]) + '</mark>' + E(t[b:hi]) + ('\u2026' if hi < len(t) else '')


def passage(h, ws=None):
    return ('<blockquote class="qf-passage">' + marked(h['text'], ws) + '</blockquote>'
            '<p class="qf-where"><a href="' + E(h['href']) + '">' + E(h['title']) + '</a> by ' + E(h['author'])
            + (' \u00b7 ' + E(h['part']) if h['part'] else '') + '</p>'
            '<p class="qf-ed small">' + E(h['credit']) + '</p>'
            '<p class="qf-acts"><a class="btn ghost" href="' + E(h['href']) + '">Read it in the book</a>'
            ' <a class="btn ghost" href="/work/' + E(h['work']) + '/">About this book</a></p>')


def verdict_text(status):
    return {
        'found': 'The words are in a book hosted here, word for word.',
        'found-translation': 'The saying as shared is not word for word in the books we host, but the same thought is, in different words. Compare the two.',
        'none': 'Nothing close to it is in the books we host. This shows only what these texts contain.',
    }[status]


def description(item, status):
    """A unique meta description of 120 to 160 characters (tests/test_seo.py)."""
    tail = ' ' + verdict_text(status).split('. ')[0].rstrip('.') + '.'
    pad = ' Checked against the hosted texts.'
    head = '\u201c%s\u201d credited to %s.'
    for n in (200, 90, 70, 55, 40, 30):
        q = item['saying'] if len(item['saying']) <= n else item['saying'][:n].rsplit(' ', 1)[0].rstrip(' ,.;') + '\u2026'
        d = head % (q, item['name']) + tail
        if len(d) < 120:
            d += pad
        if 120 <= len(d) <= 160:
            return d
    return (head % (item['saying'][:30], item['name']) + tail + pad)[:160]


def quote_page(item, res, n_ed, audit_title=None):
    """The body of /quotes/<id>/."""
    st = res['status']
    who = ('<a href="/author/' + E(item['author']) + '/">' + E(item['name']) + '</a>') if item.get('author') else E(item['name'])
    h = '<div class="page-head"><div class="eyebrow">Quotations checked</div><h1>\u201c' + E(item['saying']) + '\u201d</h1>'
    h += '<p class="lede">Credited to ' + who + '.</p></div>'
    lead = st == 'none' and item.get('lead')   # a sourced origin leads; "not found in the books we host" is then the detail
    h += '<section class="qc-verdict">'
    if lead:
        h += '<p class="qc-lead">' + E(item['lead']) + '</p>'
    h += ('<p class="qf-line"><span class="qf-tag qf-tag-' + ('exact' if st.startswith('found') else 'close') + '">'
          '<span class="qc-mark" aria-hidden="true">' + MARK[st] + '</span> ' + E(LABEL[st]) + '</span></p>')
    h += '<p>' + E(verdict_text(st)) + '</p>'
    if st == 'none' and item.get('history') and not lead:   # a note with no sourced origin comes under the verdict
        h += '<p class="qc-origin">' + E(item['history']) + '</p>'
    if st == 'none' and item.get('audit'):
        h += '<p class="small"><a href="/guides/' + E(item['audit']) + '/">Read the full audit of ' + E(item['name']) + ' quotations</a></p>'
    for x in res['hits']:
        h += '<div class="qf-hit">' + passage(x, all_words(item['saying']) if st == 'found' else None) + '</div>'
    for x, line in zip(res['hosted'], res.get('lines', [])):
        h += '<div class="qf-hit">' + passage(x, all_words(line)) + '</div>'
    h += '<p class="small">This checks the ' + str(n_ed) + ' editions hosted here and nothing else. It shows what these texts contain; it does not by itself show who first said a line.</p></section>'
    if item.get('history') and (st != 'none' or lead):
        h += '<section><h2>What we know about it</h2><p>' + E(item['history']) + '</p>'
        if item.get('audit'):
            h += '<p><a href="/guides/' + E(item['audit']) + '/">Read the full audit of ' + E(item['name']) + ' quotations</a></p>'
        h += '</section>'
    h += ('<p class="qc-try"><a class="btn ghost" href="/quote-finder/?q=' + E(item['saying'].replace(' ', '%20'), quote=True)
          + '">Check this line in the quote finder</a></p>')
    return h


def index_page(items_res, n_ed):
    """The body of /quotes/: sayings grouped by the person they are credited to."""
    h = ('<div class="page-head"><div class="eyebrow">Search the reading room</div><h1>Quotations checked</h1>'
         '<p class="lede">Well-known sayings, checked against the ' + str(n_ed) + ' editions hosted here. Each page says whether the words are in our books, '
         'with a link to the exact passage. \u201cNot found\u201d means only that: not found in the books we host.</p></div>')
    by = {}
    for it, res in items_res:
        by.setdefault((it['author'], it['name']), []).append((it, res))
    for (aid, name), rows in by.items():
        h += '<section><h2>' + (('<a href="/author/' + E(aid) + '/">' + E(name) + '</a>') if aid else E(name)) + '</h2><ul class="qc-list">'
        for it, res in rows:
            h += ('<li><a href="/quotes/' + E(it['id']) + '/">\u201c' + E(it['saying']) + '\u201d</a> '
                  '<span class="small qc-status"><span aria-hidden="true">' + MARK[res['status']] + '</span> ' + E(LABEL[res['status']]) + '</span></li>')
        h += '</ul></section>'
    h += '<p>Have a line of your own? <a href="/quote-finder/">Use the quote finder</a>.</p>'
    return h


if __name__ == '__main__':
    data, rows, n = compute_all()
    for it, res in rows:
        top = (res['hits'] or res['hosted'] or [None])[0]
        print('%-34s %-18s %s' % (it['id'], res['status'], (top['edition'] + ':' + str(top['block'])) if top else ''))
