#!/usr/bin/env python3
"""Draft a chapter map for a hosted text from its own heading blocks, check it, and say how far to trust it
(December 20, 2026; for the scan transcriptions that land from the home PC).

    python3 tools/auto_map.py <work-id> [--edition ID]          print the draft WORKS entry and its checks
    python3 tools/auto_map.py --unmapped                        one line per hosted edition that has no map yet
    python3 tools/auto_map.py --bench                           compare drafts with every hand-made map
    python3 tools/auto_map.py <work-id> --write "About line."   put the draft into the four files a mapped edition needs

It never writes the text and never invents a heading: every heading in a draft is a block of the file, quoted exactly.
tools/draft_text_map.py (November 15) looks for one fixed heading pattern; this tool looks at every short block that
could be a heading, sorts them into families by shape ("CHAPTER <numeral>", a bare numeral, "IV. TITLE", a line in
capitals, ...), and picks the family that divides the book best:

  * a numbered family is trusted when its numbers run 1, 2, 3 ... (a restart at 1 opens a new book: the heading printed
    above the restart, "BOOK II." or "PART THE SECOND", becomes a division and the label of that group of chapters);
  * a family without numbers (essay titles in capitals) is trusted when the book's own contents list names the same titles;
  * a copy of a heading inside a contents list (no text under it) is never taken for the heading;
  * title lines printed under a numbered heading join the heading, as the hand-made maps do;
  * PREFACE, INTRODUCTION, APPENDIX and the like get their own part when they carry text.

The draft is run through build_text_pages.items_for(), the check `npm run build` applies, and then through checks of its
own. Each finding is printed as a CHECK line: a gap in the numbering (often an OCR-damaged heading; the nearest candidate
blocks are quoted), a part far shorter or longer than its neighbours, a heading family that looks as good as the chosen
one. `confidence` is high only when the numbering is complete (or every part is named in the contents list) and no
check fired; anything else needs a reader's eye before it goes into tools/text_pages.py. Even then the draft is read
before it merges: against the 240 hand-made maps (--bench, December 20, 2026) 140 drafts divide the book exactly as the
person did, against 36 for the older tool, and of the 143 drafts marked high, 123 do.

--write saves the copying, not the reading: it adds the WORKS entry to tools/text_pages.py, the about line to PART_D in
tools/build_text_pages.py, the (work, edition) pair to tools/structure_text.py and the work id to tests/test_part_d.py.
It refuses a draft whose confidence is not high unless --force is given. Then run `python3 tools/structure_text.py` and
the publish routine as for a hand-made map. A fault in the text itself is
never fixed here or by hand: it goes back to the home PC (docs/HOSTED-EDITIONS.md).
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import functools  # noqa: E402
import build_text_pages as _BTP  # noqa: E402
_BTP.norm = functools.lru_cache(maxsize=None)(_BTP.norm)  # items_for() normalises every block once per part: cached, a long book drafts in seconds
from build_text_pages import items_for, norm, split_text, text_end  # noqa: E402
from draft_text_map import SMALL, slug, title_case  # noqa: E402

KEYWORDS = ('chapter|chap|book|part|discourse|lecture|sermon|letter|section|canto|act|meditation|question|poem|homily|'
            'treatise|conference|essay|story|day|tractate|instruction|dialogue|epistle|psalm|session|article|scene|volume')
ROMAN = r'[IVXLCDM]+'
UNITS = 'one two three four five six seven eight nine'.split()
TEENS = 'ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()
ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10,
       'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14, 'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17,
       'eighteenth': 18, 'nineteenth': 19, 'twentieth': 20, 'thirtieth': 30, 'fortieth': 40, 'fiftieth': 50, 'last': None}
EXTRAS = ('preface|introduction|introductory|introductory note|prologue|foreword|prefatory note|a prefatory note|advertisement|'
          'dedication|to the reader|conclusion|epilogue|appendix|appendices|notes|note|postscript|index|indexes|bibliography|'
          'glossary|translator\'s preface|author\'s preface|editor\'s preface|author\'s note|translator\'s note')
LISTY = re.compile(r'(?m)(\.\s?){3,}\s*\d+\s*$|\s\d{1,4}\s*$')  # a contents or index line: it ends in its page number
END_MARK = re.compile(r'\*\*\* ?END OF|^THE END\.?$|^FINIS\.?$', re.I)


def roman(s):
    vals = dict(I=1, V=5, X=10, L=50, C=100, D=500, M=1000)
    s = s.upper()
    if not s or not re.fullmatch(ROMAN, s):
        return None
    n = 0
    for a, b in zip(s, s[1:] + ' '):
        n += -vals[a] if b in vals and vals[b] > vals[a] else vals[a]
    return n


def number(tok):
    """The number a heading token stands for: arabic, roman, a number word or an ordinal ("Twenty-three", "THIRTEENTH")."""
    t = tok.strip('.,:;-—_ ').lower()
    if not t:
        return None
    if t.isdigit():
        return int(t)
    if t in ORD:
        return ORD[t]
    if t in UNITS:
        return UNITS.index(t) + 1
    if t in TEENS:
        return TEENS.index(t) + 10
    m = re.fullmatch(r'(%s)(?:[- ](\w+))?' % '|'.join(TENS), t)
    if m:
        u = m.group(2)
        n = (TENS.index(m.group(1)) + 2) * 10
        if not u:
            return n
        if u in UNITS:
            return n + UNITS.index(u) + 1
        if u in ORD and ORD[u] and ORD[u] < 10:
            return n + ORD[u]
        return None
    return roman(t) if re.fullmatch(ROMAN, t.upper()) and t.upper() == tok.strip('.,:;-—_ ').upper() and (len(t) > 1 or t in 'ivxlc') else None


def one(b):
    return ' '.join(b.replace('_', ' ').split())


def is_caps(s):
    letters = [c for c in s if c.isalpha()]
    return len(letters) >= 2 and sum(c.isupper() for c in letters) / len(letters) >= 0.9


def titleish(s):
    """A title line, not a sentence: short, no closing sentence stop unless in capitals, most words capitalised."""
    s = s.strip()
    if not s or len(s) > 220:
        return False
    if is_caps(s):
        return True
    if s.endswith((',', ';', ':', '--')):
        return False
    ws = [w for w in re.findall(r"[A-Za-z][\w'’]*", s) if w.lower() not in SMALL]
    return bool(ws) and (sum(w[0].isupper() for w in ws) / len(ws) >= 0.6 or (len(s.split()) <= 8 and s[0].isupper() and not s.endswith(('.', '!'))))


def shape(b):
    """(family, number, inline title) of a block that could be a heading, else None."""
    if len(b) > 260 or b.count('\n') > 4:
        return None
    s = one(b)
    m = re.fullmatch(r'((?:\d )?[A-Z][A-Za-z]+(?: [A-Za-z]+){0,3}) (\d{1,3})', s)
    if m and '\n' not in b.strip() and not re.match(r'(?i)^(%s)\b' % KEYWORDS, s):
        return ('name:' + m.group(1).lower(), int(m.group(2)), '')  # "Ruth 1", "1 Samuel 12": a name and a running number
    if not s or re.search(r'(\.\s?){3,}\s*\d+$|\s\d{1,4}$', s) and not re.match(r'(?i)^(%s)\b' % KEYWORDS, s):
        return None  # a contents line ending in its page number
    if s.startswith('[') and re.match(r'^\[(Page|Illustration|Footnote|Sidenote)', s):
        return None
    m = re.match(r'(?i)^(%s)\.?\s+([A-Za-z0-9-]{1,14})\s*([.:,—-]*)\s*(.*)$' % KEYWORDS, s)
    if m:
        kw, tok, sep, rest = m.group(1).lower(), m.group(2), m.group(3), m.group(4)
        n = number(tok)
        if n is None and tok.lower() in ('the',):  # "PART THE SECOND", "BOOK THE FIRST"
            m2 = re.match(r'^([A-Za-z-]+)\s*[.:,—-]*\s*(.*)$', rest)
            if m2 and number(m2.group(1)) is not None:
                n, rest = number(m2.group(1)), m2.group(2)
        if n is not None and len(s) <= 200:
            rest = re.sub(r'^[\d*†\[\]]{1,4}$', '', rest.strip())  # a footnote mark set against the numeral
            return ('kw:' + ('chapter' if kw == 'chap' else kw), n, rest)
        if len(s) <= 24 and not rest and re.fullmatch(r'[IVXLCDMivxlcdmTtJjyY1]{1,7}', tok) and (is_caps(s) or s[0].isupper()):  # "BOOK ly.", "DISCOURSE XTIII.": a numeral the OCR broke
            return ('kw:' + ('chapter' if kw == 'chap' else kw), None, '')
    m = re.match(r'(?i)^(%s)\s+(%s)\.?$' % ('|'.join(k for k in ORD if k != 'last'), KEYWORDS), s)  # "THE FIRST BOOK", "BOOK FIRST"
    if m:
        return ('kw:' + m.group(2).lower(), ORD[m.group(1).lower()], '')
    m = re.match(r'(?i)^the\s+(\w+)\s+(%s)\.?$' % KEYWORDS, s)
    if m and number(m.group(1)) is not None:
        return ('kw:' + m.group(2).lower(), number(m.group(1)), '')
    m = re.match(r'^(%s)\.?\s*(?:--|—|:)\s*(\S.*)$' % '|'.join(UNITS + TEENS + TENS), s, re.I)
    if m and len(s) <= 120:
        return ('word-title', number(m.group(1)), m.group(2))  # "ONE -- The Absence of Mr Glass"
    if re.fullmatch(ROMAN + r'\.?', s) and roman(s.rstrip('.')):
        return ('roman', roman(s.rstrip('.')), '')
    if re.fullmatch(r'\d{1,3}\.?', s):
        return ('arabic', int(s.rstrip('.')), '')
    m = re.match(r'^(%s)(\.|,|--|—| --)\s*(\S.*)$' % ROMAN, s)
    if m and roman(m.group(1)) and titleish(m.group(3)) and len(s) <= 160 and (is_caps(m.group(3)) or not (m.group(1) == 'I' and m.group(2) == ',')):
        return ('roman-title', roman(m.group(1)), m.group(3))
    m = re.match(r'^(%s)\n(.+)$' % ROMAN, b.strip(), re.S)
    if m and roman(m.group(1)) and titleish(one(m.group(2))):
        return ('roman-title', roman(m.group(1)), one(m.group(2)))
    m = re.match(r'^(\d{1,3})\.\s+(\S.*)$', s)
    if m and titleish(m.group(2)) and len(s) <= 120 and not s.endswith('.') or m and is_caps(m.group(2)) and len(s) <= 120:
        return ('arabic-title', int(m.group(1)), m.group(2))
    if len(s) <= 160 and is_caps(s):
        if re.fullmatch(r'(?i)(chap\w*|letter|no|page|contents|section|canon)?\.?,?\s*(page|pages)?\.?', s) or len(key(s)) < 3:
            return None  # the column heads of a contents list ("CHAPTER PAGE"), a stray mark
        return ('caps', None, s)
    if len(s) <= 90 and b.strip().startswith('_') and b.strip().endswith('_') and titleish(s):
        return ('italic', None, s)
    if len(s) <= 70 and '\n' not in b.strip() and titleish(s) and not s.endswith(('.', '!', '?', '"', '”')) and len(s.split()) <= 10:
        return ('title', None, s)
    return None


def words(b):
    return len(b.split())


def contents_titles(B, lo, hi):
    """Normalised lines of the book's contents list (page numbers and leaders dropped), if it prints one."""
    out = set()
    for i in range(lo, hi):
        if re.fullmatch(r'(?i)(table of )?contents\.?', one(B[i])):
            j, prose = i + 1, 0
            while j < hi and j < i + 400:
                b = B[j]
                lines = [x for x in b.split('\n') if x.strip()]
                if words(b) > 45 and not sum(1 for x in lines if LISTY.search(x)) * 2 >= len(lines):
                    prose += 1  # running text: the list is over (one stray paragraph, an argument under a title, is let through)
                    if prose >= 2:
                        break
                    j += 1
                    continue
                for line in b.split('\n'):
                    t = re.sub(r'[\s.·•_]*\b(\d{1,4}|[ivxlc]+)\s*$', '', line.strip())
                    t = re.sub(r'^(?:(?i:chapter|chap\.?|book|part)\s+)?(?:[IVXLC]+|\d+)[.:,—-]*\s+', '', t)
                    k = key(t)
                    if len(k) >= 4:
                        out.add(k)
                j += 1
            if len(out) >= 3:
                return out
    return out


def key(s):
    return re.sub(r'[^a-z0-9]+', ' ', one(s).lower()).strip()


class Draft:
    def __init__(self, work_id, edition=None, extras=False):
        self.extras, self.notes = extras, []
        lib = json.loads((ROOT / 'data/library.json').read_text())
        self.work = next(w for w in lib['works'] if w['id'] == work_id)
        self.ed = next(e for e in self.work['editions'] if e.get('text') and (edition in (None, e['id'])) and (edition or not e.get('retired')))
        self.B = split_text((ROOT / self.ed['text']).read_text(encoding='utf-8'))
        self.checks, self.misread, self._named = [], set(), {}
        self.spec = self.items = None
        self.family = None

    # --- candidates -------------------------------------------------------------------------------------------------
    def scan(self):
        B = self.B
        self.end = text_end(B)
        self.begin = next((i for i, b in enumerate(B) if re.search(r'\*\*\* ?START OF', b, re.I)), -1)
        self.cand = {}
        for i in range(self.begin + 1, self.end):
            sh = shape(B[i])
            if sh:
                self.cand[i] = sh
        self.toc = contents_titles(B, self.begin + 1, self.end)
        # a title in capitals set over several lines is one heading: its later lines are continuations, not headings
        self.cont = {}
        for i in sorted(self.cand):
            if self.cand[i][0] == 'caps' and i not in self.cont:
                j = i + 1
                while j in self.cand and self.cand[j][0] == 'caps' and j - i < 4 and words(B[j - 1]) <= 12 and key(self.cand[j][2]) not in EXTRAS_SET \
                        and key(self.cand[i][2]) not in EXTRAS_SET:
                    self.cont[j] = i; j += 1
        for j, i in self.cont.items():
            self.cand[j] = ('cont', None, self.cand[j][2])
        # words of running text under each candidate, up to the next candidate of a strong family
        idx = sorted(self.cand)
        self.under = {}
        for k, i in enumerate(idx):
            n, j = 0, i + 1
            while j < self.end and n < 400:
                if j in self.cand and self.cand[j][0] == self.cand[i][0] and self.cand[i][0] != 'cont':
                    break
                if j not in self.cand and not LISTY.search(B[j]):
                    n += words(B[j])
                j += 1
            self.under[i] = n

    def full(self, i):
        return ' '.join([self.cand[i][2]] + [self.cand[j][2] for j in sorted(self.cont) if self.cont[j] == i])

    def in_toc(self, i):
        """Is this heading named in the book's contents list? An OCR contents list is matched loosely: a line may run two titles together."""
        if i not in self._named:
            ks = {key(self.full(i)), key(self.cand[i][2])}
            hit = any(k in self.toc for k in ks)
            if not hit:
                import difflib
                for k in ks:
                    if len(k) >= 8 and (any(k in t for t in self.toc) or difflib.get_close_matches(k, self.toc, 1, 0.84)):
                        hit = True
            self._named[i] = hit
        return self._named[i]

    def members(self, fam):
        return [i for i in sorted(self.cand) if self.cand[i][0] == fam]

    def bodied(self, fam, least=40):
        """Members of a family that carry text: a copy in a contents list or a running head carries none."""
        return [i for i in self.members(fam) if self.under[i] >= least]

    # --- choosing ---------------------------------------------------------------------------------------------------
    def runs(self, ids):
        """Split numbered headings into runs that count upward; returns (runs, gaps) where a gap is (after block, missing number)."""
        runs, gaps, cur, last = [], [], [], None
        nums = [self.cand[i][1] for i in ids]
        for k in range(1, len(nums) - 1):  # a numeral the OCR misread ("XTIII", "IL") between two that agree: unreadable, not a new run
            a, b = nums[k - 1], nums[k + 1]
            if a is not None and b == a + 2 and nums[k] != a + 1:
                nums[k] = None
                self.misread.add(ids[k])
        for pos, (i, n) in enumerate(zip(ids, nums)):
            if n is not None and last is not None and n > last + 1 and (last + 1) in nums[pos + 1:pos + 4]:
                continue  # a stray higher number (a cross-reference set like a heading) just before the number that is due
            if n is None:  # a numeral the OCR broke: keep it in the run, it stands for the next number
                n = (last or 0) + 1
            if last is not None and n <= last and n <= 2:
                runs.append(cur); cur = []
                if n == 2:
                    gaps.append((i, 1))
            elif last is not None and n != last + 1:
                if n <= last:
                    continue  # a stray lower number inside a run (a cross-reference set like a heading): not part of the sequence
                gaps += [(i, m) for m in range(last + 1, n)][:6]
            elif last is None and n != 1:
                gaps += [(i, m) for m in range(1, n)][:6]
            cur.append(i); last = n
        if cur:
            runs.append(cur)
        # a run with almost no text under its headings beside a run with text is a contents list or a summary: not the chapters
        med = [statistics.median(self.under[i] for i in r) for r in runs]
        if runs and max(med) >= 150:
            drop = {i for r, m in zip(runs, med) if m < 60 for i in r}
            if drop:
                runs = [r for r, m in zip(runs, med) if m >= 60]
                gaps = [g for g in gaps if g[0] not in drop]
        return runs, gaps

    def labels(self, runs, fam):
        """The heading printed above each run of a numbering that restarts ("BOOK II."), as {first block of the run: label blocks}."""
        out, B = {}, self.B
        for r in runs:
            j, label = r[0] - 1, []
            while j > self.begin and r[0] - j <= 7:
                c = self.cand.get(j)
                if c and c[0] != fam and c[0].startswith(('kw:', 'caps', 'cont')) and words(B[j]) <= 20:
                    label.insert(0, j)
                elif not (c and c[0] in ('arabic', 'roman') or B[j].startswith('[') or words(B[j]) <= 3):
                    break  # running text: above it is the chapter before (a stray page number or a footnote is stepped over)
                j -= 1
            if label:
                out[r[0]] = label
        return out

    def score(self, fam):
        ids = self.bodied(fam)
        if not ids:
            return 0, ids
        ws = [self.under[i] for i in ids]
        full = sum(1 for w in ws if w >= 150)
        if fam.startswith(('kw:', 'roman', 'arabic', 'name:', 'word-title')):
            runs, gaps = self.runs(ids)
            if gaps:  # a missing number whose heading is there with almost no text under it (a chapter of a few lines): take it back
                have = {(self.cand[i][1], i) for i in self.members(fam) if i not in ids}
                back = [i for at, m in gaps for n, i in have if n == m and i < at and not any(i < k < at and self.cand[k][1] == m for k in ids)
                        and self.under[i] > 0]
                if back:
                    ids = sorted(set(ids) | set(back))
                    runs, gaps = self.runs(ids)
            kept = [i for r in runs for i in r]
            seq = len(kept) - 2 * len(gaps)
            lab = self.labels(runs, fam)  # a restart with no division above it is not a new book: sections inside a chapter, an appendix
            seq -= sum(len(r) for r in runs[1:] if r[0] not in lab) / 2
            weight = {'kw:chapter': 3.0, 'roman-title': 2.2, 'roman': 2.0, 'arabic-title': 1.6, 'arabic': 1.2}.get(fam, 2.5 if fam.startswith('kw:') else 1)
            if fam in ('kw:book', 'kw:part', 'kw:volume') and len(kept) <= 12:
                weight = 1.4  # usually the divisions above the chapters, not the chapters
            return weight * max(seq, 0) * (full / len(ids) if ids else 0) + (0.5 if len(kept) >= 2 else 0), kept
        named = [i for i in ids if self.in_toc(i)]
        if fam in ('caps', 'italic', 'title') and len(named) >= 2:
            return 1.8 * len(named) * (sum(1 for i in named if self.under[i] >= 150) / len(named)), named
        if fam == 'caps':
            big = [i for i in ids if self.under[i] >= 300 and words(self.B[i]) <= 14]
            return min(0.5 * len(big), 2.9), big  # never ahead of a numbered family that counts 1, 2, 3
        return 0, []

    def choose(self):
        fams = sorted({v[0] for v in self.cand.values()})
        scored = sorted(((self.score(f)[0], f) for f in fams), reverse=True)
        scored = [(s, f) for s, f in scored if s > 0]
        if not scored:
            return None
        self.family = scored[0][1]
        # a keyword family that counts 1, 2, 3 ("CHAPTER", "DISCOURSE", "LETTER") comes before bare numerals: those are its sections
        named = [(sc, f) for sc, f in scored if f.startswith(('kw:', 'name:')) and f not in DIVISIONS and len(self.score(f)[1]) >= 3]
        if named and not self.family.startswith(('kw:', 'name:')) and self.family not in ('caps', 'italic', 'title'):
            self.family = named[0][1]
        elif named and self.family in ('caps', 'italic', 'title'):
            # titles in capitals under complete, gapless chapters that span the book are the chapters' sections
            f = named[0][1]
            ids = self.score(f)[1]
            runs, gaps = self.runs(ids)
            if not gaps and len(runs) == 1 and (self.end - ids[0]) >= 0.7 * (self.end - self.begin) and \
                    sum(1 for i in self.score(self.family)[1] if ids[0] < i) >= 0.6 * len(self.score(self.family)[1]):
                self.family = f
        for _ in range(3):
            # a numbering that restarts close under each heading of another numbered family divides that family's parts
            runs, _ = self.runs(self.bodied(self.family)) if self.family.startswith(('kw:', 'roman', 'arabic', 'name:', 'word-title')) else ([], [])
            if len(runs) < 3:
                break
            up = None
            for sc, f in scored:
                if f == self.family or f in DIVISIONS or not f.startswith(('kw:', 'roman', 'arabic')):
                    continue
                heads = set(self.bodied(f, 0))
                if sum(1 for r in runs if any(k in heads for k in range(r[0] - 6, r[0]))) * 2 >= len(runs):
                    up = f
                    break
            if not up:
                break
            self.family = up
        return self.score(self.family)[1]

    # --- building ---------------------------------------------------------------------------------------------------
    def heading(self, i):
        """The heading blocks for candidate i: itself, plus the title lines printed under a bare numbered heading."""
        B, fam, n, title = self.B, *self.cand[i]
        hs = [i]
        if fam in ('caps', 'italic', 'title', 'roman-title', 'arabic-title') or title:
            if fam == 'caps':  # a title set over several lines in capitals
                hs += [j for j in sorted(self.cont) if self.cont[j] == i]
            return hs
        if fam.startswith('name:'):
            return hs
        j = i + 1
        while j < self.end and j - i <= 5:
            b = B[j]
            nxt = self.cand.get(j)
            if nxt and (nxt[0] == fam or nxt[0] in ('roman', 'arabic')):
                break  # the next heading, or a section numeral under this one
            capsline = len(one(b)) <= 420 and (is_caps(one(b)) or is_caps(re.sub(r'\([^)]*\)', '', one(b))) and words(b) <= 14)  # "... (continued)"
            if capsline and (j == hs[-1] + 1 and (j == i + 1 or is_caps(one(B[j - 1])) or not re.search(r'\w', B[j - 1]))):
                hs.append(j); j += 1
            elif not re.search(r'\w', b) and j == i + 1 and j + 1 < self.end and (is_caps(one(B[j + 1])) or self.plain_titles.get(fam)):
                hs.append(j); j += 1  # a rule printed between the heading and its title
            elif j == hs[-1] + 1 and len(hs) <= 2 and not any(re.search(r'[a-z]', B[h]) for h in hs[1:]) and self.plain_titles.get(fam) \
                    and self.title_like(j, strict=False) and not (nxt and nxt[0] not in ('title', 'italic')):
                hs.append(j)
                break
            else:
                break
        if len(hs) > 1 and hs[-1] + 1 >= self.end:
            hs = hs[:1]
        return hs

    def book_label(self, lab):
        """"Book II: The Origin of Divine Love" from the division blocks above a run (the numbered line, then its first title line)."""
        B = self.B
        k0 = next((k for k in lab if self.cand[k][0].startswith('kw:')), None)
        if k0 is None:
            return re.sub(r'\s*—\s*', ', ', title_case(' '.join(one(B[k]) for k in lab).strip(' .')))
        fam, n, inline = self.cand[k0]
        after = [k for k in range(k0 + 1, k0 + 3) if k < self.end and (k in lab or k in self.cand and self.cand[k][0] in ('caps', 'cont'))]
        title = inline or (one(B[after[0]]) if after and key(B[after[0]]) not in EXTRAS_SET else '')
        head = '%s %s' % (fam[3:].capitalize(), to_roman(n) if n else '?')
        return re.sub(r'\s*—\s*', ', ', head + (': ' + title_case(title.strip(' .')) if title else ''))

    def title_like(self, j, strict=True):
        """A title line in ordinary type under a bare heading: one short block, then a much longer paragraph."""
        B = self.B
        if not (j + 1 < self.end and words(B[j]) <= 45 and not re.match(r'^[a-z(\[\d]', one(B[j])) and not one(B[j]).endswith((',', ';'))):
            return False
        # then a much longer paragraph, or one that opens with a drop capital as the scans print it ("L OVE", "THE will")
        return not strict or words(B[j + 1]) >= max(40, 2 * words(B[j])) or bool(re.match(r'^["“‘\']?[A-Z] ?[A-Z]{1,}\b', one(B[j + 1])))

    def build(self):
        self.scan()
        B = self.B
        ids = self.choose()
        if not ids:
            return None
        fam = self.family
        bare = [i for i in ids if not self.cand[i][2] and i + 1 < self.end and not is_caps(one(B[i + 1]))]
        # such a title is taken only when the book sets one under most of its headings: otherwise it is a short first paragraph
        self.plain_titles = {fam: len(bare) >= 3 and sum(1 for i in bare if self.title_like(i + 1)) >= 0.7 * len(bare)}
        numbered = fam.startswith(('kw:', 'roman', 'arabic', 'name:', 'word-title'))
        runs, gaps = self.runs(ids) if numbered else ([ids], [])
        # divisions and book labels: the heading printed above each run of a numbering that restarts
        divisions, books_at = [], {}
        if numbered and len(runs) > 1:
            books_at = self.labels(runs, fam)
            for first_block, lab in books_at.items():  # only the blocks directly above the heading can be left out of the part before
                k = first_block - 1
                while k in lab:
                    divisions.append(B[k]); k -= 1
            if books_at and runs[0][0] not in books_at:
                # the first book's heading often stands before a preface or an argument, not right above its first chapter
                kinds = [self.cand[lab[0]][0] for lab in books_at.values()]
                kind = max(set(kinds), key=kinds.count)
                j = next((k for k in range(runs[0][0] - 1, max(self.begin, runs[0][0] - 60), -1) if k in self.cand and self.cand[k][0] == kind
                          and self.cand[k][1] in (1, None)), None)
                if j is not None:
                    books_at[runs[0][0]] = [j]
            if len(books_at) < len(runs) - 1 or len(books_at) == len(runs) - 1 and runs[0][0] in books_at:
                self.checks.append('the numbering restarts %d time(s) but a division heading was found above only %d of the %d runs: '
                                   'name the books by hand' % (len(runs) - 1, len(books_at), len(runs)))
        # front and back matter with text of its own
        first, last = ids[0], ids[-1]
        stops = set(ids) | {i for i in self.cand if key(self.cand[i][2]) in EXTRAS_SET}
        def text_under(i):
            n, j = 0, i + 1
            while j < self.end and j not in stops and n < 400:
                n += 0 if j in self.cand or LISTY.search(B[j]) else words(B[j]); j += 1
            return n
        extras = [i for i in sorted(self.cand) if self.cand[i][0] in ('caps', 'title', 'italic') and key(self.cand[i][2]) in EXTRAS_SET
                  and (i < first or i > last) and '\n' not in B[i].strip() and text_under(i) >= 150]
        seen = set()
        extras = [i for i in extras if not (key(B[i]) in seen or seen.add(key(B[i])))] if False else extras
        if not self.extras:
            for i in extras:
                self.notes.append('%r (block %d) carries text of its own: give it a part with --extras if the reader should have a page for it' % (one(B[i]), i))
            extras = []
        heads = sorted(set(ids) | set(extras))
        # a back-matter heading closes the last chapter; with none, the book runs to its end marker
        parts, used = [], set()
        for n, i in enumerate(heads, 1):
            hs = self.heading(i)
            if any(h in used for h in hs):
                hs = hs[:1]
            used.update(hs)
            f, num, title = self.cand[i]
            if len(hs) > 1:
                title = ' '.join(one(B[h]) for h in hs[1:]) if f not in ('caps',) else ' '.join(one(B[h]) for h in hs)
            label = ''
            if i in ids and numbered:
                k = num if num is not None else None
                label = (to_roman(k) if k and (f in ('roman', 'roman-title') or re.search(r'\b[IVXLC]+\b\.?$', one(B[i]).split(' ')[-1] if len(one(B[i]).split()) > 1 else '')) else str(k)) if k else '?'
            if not title:
                title = one(B[i])
            t = title_case(title.strip(' .:—-'))
            t = re.sub(r'\s*—\s*', ', ', t)  # no em dash in a map title
            text = tuple(B[h] for h in hs) if len(hs) > 1 else B[i]
            parts.append(dict(block=i, hs=hs, label=label or '', title=t, text=text))
        # start_after: the nearest block before the first heading that occurs once up to there
        j = heads[0] - 1
        while j > 0 and next(k for k, b in enumerate(B) if norm(b) == norm(B[j])) != j:
            j -= 1
        start_after = B[max(j, 0)]
        at = max(j, 0)
        stop = self.end
        out = []
        counts, slugs = {}, set()
        for n, p in enumerate(parts, 1):
            hs = p['text'] if isinstance(p['text'], tuple) else (p['text'],)
            hits = [k for k in range(at + 1, stop) if all(k + x < stop and norm(B[k + x]) == norm(h) for x, h in enumerate(hs))]
            head = {'text': p['text'], 'occurrence': hits.index(p['block']) + 1} if len(hits) > 1 else p['text']
            t = p['title']
            counts[t] = counts.get(t, 0) + 1
            bk = sum(1 for b in sorted(books_at) if b <= p['block']) if books_at else 0
            if bk:
                inbook = sum(1 for q in parts[:n] if sum(1 for b in sorted(books_at) if b <= q['block']) == bk)
                sl = slug(inbook % 100, 'b%d %s' % (bk, t))
            else:
                sl = slug(n % 100, t)
            while sl in slugs:
                sl = (sl[:57] + '-2') if not re.search(r'-\d$', sl) else sl[:-1] + str(int(sl[-1]) + 1)
            slugs.add(sl)
            out.append([sl, p['label'] or str(n), t, head, '', ''])
        # titles must be unique within a work: a repeated title carries its number
        for row in out:
            if counts[row[2]] > 1:
                row[2] = '%s (%s)' % (row[2], row[1])
        spec = dict(edition=self.ed['id'], kind='ch', start_after=start_after, parts=[tuple(r) for r in out])
        if divisions:
            spec['divisions'] = list(dict.fromkeys(divisions))
            spec['books'] = [(out[[p['block'] for p in parts].index(first_block)][0], self.book_label(lab)) for first_block, lab in sorted(books_at.items())]
        try:
            items = items_for(self.work['id'], spec, B)
        except AssertionError as ex:
            self.checks.append('the draft does not pass the builder: %s' % (ex.args[0],))
            return None
        for r, it in zip(out, items):
            r[4] = ' '.join(re.sub(r'\s+', ' ', B[it['start']]).split()[:9])
            r[5] = ' '.join(re.sub(r'\s+', ' ', B[it['end']]).split()[-6:])
        spec['parts'] = [tuple(r) for r in out]
        self.items = items_for(self.work['id'], spec, B)
        self.spec = spec
        self.review(parts, gaps, numbered, ids)
        return spec

    # --- checks -----------------------------------------------------------------------------------------------------
    def review(self, parts, gaps, numbered, ids):
        B, items = self.B, self.items
        for at, missing in gaps:
            near = [k for k in range(max(self.begin + 1, at - 400), at) if words(B[k]) <= 12 and k not in ids
                    and re.search(r'(?i)^(%s)\b' % KEYWORDS, one(B[k])) or k in self.cand and self.cand[k][0] == self.family and k not in ids and at - 400 <= k < at]
            self.checks.append('number %d is missing before block %d (%r)%s' % (missing, at, one(B[at])[:40],
                               '; nearby: ' + ', '.join('%d %r' % (k, one(B[k])[:40]) for k in near[-3:]) if near else ''))
        broken = [i for i in ids if numbered and (self.cand[i][1] is None or i in self.misread)]
        for i in broken:
            self.checks.append('the numeral in block %d is unreadable (%r): its number is taken from its place in the run' % (i, one(B[i])[:40]))
        ws = [it['words'] for it in items]
        med = statistics.median(ws)
        for p, it in zip(self.spec['parts'], items):
            if it['words'] < max(40, med / 25):
                self.checks.append('%s has only %d words (median %d): a stray or split heading?' % (p[0], it['words'], med))
            elif len(ws) >= 4 and it['words'] > 6 * med and it['words'] > 6000:
                self.checks.append('%s has %d words (median %d): a missed heading inside it?' % (p[0], it['words'], med))
        end_tail = sum(words(B[k]) for k in range(items[-1]['end'] + 1, self.end))
        covered = sum(ws) / max(1, sum(words(B[k]) for k in range(self.begin + 1, self.end)))
        if covered < 0.6:
            self.checks.append('the parts cover only %d%% of the text: front or back matter is large, or headings were missed' % round(covered * 100))
        last = self.spec['parts'][-1]
        if not numbered and not self.toc:
            self.checks.append('the headings carry no numbers and the book prints no contents list to confirm them')
        elif not numbered:
            entries = len([t for t in self.toc if len(t) >= 6 and not re.fullmatch(r'[ivxlc\d ]+|page|chapter|contents', t)])
            if len(items) < 0.6 * entries or len(items) < 3:
                self.checks.append('the contents list names about %d titles but only %d were found as headings in the text' % (entries, len(items)))
        self.named = sum(1 for p in parts if key(self.cand[p['block']][2] or one(' '.join(B[h] for h in p['hs'][1:]))) in self.toc)

    @property
    def confidence(self):
        if not self.spec:
            return 'none'
        return 'high' if not self.checks and len(self.items) >= 2 else 'review' if len(self.checks) <= 3 else 'low'

    def nouns(self):
        kw = self.family[3:] if self.family.startswith('kw:') else ''
        if kw in NOUNS:
            return kw.capitalize(), 'Homilies' if kw == 'homily' else kw.capitalize() + 's'
        return ('Chapter', 'Chapters') if self.family.startswith(('kw:', 'roman', 'arabic', 'name:', 'word-title')) else ('Part', 'Parts')

    def render(self, comments=True):
        spec = self.spec
        wid = self.work['id']
        noun, nouns = self.nouns()
        head = ' # auto_map draft, confidence %s, family %s%s' % (self.confidence, self.family, ''.join('\n # CHECK: ' + c for c in self.checks) + ''.join('\n # note: ' + c for c in self.notes))
        lines = ([head] if comments else []) + [
                 f" {wid!r}: dict(edition={spec['edition']!r}, kind='ch', noun={noun!r}, nouns={nouns!r},", f"  start_after={spec['start_after']!r},"]
        for k in ('divisions', 'books'):
            if spec.get(k):
                lines.append(f'  {k}={spec[k]!r},')
        lines.append('  parts=[')
        lines += [f'   {p!r},' for p in spec['parts']]
        lines.append('  ]),')
        return '\n'.join(lines)


EXTRAS_SET = {key(x) for x in EXTRAS.split('|')}
DIVISIONS = ('kw:book', 'kw:part', 'kw:volume')
NOUNS = ('book', 'part', 'letter', 'discourse', 'lecture', 'sermon', 'poem', 'meditation', 'canto', 'act', 'section', 'homily', 'conference', 'essay',
         'question', 'psalm', 'session', 'treatise', 'dialogue', 'epistle')


def to_roman(n):
    out = ''
    for v, s in ((1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v:
            out += s; n -= v
    return out


def draft(work_id, edition=None, extras=False):
    d = Draft(work_id, edition, extras)
    d.build()
    return d


def write(d, about, comment=None):
    """Put a draft into the four files a mapped edition needs. The files are edited as text, at the same anchors a person uses."""
    import datetime
    wid, ed = d.work['id'], d.spec['edition']
    comment = comment or 'auto_map draft (%s): %s (%s), %d parts.' % (datetime.date.today().strftime('%B %-d, %Y'), d.work['title'], ed, len(d.items))
    edits = [('tools/text_pages.py', None, ' # ' + comment + '\n' + d.render(comments=False) + '\n'),
             ('tools/build_text_pages.py', "    'mirror-of-perfection':{'about'", "    %r:{'about':%r},\n" % (wid, about)),
             ('tools/structure_text.py', "                  ('baring-gould-lives-january', 'pg-46947-r2')", "                  # %s\n                  (%r, %r),\n" % (comment, wid, ed))]
    texts = {}
    for path, anchor, new in edits:
        s = (ROOT / path).read_text(encoding='utf-8')
        if anchor is None:
            assert s.endswith('  ]),\n}\n') and (' %r: dict(' % wid) not in s, 'tools/text_pages.py: unexpected ending, or the work is mapped already'
            s = s[:-2] + new + '}\n'
        else:
            assert s.count(anchor) == 1, (path, 'anchor not found')
            s = s.replace(anchor, new + anchor)
        texts[path] = s
    path = 'tests/test_part_d.py'
    s = (ROOT / path).read_text(encoding='utf-8')
    m = list(re.finditer(r"'[a-z0-9-]+'\}\)", s))
    assert len(m) == 1, (path, 'the set of mapped works was not found')
    texts[path] = s[:m[0].end() - 2] + ', %r' % wid + s[m[0].end() - 2:]
    for path, s in texts.items():  # nothing is written unless every anchor was found
        (ROOT / path).write_text(s, encoding='utf-8')
    return sorted(texts)


def unmapped():
    import text_pages as TP
    lib = json.loads((ROOT / 'data/library.json').read_text())
    done = {v['edition'] for v in TP.WORKS.values()}
    return [(w['id'], e['id']) for w in lib['works'] for e in w['editions'] if e.get('text') and not e.get('retired') and e['id'] not in done
            and w['id'] not in TP.WORKS]


def bench(verbose=False):
    """Drafts against the hand-made maps: does each draft begin its parts where the map a person made begins them?
    A hand-made map sometimes gives the preface or the appendix a part and sometimes leaves it in the reader, so a draft
    counts as the same when it matches with or without --extras."""
    import text_pages as TP
    lib = json.loads((ROOT / 'data/library.json').read_text())
    eds = {e['id']: e for w in lib['works'] for e in w['editions']}
    rows = {}
    for wid, spec in TP.WORKS.items():
        B = split_text((ROOT / eds[spec['edition']]['text']).read_text(encoding='utf-8'))
        truth = {x['start'] for x in items_for(wid, spec, B)}  # where each part's text begins
        row = None
        for extras in (False, True):
            try:
                d = draft(wid, spec['edition'], extras)
                got = {x['start'] for x in d.items} if d.items else set()
                conf = d.confidence
            except Exception as ex:  # a draft that cannot be made is a miss, never a crash of the bench
                got, conf = set(), 'error: %s' % type(ex).__name__
            new = dict(edition=spec['edition'], map=len(truth), same=len(truth & got), extra=len(got - truth), missed=len(truth - got), confidence=conf)
            if row is None or got == truth:
                row = new
            if got == truth:
                break
        rows[wid] = row
        if verbose and (row['extra'] or row['missed']):
            print(wid, row)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('work', nargs='?')
    ap.add_argument('--edition')
    ap.add_argument('--extras', action='store_true', help='give PREFACE, INTRODUCTION, APPENDIX and the like a part each')
    ap.add_argument('--unmapped', action='store_true')
    ap.add_argument('--bench', action='store_true')
    ap.add_argument('--write', metavar='ABOUT', help='add the draft to the map files, with this about line for the title page')
    ap.add_argument('--force', action='store_true', help='with --write: accept a draft whose confidence is not high (you have read it)')
    ap.add_argument('-v', '--verbose', action='store_true')
    a = ap.parse_args()
    if a.bench:
        rows = bench(a.verbose)
        exact = [k for k, v in rows.items() if not v['extra'] and not v['missed']]
        high = [k for k, v in rows.items() if v['confidence'] == 'high']
        print('%d hand-made maps; draft identical for %d; confidence high for %d, of which identical %d'
              % (len(rows), len(exact), len(high), len(set(high) & set(exact))))
        return 0
    if a.unmapped:
        for wid, ed in unmapped():
            d = draft(wid, ed)
            print('%s %s: %s' % (wid, ed, '%d parts, confidence %s, %d checks' % (len(d.items), d.confidence, len(d.checks)) if d.spec else 'no draft'))
        return 0
    if not a.work:
        ap.error('give a work id, --unmapped or --bench')
    d = draft(a.work, a.edition, a.extras)
    if not d.spec:
        print('%s: no draft. %s' % (a.work, ' '.join(d.checks) or 'No family of headings divides this text; map it by hand.'), file=sys.stderr)
        return 2
    if a.write:
        if d.confidence != 'high' and not a.force:
            print(d.render()); print('%s: confidence is %s; read the CHECK lines, then --force if the draft is right.' % (a.work, d.confidence), file=sys.stderr)
            return 3
        print('wrote ' + ', '.join(write(d, a.write)) + '; now run python3 tools/structure_text.py and the publish routine')
        return 0
    print(d.render())
    for p, it in zip(d.spec['parts'], d.items):
        print('# %s: blocks %d-%d, %s words' % (p[0], it['start'], it['end'], format(it['words'], ',')), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
