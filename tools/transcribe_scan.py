#!/usr/bin/env python3
"""Transcribe a single-scan public-domain book from Internet Archive positional OCR (network; not part of `npm run build`).

The general form of tools/transcribe_supplement.py (owner prompt, November 15, 2026: "turn its method into a general,
tested tool for a single-scan book"). It does the same things and nothing more:
  * keeps each page's lines in reading order and drops the running head and the page number;
  * splits paragraphs where the scan starts one (an indented first line after a line that ends a sentence, or the OCR's
    own paragraph break), and rejoins paragraphs broken by a page turn;
  * rejoins words hyphenated at line ends when the joined word is a known word, and keeps the hyphen otherwise;
  * fixes a short, fixed list of OCR confusions only when exactly one repair is a known word and the OCR form is not, and
    records every change;
  * flags (never rewrites) any paragraph that still has a word it could not read; it never supplies a missing word;
  * with the spec key `rejoinVerified` a word in `verifiedWords` also counts as known when a hyphen at a line end is resolved ("Clo-" / "dia" joins to Clodia); off by default so no pinned text changes;
  * counts a word in the spec's `verifiedWords` as read: a name or foreign word a person checked against the page image
    of the same scan (listed in the provenance record; November 20, 2026);
  * applies the spec's `handFixes`, if any, before all of the above: each is {leaf, page, ocr, reading}, a misread checked
    by a person against the page image of the same scan (never another edition). `ocr` must be one whole OCR line of
    that leaf or occur exactly once in its lines and is replaced by `reading` (an empty reading drops a whole line of OCR noise). Every fix is
    copied to the provenance record (owner decision, November 17, 2026). A fix with `"heading": true` marks a heading set apart on
    the page (a chapter title in mixed case): in prose it is its own paragraph, never run into the text before or after it.
Known words are those of the library's own hosted texts (data/texts/), so the vocabulary is period English.

Read-gate process (owner approval, November 22, 2026; docs/PROJECT-RULES.md rule 1, "Read gate"):
  * `secondOcr` {engine: "tesseract", langs: "eng+lat+ita", scale: 1}: each leaf's page image is re-read with Tesseract
    and, line by line, its reading replaces the archive.org line only when it has strictly fewer unread words and about
    the same number of words (choose_lines()); archive.org's OCR stays the default and the fallback;
  * `foreignWords` {lat|ita|fra|deu|grc-translit: {forms, checked | allChecked + wrong}}: a language's unread forms count
    as read when the reproducible random sample (foreign_sample(): at least 10% of the forms and at least 30) was
    checked against the page images and every sampled form was right; otherwise every form is checked by hand;
  * Greek and Hebrew script words are counted too (December 11, 2026): read only if checked on the image (verifiedWords, a hand
    fix's reading, foreignWords `grc`/`heb`) or known to the proofread hosted texts; per-script rates are saved in readGate.scripts;
  * `disclosedUncertain` [{word, leaf, footnote, readings}] (owner approval, December 16, 2026): an unread word counts as read only
    if the hosted text prints an editor's footnote right after it that says the scan is uncertain and quotes the differing
    local-model readings exactly (disclosed_notes()); a word whose footnote is missing or does not match stays unread;
  * `language` ("fr", or a list such as ["fr", "la"]; codes en la fr de it es pt; December 27, 2026): the languages the book's words may be
    in. The first is the book's own, read wherever no other language wins; English is not a candidate unless listed, so a French
    book's "or", "an" or "son" no longer tag a passage English and hide it from the language word lists. Without the key an edition
    whose id ends in `-ne` takes the languages of its `secondOcr.langs`; any other edition is guessed as before. The same languages let
    choose_lines() count a word of their lists (and Hunspell) as read when it compares the archive, Tesseract and OCR-2 lines. The
    record keeps `readGate.language` {allowed, source};
  * early-modern printing (the spec `year` before 1800, or `orthography: true`; `orthography: false` turns it off; December 27, 2026):
    LOOKUP ONLY, the text keeps what the page prints. A long s (U+017F) always looks up as s ("thoſe" is read). In these editions f for s
    is also an OCR confusion (one f, or every f, as s: "fome" is "some", "effe" is "esse"; preferred over other confusions, so "felf" is
    "self", and never applied to a known word, so "fame" stays), every such repair is recorded in the corrections, and of two lines with the same
    number of unread words the one needing fewer repairs is chosen ("thoſe" over "thofe"); in French, Italian, Spanish and Latin lookups
    u/v and i/j positional variants count ("vn", "auec", "ie", "d'vn"). Latin lookups also look through Neo-Latin accents (quàm, verò),
    æ/œ, ij and the enclitics -que, -ve, -ne (a stem of 3 letters or more that the list has). Hunspell Latin is read from
    `la/la`, `la_LA/la_LA` or `la_LA/la` under --hunspell if present. The record keeps `readGate.orthography` and the count of tokens with a long s;
  * `--unlimited-dirty-only` (with --unlimited-ocr; off by default): after the second OCR a leaf whose chosen lines have no unread word
    and at least 60% of the median words of the non-empty leaves (and every blankLeaves leaf) is not sent to Unlimited-OCR-2; its own word
    count stands in for OCR-2's in completeness(). The record keeps `thirdOcr.pagesSentToOcr2`, `pagesSkippedClean`, `pagesSkippedBlank`. The
    graphics card then waits for the second OCR (no read-ahead). Ignored with keepOcr2Only. A leaf that lost a block but kept normal density
    is not caught by this rule, so use it on clean books;
  * `omitted` [{what, leaves, pages}]: an index, bibliography, or long appendix after the body may be left out, with a
    sentence in the text's header pointing to the full scan; body text, footnotes, and front matter never are;
  * `blankLeaves` [leaf, ...]: leaves checked on the page image to carry no print (show-through from the facing page, a
    tissue guard), whose OCR is only noise; they are read as empty and listed in the record. A leaf with any print is
    never listed;
  * every score is saved with its method (readGate in the source record: engine, leaves scored, omissions, line
    choices, hand fixes, verified words, foreign samples), and `--measure DIR` scores a book without hosting it and
    writes DIR/<edition>.json with the method and every unread form; `--sample` prints the samples to check.

    python3 tools/transcribe_scan.py SPEC.json [--cache DIR] [--measure DIR | --sample]

SPEC is a list of {edition, ia, title, sourceTitle, author, year, firstPublished, firstLeaf, lastLeaf, note?, startsWith?,
endsWith?, layout?, verseLeaves?, publisher?, keepOcr2Only?,
dropScanStamps?} (dropScanStamps, off by default: "Digitized by Google" and its misreadings are removed, never other words;
keepOcr2Only, off by default and used only with
--unlimited-ocr: where the archive.org OCR skipped text, OCR-2's whole block for that part of the page replaces its
lines, in page order, and is scored like any other line) (startsWith/endsWith cut one article from shared pages: see bounded(); layout 'verse'
keeps printed line and stanza breaks and does not rejoin words across line ends; verseLeaves [[first, last], ...] does that
only on those leaves, so a book of poems with a prose introduction and notes keeps its rejoins there; publisher and year override a
mislabeled Internet Archive catalog entry when the printed title page is recorded in note); leaves
are 0-based page indexes of the djvu.xml, chosen by looking at the scan (front matter in, library stamps and
publisher's advertisements out). Output per entry: data/texts/<edition>.txt and data/sources/<edition>.json
(kind `ocr-transcription`, validated by tools/build_library.py and tests/test_transcribed_scans.py).
"""
import argparse, collections, difflib, glob, hashlib, html, http.client, json, math, os, random, re, statistics, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from rights_rule import nonrenewal_problems, pd_by_date  # noqa: E402
import read_languages  # noqa: E402

UA = {'User-Agent': 'BibliothecaCatholica-catalog/1.0 (+https://bibliothecacatholica.com)'}
END = '*** END OF THE TRANSCRIPTION ***'
# OCR confusions, tried only on words the vocabulary does not know: (wrong, right) substrings.
CONFUSIONS = [('rn', 'm'), ('m', 'rn'), ('tm', 'un'), ('iu', 'ur'), ('ni', 'm'), ('m', 'ni'), ('li', 'h'), ('h', 'li'),
              ('ii', 'u'), ('u', 'ii'), ('cl', 'd'), ('d', 'cl'), ('vv', 'w'), ('1', 'l'), ('0', 'o'), ('c', 'e'), ('e', 'c'),
              ('f', 't'), ('t', 'f'), ('j', 'i'), ('n', 'u'), ('u', 'n'), ('b', 'h'), ('h', 'b'),
              ('im', 'un'), ('iin', 'un'), ('U', 'll'), ('fii', 'fu'), ('iy', 'ry'), ('ai', 'a'), ('aQ', 'an'), ('Gr', 'G'),
              ('ri', 'n'), ('n', 'ri'), ('l', 'i'), ('i', 'l'),
              ('z', 'æ'), ('u', 'h'), ('U', 'H'), ('W', 'Wh')]
# A word of the Latin alphabet, accents and all (scorer version 2, December 11, 2026). Version 1 matched ASCII letters only, so
# "rémischen" was two fragments and "Maréchal" never counted as unread (docs/research/gate-damage-2026-11/README.md).
LETTERS = "A-Za-zæœÆŒ\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u024F\u1E00-\u1EFF"
WORD = re.compile(f"[{LETTERS}][{LETTERS}']*")
WORD_V1 = re.compile(r"[A-Za-zæœÆŒ][A-Za-zæœÆŒ']*")
SCORER_VERSION = 2
# Other scripts the read gate counts (owner decision, December 11, 2026; docs/PROJECT-RULES.md rule 1). A word is a run of letters
# of one script with its combining marks: Greek (monotonic and polytonic: accents, breathings, iota subscript) and Hebrew
# (consonants with points and cantillation; the maqaf joins words in print, so it ends one here). To count another script (Syriac,
# Coptic) add a row; none appears in a hosted or held text today.
SCRIPTS = {
    'grc': re.compile(r'[\u0370-\u03FF\u1F00-\u1FFF][\u0300-\u036F\u0370-\u03FF\u1F00-\u1FFF]*'),
    'heb': re.compile(r'[\u05D0-\u05EA\uFB1D-\uFB4F][\u0591-\u05BD\u05BF-\u05C7\u05D0-\u05EA\u05F3\u05F4\uFB1D-\uFB4F]*'),
}
SCRIPT_ANY = re.compile('|'.join(r.pattern for r in SCRIPTS.values()))
SCRIPT_RUN = re.compile(r'[\u0370-\u03FF\u1F00-\u1FFF]{2}|[\u05D0-\u05EA\uFB1D-\uFB4F]{2}')  # two letters in a row: print, not noise
SCRIPT_GATE = 'each'  # 'each': every script must reach the gate on its own as well as the whole text; 'overall': the whole text only
SCRIPT_NAMES = {'latin': 'Latin alphabet', 'grc': 'Greek', 'heb': 'Hebrew'}
HYPHENS = ('-', '\u00ac')  # some OCR reads the line-end hyphen as a not-sign
# a mark between two letters of one token: not an apostrophe, hyphen, dash, slash, digit, footnote star or sentence punctuation
INNER_MARK = re.compile(f"[{LETTERS}][^{LETTERS}0-9\\s'\u2019*.,;:!?()\\[\\]\"\u201c\u201d\u2018\u2014\u2013/-]+[{LETTERS}]")
SUFFIXES = ('s', 'es', 'ed', 'd', 'ing', 'ly', 'er', 'ers', 'ness', 'ism', 'ist', 'ists', 'al', 'ally', 'ation', 'ations')
PREFIXES = ('un', 're', 'in', 'non', 'over', 'pre', 'mis', 'dis', 'counter')


GREEK_FORMS = str.maketrans({'ϑ': 'θ', 'ϐ': 'β', 'ϰ': 'κ', 'ϕ': 'φ', 'ϱ': 'ρ', 'ϖ': 'π', 'ς': 'σ', 'ϲ': 'σ', 'Ϲ': 'Σ', 'ʼ': '’'})
HEBREW_CANTILLATION = re.compile('[\u0591-\u05AF\u05BD\u05BF\u05C0\u05C3\u05C6]')
HEBREW_POINTS = re.compile('[\u0591-\u05C7]')


def norm_word(w):
    """A Greek or Hebrew word as compared: composed (NFC, which also turns oxia into tonos), lower case, one sigma, the
    variant letters OCR gives (ϑ ϐ ϰ ϕ ϱ ϖ for θ β κ φ ρ π), and no Hebrew cantillation. Accents, breathings and vowel points are
    kept: a wrong accent is a misreading."""
    w = unicodedata.normalize('NFC', w).lower().translate(GREEK_FORMS)
    return unicodedata.normalize('NFC', HEBREW_CANTILLATION.sub('', w))


def script_of(w):
    return next((k for k, r in SCRIPTS.items() if r.fullmatch(w)), None)


def script_read(w, V, read):
    """A Greek or Hebrew word is read when a person checked it on the page image (it is in `read`: verifiedWords, a hand
    fix's reading, a sample-verified foreignWords language) or it is a word of the proofread hosted texts (V)."""
    n = norm_word(w)
    if w in read or n in read or n in V:
        return True
    bare = HEBREW_POINTS.sub('', n)  # an unpointed Hebrew word is read if the vocabulary has it pointed or unpointed
    return bare == n and bool(SCRIPTS['heb'].fullmatch(n)) and ('heb-bare:' + n) in V


def read_set(e):
    """Greek and Hebrew words a person checked against the page image of the scan, from a spec or a source record."""
    out = set(w for w in e.get('verifiedWords', []) if SCRIPT_ANY.search(w))
    for f in e.get('handFixes', []):
        out.update(SCRIPT_ANY.findall(NOTE_WITH_WORD.sub(' ', f.get('reading', ''))))  # a disclosed word is not checked
    return {x for w in out for x in (w, norm_word(w))}


def _vocab_digest():
    h = hashlib.sha256()
    for code in (Path(__file__), Path(read_languages.__file__)):  # the rules that build the vocabulary are part of its key
        h.update(code.read_bytes())
    files = [Path(f) for f in sorted(glob.glob(str(ROOT / 'data/texts/*.txt'))) if not Path(f).name.startswith('ia-')]
    if COMMITTED_LISTS.is_dir():
        files.extend(sorted(COMMITTED_LISTS.glob('*.txt')))
    for p in files:
        st = p.stat()
        h.update(f'{p.name}:{st.st_size}:{st.st_mtime_ns}\n'.encode('utf-8'))
    return h.hexdigest()[:16]


def vocabulary(cache=None):
    if cache:
        import pickle
        cp = Path(cache) / f'vocab-{_vocab_digest()}.pkl'
        if cp.exists():
            try:
                V, lw, ls = pickle.loads(cp.read_bytes())
                for k, ws in lw.items():
                    LANG_WORDS.setdefault(k, set()).update(ws)
                LANG_SOURCES.extend(u for u in ls if u not in LANG_SOURCES)
                return V
            except Exception:
                pass
    c = collections.Counter()
    # Proofread texts only: earlier OCR transcriptions (ia-*) are left out so their flagged words never become known.
    for f in glob.glob(str(ROOT / 'data/texts/*.txt')):
        if Path(f).name.startswith('ia-'):
            continue
        t = Path(f).read_text(encoding='utf-8', errors='replace')
        c.update(w.lower() for w in WORD.findall(t))
        c.update(norm_word(w) for w in SCRIPT_ANY.findall(t))  # Greek and Hebrew of proofread texts (never collides with a Latin key)
    V = add_script_forms(dict(c))
    if COMMITTED_LISTS.is_dir():  # the repository's own word lists (tools/lang/SOURCES.md): the only lists CI uses
        load_lang_vocab(COMMITTED_LISTS, V)
    if cache:
        import pickle
        cp = Path(cache) / f'vocab-{_vocab_digest()}.pkl'
        try:
            cp.parent.mkdir(parents=True, exist_ok=True)
            write_whole(cp, pickle.dumps((V, LANG_WORDS, list(LANG_SOURCES)), protocol=pickle.HIGHEST_PROTOCOL))
        except Exception:
            pass
    return V


def add_script_forms(V):
    """Hebrew words are also kept without their points ('heb-bare:'), so an unpointed OCR reading finds a pointed word."""
    for w in [w for w in V if SCRIPTS['heb'].fullmatch(w) and HEBREW_POINTS.search(w)]:
        V.setdefault('heb-bare:' + HEBREW_POINTS.sub('', w), 1)
    return V


# Optional word lists by language, kept outside the repository's CI path: LANG_WORDS[lang] is a set of folded words and
# LANG_CHECK[lang] a list of functions (a Hunspell dictionary). Empty unless --lang-vocab is given, so the scorer runs
# unchanged in CI. A word found here in a passage detected as that language counts as read (docs/research/greek-hebrew-gate-2026-12/).
COMMITTED_LISTS = ROOT / 'tools/lang'
LANG_WORDS = {}
LANG_CHECK = {}
LANG_SOURCES = []


LONG_S = '\u017f'
# Early-modern printing (owner request, December 27, 2026). Set per edition by set_orthography(): which spellings of a printing before 1800
# the lookups tolerate. Lookup only: the diplomatic text is never rewritten (a long s stays in the text; a repair is a recorded correction).
ORTHO = {'fs': False, 'uvij': False}
_RIL_CACHE = {}


def fold_s(w):
    """The long s (U+017F, 'thoſe') as the round s, for looking a word up. The text keeps the long s it prints."""
    return w.replace(LONG_S, 's')


def fold_word(w):
    return fold_s(unicodedata.normalize('NFC', w).lower().strip("'’"))


def set_orthography(e):
    """Turn on the early-modern lookups for an edition printed before 1800 (its spec `year`), or when the spec says so with
    `orthography: true`; `orthography: false` turns them off. They are: the f/s repair, u/v and i/j positional variants for
    non-English words, and the choice of the engine line with fewer repairs when two lines read equally many words.
    Returns the settings for the readGate record (or None when off)."""
    on = e.get('orthography')
    if on is None:
        try:
            on = int(e.get('year') or 0) and int(e['year']) < 1800
        except (TypeError, ValueError):
            on = False
    ORTHO['fs'] = ORTHO['uvij'] = bool(on)
    _RIL_CACHE.clear()
    return {'longSFolding': True, 'fsRepair': True, 'uvijVariants': True} if on else None


def load_lang_vocab(path, V):
    """Read DIR/<lang>-<source>.txt (one word per line; lang is grc, heb, la, fr, de, it, es, pt or en). Greek and Hebrew go into V
    (the script vocabulary); the others into LANG_WORDS. Returns the file names used, which the score records."""
    used = []
    for f in sorted(Path(path).glob('*.txt')):
        lang = f.name.split('-')[0]
        words = [x.strip() for x in f.read_text(encoding='utf-8').splitlines() if x.strip()]
        if lang in ('grc', 'heb'):
            for w in words:
                V.setdefault(norm_word(w), 1)
        elif lang in read_languages.LANGS:
            LANG_WORDS.setdefault(lang, set()).update(fold_word(w) for w in words)
        else:
            continue
        used.append(f.name)
    add_script_forms(V)
    LANG_SOURCES.extend(u for u in used if u not in LANG_SOURCES)
    _RIL_CACHE.clear()
    return used


HUNSPELL = {'fr': 'fr_FR/dictionaries/fr', 'de': 'de/de_DE_frami', 'it': 'it_IT/it_IT', 'es': 'es/es_ES', 'pt': 'pt_PT/pt_PT',
            'la': ('la/la', 'la_LA/la_LA', 'la_LA/la')}  # Latin: not in LibreOffice's own set; the first of these that exists under BIB_HUNSPELL


def _lazy_hunspell(prefix):
    dic = None
    def lookup(word):
        nonlocal dic
        if dic is None:
            from spylls.hunspell import Dictionary
            dic = Dictionary.from_files(prefix)
        return dic.lookup(word)
    return lookup


def load_hunspell(root):
    """Hunspell dictionaries (LibreOffice's, MPL/LGPL/GPL: read in place on the owner's PC, never copied into the repository or CI),
    through `spylls` (pure Python). Needs the optional package; returns the languages loaded. Loaded lazily on first lookup per language."""
    import spylls.hunspell  # fail fast if spylls is missing, matching eager behavior
    got = []
    for lang, rels in HUNSPELL.items():
        for rel in ([rels] if isinstance(rels, str) else rels):
            if (Path(root) / (rel + '.dic')).exists():
                LANG_CHECK[lang] = [_lazy_hunspell(str(Path(root) / rel))]
                got.append(lang)
                break
    _RIL_CACHE.clear()
    LANG_SOURCES.extend(f'hunspell-{x}' for x in got)
    return got


ELISIONS = {'d', 'l', 'j', 'm', 'n', 's', 't', 'c', 'qu', 'jusqu', 'lorsqu', 'puisqu', 'quoiqu', 'all', 'dell', 'nell', 'sull', 'dall', 'un', 'quell', 'bell'}
ENCLITICS = ('que', 've', 'ne')
UVIJ = {'u': 'v', 'v': 'u', 'i': 'j', 'j': 'i'}


def uvij_variants(w, max_positions=5):
    """Spellings of `w` with its u/v and i/j letters swapped in every combination: a printing before 1800 sets "vn", "auec", "ie",
    "iamais" where we write "un", "avec", "je", "jamais". Empty when the word has none or too many to try."""
    idx = [i for i, c in enumerate(w) if c in UVIJ]
    if not idx or len(idx) > max_positions:
        return []
    out = []
    for mask in range(1, 1 << len(idx)):
        t = list(w)
        for b, i in enumerate(idx):
            if mask >> b & 1:
                t[i] = UVIJ[t[i]]
        out.append(''.join(t))
    return out


def _latin_forms(w):
    """Lookup spellings of a Neo-Latin word: no grave, acute or circumflex accent (quàm, verò, tantùm, rosâ), æ and œ as ae and oe
    (and the reverse), ij and j as ii and i."""
    base = unicodedata.normalize('NFC', ''.join(c for c in unicodedata.normalize('NFD', w) if c not in '\u0300\u0301\u0302'))
    forms = [base]
    for f in list(forms):
        for a, b in (('æ', 'ae'), ('œ', 'oe'), ('ae', 'æ'), ('oe', 'œ'), ('ij', 'ii'), ('j', 'i')):
            if a in f:
                forms.append(f.replace(a, b))
    return list(dict.fromkeys(forms))


def _list_has(w, lang):
    return w in LANG_WORDS.get(lang, ()) or any(chk(w) for chk in LANG_CHECK.get(lang, ()))


def read_in_language(core, lang):
    """A word of a passage detected as `lang` that the language's word list or dictionary has. The long s is folded to s for the
    lookup. For Latin: Neo-Latin accents, ae/oe, ij and the enclitics -que, -ve and -ne are looked through (a stem of 3 or more letters
    that the list has). Where the edition is a printing before 1800 (set_orthography): the u/v and i/j variants of the word as well, and an
    elided French or Italian article ("d'vn" is "d'" and "un"). Nothing here changes the text."""
    if lang == 'en' or (lang not in LANG_WORDS and lang not in LANG_CHECK):
        return False
    key = (core, lang, ORTHO['uvij'])
    hit = _RIL_CACHE.get(key)
    if hit is None:
        hit = _RIL_CACHE[key] = _read_in_language(core, lang)
    return hit


def _read_in_language(core, lang):
    w = fold_word(core)
    if w in LANG_WORDS.get(lang, ()) or any(chk(core) or chk(w) for chk in LANG_CHECK.get(lang, ())):
        return True
    forms = [w]
    if lang == 'la':
        forms = _latin_forms(w)
        for x in forms:
            if _list_has(x, lang):
                return True
        for x in forms:  # a stem with an enclitic (populusque, quidve, hominesne)
            for suf in ENCLITICS:
                if x.endswith(suf) and len(x) - len(suf) >= 3 and _list_has(x[:-len(suf)], lang):
                    return True
    if lang in ('fr', 'it') and re.search(r"['\u2019]", w):  # elision: the article, then the word
        head, _, tail = w.replace('\u2019', "'").rpartition("'")
        if head in ELISIONS and tail and any(_list_has(x, lang) for x in [tail] + (uvij_variants(tail) if ORTHO['uvij'] else [])):
            return True
    if ORTHO['uvij'] and lang != 'en':
        for x in forms:
            for v in uvij_variants(x):
                if _list_has(v, lang):
                    return True
    return False


def get(url, tries=6):
    """Fetch with retries: a dropped or slow connection to archive.org must not lose a whole run. 4xx errors are not retried (429 is)."""
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read()
        except (OSError, http.client.HTTPException) as err:
            code = getattr(err, 'code', None)
            if attempt == tries or (code is not None and code < 500 and code != 429):
                raise
            print(f'fetch attempt {attempt} of {tries} failed ({err}); retrying', file=sys.stderr)
            time.sleep(min(15 * 2 ** (attempt - 1), 240))


PAGE_SETS = ('_jp2.zip', '_jp2.tar', '_tif.zip')


def page_set(stem, names):
    """Which page-image archive an item has, for where.json; nothing to record for the usual _jp2.zip."""
    found = next((x for x in PAGE_SETS if stem + x in names), '_jp2.zip')
    return {} if found == '_jp2.zip' else {'images': found[1:4], 'archive': found[5:]}


class NotCached(Exception):
    """BIB_NO_FETCH is set and this scan's archive reading is not in the cache: a report run lists the book and goes on."""


def fetch(ia, cache):
    p = Path(cache) / f'{ia}_djvu.xml'
    if not p.exists() and os.environ.get('BIB_NO_FETCH'):
        raise NotCached(ia)  # a trial run over cached reads must never go to the network
    if not p.exists():
        meta = json.loads(get(f'https://archive.org/metadata/{ia}'))
        assert not meta['metadata'].get('access-restricted-item'), f'{ia}: lending-only scan'
        # Digital Library of India items name their files after a catalog number and title, not the identifier
        # ("531861-The Footsteps At The Lock_djvu.xml"): the stem is read from the item's own file list.
        stem = ia
        names = {f['name'] for f in meta.get('files', [])}
        if not any(f['name'] == f'{ia}_djvu.xml' for f in meta.get('files', [])):
            stems = [f['name'][:-len('_djvu.xml')] for f in meta.get('files', []) if f['name'].endswith('_djvu.xml')]
            assert len(stems) == 1 and any(f['name'] in [stems[0] + x for x in PAGE_SETS] for f in meta['files']), f'{ia}: no single djvu.xml and page image zip'
            stem = stems[0]
        p.write_bytes(get(f"https://{meta['server']}{meta['dir']}/{urllib.parse.quote(stem)}_djvu.xml"))
        (Path(cache) / f'{ia}.meta.json').write_text(json.dumps(meta['metadata']))
        (Path(cache) / f'{ia}.where.json').write_text(json.dumps({'server': meta['server'], 'dir': meta['dir'], **({'stem': stem} if stem != ia else {}), **page_set(stem, names)}))
    return p.read_bytes(), json.loads((Path(cache) / f'{ia}.meta.json').read_text())


def known(w, V, depth=1):
    w = fold_s(w.lower()).strip("'")  # a long s looks up as s
    if not w or w in V or w.isdigit() or len(w) == 1:
        return True
    if depth and w.endswith("'s") and known(w[:-2], V, 0):
        return True
    if depth and any(w.endswith(x) and len(w) - len(x) >= 3 and (w[:-len(x)] in V or w[:-len(x)] + 'e' in V) for x in SUFFIXES):
        return True  # a known word with a regular ending: "monopolist" + "s"
    return bool(depth) and any(w.startswith(x) and len(w) - len(x) >= 4 and known(w[len(x):], V, 0) for x in PREFIXES)



RECUR = collections.Counter()


def repair(tok, V, langs=None):
    """Return (fixed token, changed?) for one whitespace token; only a unique known repair is accepted.
    `langs` (the non-English languages of the edition or passage) lets a repair land on a word of their lists (a printing's "nifi" is
    "nisi"), taken only when it is the one candidate. In an early-modern printing (set_orthography) f/s is a confusion too: one f as s,
    or every f as s ("fome" is "some", "effe" is "esse"); a word that is already known is never touched ("fame" stays)."""
    m = re.match(f"^([^{LETTERS}]*)([{LETTERS}][{LETTERS}0-9'*]*?)([^{LETTERS}]*)$", tok)
    if not m:
        # A mark between two letters ("w^as", "tho>e", "affe&ion"; December 28, 2026). Such a token fits no word pattern and was
        # passed over as read: 3,806 of them stood in 129 hosted editions. A caret is noise archive.org's OCR sets inside a word:
        # without its carets the token is repaired when that leaves a known word; any other mark inside a word leaves it unread.
        if not INNER_MARK.search(tok) or re.match(r'https?:|www\.', tok):
            return tok, None
        bare = tok.replace('^', '')
        mb = re.match(f"^[^{LETTERS}]*([{LETTERS}][{LETTERS}']*?)[^{LETTERS}]*$", bare)
        if bare != tok and mb and len(mb.group(1)) > 1 and known(mb.group(1), V):
            return bare, (tok, bare)
        return tok, 'unknown'
    pre, core, post = m.groups()
    if known(core, V) or not re.search(r'[a-z]', core):
        return tok, None
    if len(core.replace('*', '')) < 4:  # too short to repair safely: flag it
        return tok, 'unknown'
    plain = core.replace('*', '')
    cands = set()
    langs = [l for l in (langs or ()) if l != 'en' and (l in LANG_WORDS or l in LANG_CHECK)]

    def common(c):
        k = fold_s(c.lower())
        return V.get(k, 0) >= 10 or any(read_in_language(c, l) for l in langs)

    fs = set()
    for a, b in CONFUSIONS:
        i = plain.find(a)
        while i >= 0:
            c = plain[:i] + b + plain[i + len(a):]
            if c and common(c) and c.lower() != plain.lower() and len(c) > 1:  # repair only to a common word
                cands.add(c)
            i = plain.find(a, i + 1)
    if ORTHO['fs']:
        for i, ch in enumerate(plain):
            if ch == 'f' and common(plain[:i] + 's' + plain[i + 1:]):
                fs.add(plain[:i] + 's' + plain[i + 1:])
        if plain.count('f') > 1 and common(plain.replace('f', 's')):  # every f as s: "effe" is "esse", "prefens" is "presens"
            fs.add(plain.replace('f', 's'))
        if fs:  # in a long-s printing the f read for s is the usual confusion: "felf" is "self", not "felt"
            cands = fs
    if plain != core and common(plain):
        cands.add(plain)
    # Take a repair only when it is far commoner in the library's texts than any other repair (20 times or more).
    cnt = lambda c: V.get(fold_s(c.lower()), 0)
    ranked = sorted(cands, key=lambda c: -cnt(c))
    if ranked and (len(ranked) == 1 or cnt(ranked[0]) >= 20 * max(1, cnt(ranked[1]))):
        c = ranked[0]
        if (os.environ.get('BIB_ORDER') != '0') and RECUR.get(core.lower(), 0) >= 3 and RECUR.get(c.lower(), 0) < RECUR.get(core.lower(), 0):
            return tok, 'unknown'  # the book spells it this way throughout: kept as printed and flagged, never changed silently
        return pre + c + post, (core, c)
    return tok, 'unknown'  # names included: kept as printed and flagged, never accepted silently


def tesseract_version():
    try:
        return subprocess.run(['tesseract', '--version'], capture_output=True, text=True).stdout.split('\n')[0].strip()
    except FileNotFoundError:
        return None


def write_whole(path, data):
    """Write a cache file under another name first, so an interrupted run never leaves half a file behind."""
    tmp = path.with_name(f'{path.name}.{os.getpid()}.part')
    tmp.write_bytes(data)
    os.replace(tmp, path)


def page_image(ia, obj, cache, scale=1):
    """The scan's own page image for one leaf (BookReader, the same JPEG 2000 the djvu.xml was made from), cached.
    Some items have the set as a tar, and Google-scanned ones only TIFF pages: where.json then says so."""
    where = json.loads((Path(cache) / f'{ia}.where.json').read_text())
    n = re.search(r'_(\d{4})\.djvu', obj.get('usemap')).group(1)
    out = Path(cache) / 'img' / ia / f'{n}-s{scale}.jpg'
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        st = where.get('stem', ia)
        q = urllib.parse.quote
        kind = where.get('images', 'jp2')
        write_whole(out, get(f"https://{where['server']}/BookReader/BookReaderImages.php?zip={where['dir']}/{q(st)}_{kind}.{where.get('archive', 'zip')}"
                             f"&file={q(st)}_{kind}/{q(st)}_{n}.{kind}&id={ia}&scale={scale}&rotate=0"))
    return out


def tesseract_lines(img, langs, obj_width):
    """Lines from Tesseract (TSV), in the djvu.xml's coordinate space: [{x, x2, top, y, h, text}]."""
    tsv = img.with_suffix(f'.{langs.replace("+", "-")}.tsv')
    if not tsv.exists():
        # one thread per process: second_ocr() runs several at once, and Tesseract's own threads would oversubscribe the CPUs
        r = subprocess.run(['tesseract', str(img), '-', '-l', langs, '--psm', '3', 'tsv'], capture_output=True, text=True,
                           env={**os.environ, 'OMP_THREAD_LIMIT': '1'})
        write_whole(tsv, r.stdout.encode())
    rows = [l.split('\t') for l in tsv.read_text().splitlines()[1:]]
    page_w = next((int(r[8]) for r in rows if len(r) >= 12 and r[0] == '1'), 0) or 1
    k = obj_width / page_w
    lines = collections.OrderedDict()
    for r in rows:
        if len(r) < 12 or r[0] != '5' or not r[11].strip():
            continue
        x, y, w, h = (int(v) for v in r[6:10])
        lines.setdefault((r[2], r[3], r[4]), []).append((x, y, w, h, r[11].strip()))
    out = []
    for ws in lines.values():
        out.append({'x': int(min(a[0] for a in ws) * k), 'x2': int(max(a[0] + a[2] for a in ws) * k),
                    'top': int(min(a[1] for a in ws) * k), 'y': int(max(a[1] + a[3] for a in ws) * k),
                    'h': int(statistics.median(a[3] for a in ws) * k), 'text': ' '.join(a[4] for a in ws)})
    return out


def unread_pair(text, V, verified=frozenset(), langs=None):
    """(unread tokens, repaired tokens) of a line. A token is unread when it is not a known word, not verified, has no unique
    repair, and (for an edition in other languages: `langs`) is in none of their word lists or dictionaries; repaired tokens are
    the ones that would be changed in the text."""
    n = fixed = 0
    others = [l for l in (langs or ()) if l != 'en']
    for t in text.split(' '):
        if re.sub(r"^[^\w]+|[^\w]+$", '', t) in verified:
            continue
        f, ch = repair(t, V, others)
        if ch == 'unknown':
            m = re.match(f"^[^{LETTERS}]*([{LETTERS}][{LETTERS}0-9'*]*?)[^{LETTERS}]*$", t)
            if m and others and any(read_in_language(m.group(1), l) for l in others):
                continue  # a word of the edition's own language
            n += 1
        elif ch:
            fixed += 1
    return n + sum(1 for w in SCRIPT_ANY.findall(text) if not script_read(w, V, verified)), fixed


def unread(text, V, verified=frozenset(), langs=None):
    """Tokens of a line the scorer would flag: not a known word, not verified, and with no unique repair."""
    return unread_pair(text, V, verified, langs)[0]


def _better(new, old, V, verified, langs):
    nu, nf = unread_pair(new, V, verified, langs)
    ou, of = unread_pair(old, V, verified, langs)
    return nu < ou or (ORTHO['fs'] and nu == ou and nf < of)


def choose_lines(arch, tess, V, verified=frozenset(), engine='tesseract', langs=None):
    """For each line of the Internet Archive OCR, take the Tesseract reading of the same printed line instead when it has
    strictly fewer unread words and about the same number of words (so no words are dropped or invented); otherwise keep
    the archive.org line, which stays the default and the fallback (November 22, 2026). Lines are matched by their boxes:
    most of the shorter line's height and some of its width must overlap. An engine that reads whole blocks instead
    (Unlimited-OCR-2, whose lines carry `block`) has its blocks cut back into these lines first
    (ocr.unlimited.postprocess.lines_along); the same word rule then decides each line. Returns (lines, counts).
    `langs`: the edition's languages (read_languages.allowed_languages), so that a word of a non-English edition's own word list
    or dictionary counts as read when the two lines are compared (without it only the English vocabulary does). In an early-modern
    printing (set_orthography) two lines with the same number of unread words are told apart by the number of repairs they
    would need: the engine's "thoſe" beats the archive's "thofe", which would have to be repaired."""
    counts = collections.Counter()
    out = []
    along = None
    if any('block' in t for t in tess):
        from ocr.unlimited.postprocess import lines_along
        along = lines_along(arch, tess)
    for n, a in enumerate(arch):
        best, best_ov = None, 0.0
        if along is not None:
            best, best_ov, tess = along[n], 1.0, []
        for t in tess:
            vy = min(a['y'], t['y']) - max(a['top'], t['top'])
            vx = min(a['x2'], t['x2']) - max(a['x'], t['x'])
            if vy <= 0 or vx <= 0:
                continue
            if (os.environ.get('BIB_ORDER') != '0') and (t['x2'] - t['x']) > 1.5 * (a['x2'] - a['x']) + 3 * a['h']:
                continue  # an engine line much wider than this one ran across a column gutter: not the same line
            ov = vy / max(1, min(a['y'] - a['top'], t['y'] - t['top']))
            if ov > best_ov:
                best, best_ov = t, ov
        na = len(a['text'].split())
        if best is not None and best_ov >= 0.5 and abs(len(best['text'].split()) - na) <= max(1, na // 5) \
                and _better(best['text'], a['text'], V, verified, langs):
            new_t = re.sub(r'\s+', ' ', best['text'])
            if (os.environ.get('BIB_ORDER') != '0') and out:
                # the engine's line starts with the whole word whose first half ends the line before ("par" / "particular"
                # where the page has "par-" / "ticular"): keep the printed line's own first piece, so the word is joined once
                fa = re.sub(r'[^A-Za-z]+$', '', a['text'].split(' ', 1)[0]); fb = re.sub(r'[^A-Za-z]+$', '', new_t.split(' ', 1)[0]); pt = out[-1]['text'].rstrip('-\u00ac ').rsplit(' ', 1)[-1]
                if fa.isalpha() and fa.islower() and len(fb) > len(fa) + 1 and fb.endswith(fa) and pt.isalpha() and pt + fa == fb:
                    new_t = fa + new_t[len(fb):]
            out.append(dict(a, text=new_t, engine=engine))
            counts[engine] += 1
        else:
            out.append(a)
            counts['archive.org'] += 1
    return out, counts


def page_lines(obj):
    out = []
    pend = []
    for p_i, para in enumerate(obj.iter('PARAGRAPH')):
        for l_i, line in enumerate(para.iter('LINE')):
            ws = line.findall('WORD')
            if not ws:
                continue
            boxes = [[int(x) for x in w.get('coords').split(',')[:4]] for w in ws]
            toks = [html.unescape((w.text or '').strip()) for w in ws]
            pend.append((p_i, l_i, boxes, toks))
    split_x = None
    if (os.environ.get('BIB_ORDER') != '0') and pend:
        # a two-column page whose lines the OCR ran across the gutter: when most lines have a wide gap at the same place near
        # the middle, each line is cut there into its left and right parts (the columns are then read one after the other)
        Wd = int(obj.get('width') or 0) or max(b[2] for _, _, bx, _ in pend for b in bx)
        gaps = []
        for p_i, l_i, bx, tk in pend:
            h = statistics.median(b[1] - b[3] for b in bx) or 1
            for k in range(len(bx) - 1):
                g = bx[k + 1][0] - bx[k][2]
                if 0.4 * Wd < bx[k][2] < 0.6 * Wd and g > 1.2 * h:
                    gaps.append((bx[k][2] + bx[k + 1][0]) / 2); break
        if len(gaps) >= 10 and len(gaps) >= 0.4 * len(pend) and max(gaps) - min(gaps) < 0.06 * Wd:
            split_x = statistics.median(gaps)
    band_ = None
    if (os.environ.get('BIB_ORDER') != '0') and split_x is None and len(pend) >= 12:
        # two columns that sit close together: the OCR sometimes lists a line across both as one. The gutter band lies between
        # the right edge of the left-column lines and the left edge of the right-column lines; inside the stretch of the page
        # where the columns run, a line that crosses the band is cut at its middle (a full-width paragraph above or below stays whole)
        Wd = int(obj.get('width') or 0) or max(b[2] for _, _, bx, _ in pend for b in bx)
        lines_ = [(min(b[0] for b in bx), max(b[2] for b in bx), min(b[3] for b in bx), max(b[1] for b in bx)) for _, _, bx, _ in pend]
        Ls = [l for l in lines_ if l[1] < 0.62 * Wd and l[1] > 0.3 * Wd]; Rs = [l for l in lines_ if l[0] > 0.38 * Wd and l[0] < 0.7 * Wd]
        if len(Ls) >= 6 and len(Rs) >= 6:
            Lr = statistics.median(sorted(l[1] for l in Ls)); Rl = statistics.median(sorted(l[0] for l in Rs))
            if Rl > Lr:
                zt = min(min(l[2] for l in Ls), min(l[2] for l in Rs)); zb = max(max(l[3] for l in Ls), max(l[3] for l in Rs))
                band_ = ((Lr + Rl) / 2, zt, zb, Lr, Rl)
    for p_i, l_i, boxes, toks in pend:
        parts = [(boxes, toks)]
        if split_x is None and band_ is not None:
            mx_, zt_, zb_, Lr_, Rl_ = band_
            x0_ = min(b[0] for b in boxes); x1_ = max(b[2] for b in boxes); t_ = min(b[3] for b in boxes); y_ = max(b[1] for b in boxes)
            if x0_ < Lr_ and x1_ > Rl_ and t_ >= zt_ - 5 and y_ <= zb_ + 5:
                lb = [(b, t) for b, t in zip(boxes, toks) if (b[0] + b[2]) / 2 < mx_]; rb = [(b, t) for b, t in zip(boxes, toks) if (b[0] + b[2]) / 2 >= mx_]
                if len(lb) >= 2 and len(rb) >= 2:
                    parts = [([b for b, _ in lb], [t for _, t in lb]), ([b for b, _ in rb], [t for _, t in rb])]
        if split_x is not None:
            lb = [(b, t) for b, t in zip(boxes, toks) if (b[0] + b[2]) / 2 < split_x]; rb = [(b, t) for b, t in zip(boxes, toks) if (b[0] + b[2]) / 2 >= split_x]
            if lb and rb:
                parts = [([b for b, _ in lb], [t for _, t in lb]), ([b for b, _ in rb], [t for _, t in rb])]
        for bx, tk in parts:
            text = ' '.join(tk).strip()
            if text:
                out.append({'x': min(b[0] for b in bx), 'x2': max(b[2] for b in bx), 'top': min(b[3] for b in bx),
                            'y': max(b[1] for b in bx), 'h': statistics.median(b[1] - b[3] for b in bx),
                            'text': re.sub(r'\s+', ' ', text), 'paraStart': l_i == 0, 'para': p_i, 'cut': (('L' if bx is parts[0][0] else 'R') if len(parts) == 2 else None)})
    if (os.environ.get('BIB_ORDER') != '0'):  # scan stamps and the Internet Archive colophon are not printed text of the book
        out = [l for l in out if not re.search(r'(?i)digiti[sz]ed\s+by\s+the\s+internet|archive\.org/details|^\W*in\s+20\d\d\s+with\s+funding\s+from', l['text'])]
    if (os.environ.get('BIB_ORDER') != '0') and len(out) > 2:
        # reading order by page position, only on a page whose lines come out of order (archive.org sometimes lists a
        # footnote or a line from the next page early). A page with two columns or a side note keeps its order.
        H_ = int(obj.get('height') or 0) or 10**9
        inv = any(b['top'] < a['top'] - 1.2 * max(a['h'], b['h']) and len(b['text']) > 4 for a, b in zip(out, out[1:]))
        cols = sum(1 for i, a in enumerate(out) for b in out[i + 1:]
                   if min(a['y'], b['y']) - max(a['top'], b['top']) > 0.5 * min(a['h'], b['h']) and (a['x2'] < b['x'] or b['x2'] < a['x'])) >= 4
        if cols:  # two real columns: each column read top to bottom, the left one first; a line across both stays where it is
            Wd = int(obj.get('width') or 0) or max(l['x2'] for l in out)
            # the gutter: the x in the middle of the page that the fewest lines cross (the columns need not be centred on the page width)
            lo_, hi_ = min(l['x'] for l in out), max(l['x2'] for l in out)
            cand_ = range(int(lo_ + 0.3 * (hi_ - lo_)), int(lo_ + 0.7 * (hi_ - lo_)) + 1, 4)
            gx_ = min(cand_, key=lambda s_: (sum(1 for l in out if l['x'] < s_ < l['x2']), abs(s_ - (lo_ + hi_) / 2)))
            mid = gx_ / 1.0
            Lc = [l for l in out if l['x2'] <= gx_]; Rc = [l for l in out if l['x'] >= gx_]
            ok = len(Lc) >= 6 and len(Rc) >= 6 and sum(l['x2'] - l['x'] for l in Lc) / len(Lc) > 0.125 * Wd and sum(l['x2'] - l['x'] for l in Rc) / len(Rc) > 0.125 * Wd
            if ok:
                new_, seg = [], []
                def flush():
                    seg.sort(key=lambda l: (not (re.fullmatch(r'\W*\d{1,4}\W*', l['text']) and l['y'] < 0.12 * H_), (l['cut'] == 'R') if l.get('cut') else l['x'] >= gx_, l['y']))  # a page number at the top stays first
                    new_.extend(seg); seg.clear()
                for l in sorted(out, key=lambda l: l['y']):
                    if l['x'] < gx_ < l['x2'] and not l.get('cut'):
                        flush(); new_.append(l)
                    else:
                        seg.append(l)
                flush(); out = new_
        if inv and not cols:
            out.sort(key=lambda l: l['y'])
            rows, cur = [], [out[0]]
            for l in out[1:]:  # fragments of one printed line (a line split in two by the layout) stay left to right
                if abs(l['y'] - cur[0]['y']) < 0.5 * max(l['h'], cur[0]['h']):
                    cur.append(l)
                else:
                    rows.append(cur); cur = [l]
            rows.append(cur)
            out = [l for r in rows for l in sorted(r, key=lambda l: l['x'])]
    return out


ROMAN_LINE = re.compile(r'^[IVXLC]+\.?$', re.I)  # verse stanza numbers: I., V., X. (one letter would look like noise)


def body(lines, height, heads, V=None, keep_roman=False):
    """Drop the running head and the page number: by their text, and by layout (a top or bottom line set apart from
    the body by a wider gap than the page's line spacing, which catches heads the OCR misread)."""
    num = r'[\[(|]?\s*[\dIVXLCivxlc]{1,6}\s*[\])|]?\.?'
    keep = [l for l in lines if re.search(r'[A-Za-z]{2}|\d', l['text']) or SCRIPT_RUN.search(l['text'])
            or (keep_roman and ROMAN_LINE.match(l['text'].strip()))]  # scanning noise: no word of two letters
    # a running head set as several short items on one line (an encyclopedia's "ADVENT  166  ADVENTISTS", November 20,
    # 2026): drop the whole band when it sits at the top, apart from the text below it
    if len(keep) > 3 and keep[0]['y'] < 0.15 * height:
        band = [l for l in keep if abs(l['y'] - keep[0]['y']) < keep[0]['h']]
        below = [l['y'] for l in keep if l not in band]
        if len(band) > 1 and all(len(l['text'].split()) <= 4 for l in band) and below and min(below) - keep[0]['y'] > 2 * keep[0]['h']:
            keep = [l for l in keep if l not in band]
    if keep and re.fullmatch(num, keep[0]['text']) and not (keep_roman and ROMAN_LINE.match(keep[0]['text'].strip())):
        keep = keep[1:]
    ys = [l['y'] for l in keep]
    gaps = [b - a for a, b in zip(ys, ys[1:]) if b > a]
    if len(gaps) >= 4:
        step = statistics.median(gaps)
        if keep[0]['y'] < 0.2 * height and ys[1] - ys[0] > 1.3 * step:
            keep = keep[1:]
        if len(keep) > 1 and keep[-1]['y'] > 0.75 * height and keep[-1]['y'] - keep[-2]['y'] > 1.3 * step and len(keep[-1]['text'].split()) <= 4:
            keep = keep[:-1]
    if keep and keep[0]['y'] < 0.2 * height and (norm_head(keep[0]['text']) in heads or re.fullmatch(r'[\divxlcIVXLC.\s]{1,8}', keep[0]['text'])) \
            and not (keep_roman and ROMAN_LINE.match(keep[0]['text'].strip())):
        keep = keep[1:]
    if keep and re.fullmatch(num, keep[-1]['text']) and not (keep_roman and ROMAN_LINE.match(keep[-1]['text'].strip())):
        keep = keep[:-1]
    if keep and re.fullmatch(num, keep[0]['text']) and not (keep_roman and ROMAN_LINE.match(keep[0]['text'].strip())):
        keep = keep[1:]
    # a printed rule under the running head, read by the OCR as nonsense: a top line with no real word in it
    if V is not None and keep and keep[0]['y'] < 0.25 * height and len(keep[0]['text'].split()) <= 6 \
            and not any(len(w) > 2 and known(w, V) for w in WORD.findall(keep[0]['text'])):
        keep = keep[1:]
    # a line corrected by hand against the page image (a chapter numeral, an ornament row) is printed text, not noise
    return [l for l in lines if any(l is k for k in keep) or (l.get('hand') and l['text'].strip())]


def norm_head(t):
    return re.sub(r'[^a-z]', '', t.lower())


DIVISION_HEAD = re.compile(r"^\W{0,3}(?:CHAPTER|CHAP\.?|BOOK|PART|SESSION|SECTION|SECT\.|ARTICLE|CANON|HOMILY|SERMON|LECTURE|LETTER)\s+[IVXLC\d]{1,8}\W{0,2}$", re.I)


def not_running_heads(gone):
    """[[leaf, text], ...] without the running heads: one repeats on the pages next to it (the same text one or two leaves
    away); a chapter heading does not."""
    return [x for x in gone if not any(y is not x and y[1] == x[1] and 0 < abs(y[0] - x[0]) <= 2 for y in gone)]


def dropped_division_heads(raw_ls, kept):
    """Lines that read as a division heading ("CHAPTER III.", "SESSION VI.") and are not in the page's kept lines: a heading
    that repeats through the book is taken for a running head or a library stamp and dropped (The Coward, Trent: December 22,
    2026). The repeat is the cause, so the heading goes by unseen in the score."""
    return [l['text'] for l in raw_ls if DIVISION_HEAD.match(l['text'].strip()) and not any(l is k for k in kept)]


def notes_off(e, leaf):
    """Spec key `noNotesLeaves` ([leaf, ...], off by default): the lower part of these leaves is body text, set in smaller
    type than the first lines but not a footnote, so split_notes must not take it (Trent, Dolman 1848, leaf 418: a whole
    chapter of the decrees read as a note, and its heading with it)."""
    return leaf in set(e.get('noNotesLeaves') or [])


def looks_like_body(text):
    """A line that is text, not a running head or a page number: four or more words, mostly lowercase letters."""
    letters = [c for c in text if c.isalpha()]
    return len(text.split()) >= 4 and len(letters) >= 12 and sum(c.islower() for c in letters) / len(letters) > 0.6


def dropped_body_lines(all_ls, kept, heads):
    """The lines body() took out that look like body text (a first line after the page number was once dropped as a head:
    Regole della vita matrimoniale, December 22, 2026). A repeated running head is not one."""
    return [l['text'] for l in all_ls if not any(l is k for k in kept) and not l.get('hand')
            and looks_like_body(l['text']) and norm_head(l['text']) not in heads]


NOTE_MARK = re.compile(r'^[*°†‡§]|^\d{1,2}\.?\s+\S')  # "5 Moral." or "10. Cf."


def split_notes(lines, height):
    """Footnotes: a block at the foot of the page, or a long note that starts above mid-page, set off by a wider gap
    than the line spacing and set in smaller type than the lines before the break (not the whole-page median, which
    hides the break when notes fill most of the page). The first line of the remainder must itself be smaller, so a
    still-body line is not pulled into the notes. A note mark is not required (a continued note often has none).
    Heading lines (more than 1.25 times the page's median height, or with no lowercase letter: a chapter numeral or
    title) are left out of that comparison.
    Returns (body lines, [note lines per note])."""
    if len(lines) < 4:
        return lines, []
    ys = [l['y'] for l in lines]
    gaps = [b - a for a, b in zip(ys, ys[1:])]
    step = statistics.median(g for g in gaps if g > 0) if any(g > 0 for g in gaps) else 0
    starts = []
    page_h = statistics.median(l['h'] for l in lines)
    for k in range(1, len(lines)):
        rest = lines[k:]
        if len(rest) < 2:
            continue
        # a chapter's opening page: its numeral and title are set larger than the text, so measure the type before
        # the break without heading-size lines, and never start notes right after headings alone (November 22, 2026)
        before = [l['h'] for l in lines[:k] if l['h'] <= 1.25 * page_h and any(c.islower() for c in l['text'])]
        if not before:
            continue
        med_before = statistics.median(before)
        if not (lines[k]['h'] < 0.90 * med_before and statistics.median(l['h'] for l in rest) < 0.88 * med_before):
            continue
        # not a note: an all-capital imprint at the foot of a title page, or text right after a printed ornament row
        if not any(c.islower() for l in rest for c in l['text']) or alone(lines[k]['text']) or lines[k].get('kept') \
                or (lines[k - 1].get('hand') and alone(lines[k - 1]['text'])):
            continue
        if gaps[k - 1] > 1.4 * step or NOTE_MARK.match(lines[k]['text']):
            starts.append(k)
    if starts:
        k = min(starts)  # the first note of the block; the notes below it are part of the same block
        notes = []
        for l in lines[k:]:
            if NOTE_MARK.match(l['text']) or not notes:
                notes.append([l['text']])
            else:
                notes[-1].append(l['text'])
        return lines[:k], notes
    return lines, []


FOOTNOTE = re.compile(r'^(?:\d{1,3}\.?\s+(?:[A-Z(\u201c"]|cf\.?\b|ibid)|[\u00ae\u00b0*]{1,2}[\w?]?\s?[A-Z(\u201c"]|\d{1,3}(?:[A-Z][a-z]|[\u201c"]))')  # "20 That is", "6 Cc. 2", "7C.un.": a number, then the note; or, where the scan prints the number as a superscript the OCR reads as a symbol (Schroeder, Vienne: "\u00ae2 Principalis", "\u00b0\u00b0 Third Lateran", "*? Miller"), one or two of those symbols; or the number run into the note's first word ("12Fortescue", "45Cf.", "19\u201cPresbyteri")


def canon_filter(cfg):
    """Keep only the canons and decrees of a book that sets them beside history and commentary on the same leaves
    (Schroeder's Disciplinary Decrees, December 2026: no leaf range isolates the translated canons, and the type is
    too close in size to tell them apart). Returns keep(leaf, lines) -> the lines to keep, in order. The spec's
    `canonsOnly` is {"regions": [{"leaves": [first, last], "begin": regex, "end": regex, "label": regex}]}:
    - a region without begin/end keeps every body line of its leaves (decrees printed as numbered paragraphs);
    - with begin and/or end, the region starts off, a line matching `end` switches it off (that line is dropped), and a
      line matching `begin` switches it on (that line is kept). Both are tried on the line's first words, `end` first,
      and the state carries across leaves, so a canon that runs over a page break stays whole;
    - `dropNotes` cuts the page's footnote block (from the first line in the page's lower 70% that starts with a note number); use it
      only where the kept text has no numbered paragraphs of its own;
    - `rescue` (a regex, for the whole spec) names more heading lines body() must not drop as running heads (every `begin` and `end`
      line is already rescued); they go back in their place before the region decides what to keep;
    - `label` is removed from the start of a kept line (the printer's "Text." tag before a translation);
    - a region may also give `from` (a regex): its first kept line is the first line of the first leaf matching it, so a
      leaf can begin with history before the decrees do. Lines outside every region are dropped.
    Two options for the whole spec (December 19, 2026, Schroeder's eleven councils in one edition):
    - `drop` (a regex): a line matching it is dropped wherever it stands, before the regions see it (a running head
      that body() kept because the OCR put a stray mark above it: "432 DECREES OF THE COUNCILS");
    - `cutBelow` ({leaf: y}): on that leaf, lines at or below y are dropped (a footnote block whose first line the
      OCR left without its number, or one carried over from the page before, read off the page's line positions)."""
    regions = cfg['regions']
    state = {}
    drop = re.compile(cfg['drop']) if cfg.get('drop') else None
    cut_below = {int(k): v for k, v in (cfg.get('cutBelow') or {}).items()}

    def keep(leaf, lines, height):
        out = []
        if drop:
            lines = [l for l in lines if not drop.search(l['text'].strip())]
        if leaf in cut_below:
            lines = [l for l in lines if l['y'] < cut_below[leaf]]
        for k, r in enumerate(regions):
            a, b = r['leaves']
            if not a <= leaf <= b:
                continue
            on = state.get(k, not (r.get('begin') or r.get('end') or r.get('from')))
            begin, end = r.get('begin'), r.get('end')
            for l in lines:
                t = l['text'].strip()
                if r.get('from') and not state.get((k, 'started')):
                    if not re.search(r['from'], t):
                        continue
                    state[(k, 'started')] = True
                    on = True
                elif end and re.search(end, t):
                    on = False
                elif begin and re.search(begin, t):
                    on = True
                if on:
                    if r.get('label'):
                        l = {**l, 'text': re.sub(r['label'], '', l['text'], count=1)}
                        if not l['text'].strip():
                            continue
                    out.append(l)
            state[k] = on
            if r.get('dropNotes'):  # footnotes at the foot of the page: from the first line that starts "12 Mansi" to the end
                # a region whose own text has numbered paragraphs ("12. Regulars may not") gives its own pattern as the value
                note = FOOTNOTE if r['dropNotes'] is True else re.compile(r['dropNotes'])
                cut = next((i for i, l in enumerate(out) if l['y'] > 0.3 * height and note.match(l['text'])), None)
                out = out[:cut] if cut is not None else out
            break
        return out
    rescue = [x for r in regions for x in (r.get('rescue'), r.get('begin'), r.get('end')) if x]  # begin and end headings are rescued too
    keep.rescue = re.compile('|'.join(f'(?:{x})' for x in rescue)) if rescue else None
    return keep


def alone(t):
    """A printed line with no lowercase letter and no run of capitals: a chapter numeral ('. . 3 . .') or an ornament row."""
    return bool(t.strip()) and not re.search(r'[a-z]|[A-Z]{2}', t)


def note_text(lines):
    t = re.sub(r'([a-z])- ([a-z])', r'\1\2', ' '.join(lines))  # rejoin a word hyphenated across the note's lines
    return '[Note: ' + t + ']'


def library_stamps(raw_pages, heads):
    """Short capital lines (a library's stamp) repeated on three or more pages below the top band of the page, where
    running heads sit, and that are not running heads."""
    c = collections.Counter()
    for height, ls in raw_pages:
        for l in ls:
            t = l['text']
            if l['y'] > 0.2 * height and len(t.split()) <= 6 and all_caps(t):
                c[norm_head(t)] += 1
    return {h for h, n in c.items() if n >= 3 and h and h not in heads and len(h) >= 8}


def all_caps(t):
    return sum(ch.isupper() for ch in t) > 0.7 * max(1, sum(ch.isalpha() for ch in t))


def is_stamp(text, stamps):
    n = norm_head(text)
    return all_caps(text) and len(n) >= 8 and any(difflib.SequenceMatcher(None, n, s).ratio() >= 0.85 for s in stamps)


def leaf_ranges(e):
    """The leaves scored, as [first, last] runs: `leafRanges` for a text made of several separate sections of one scan
    (December 11, 2026: a council's section from each of several places in one volume), else the one run."""
    return e.get('leafRanges') or [[e['firstLeaf'], e['lastLeaf']]]


def leaf_pos(e, leaf):
    """Index of a leaf in the pages the tool holds (the runs of leaf_ranges laid end to end)."""
    if not e.get('leafRanges'):
        return leaf - e['firstLeaf']
    pos = 0
    for a, b in leaf_ranges(e):
        if a <= leaf <= b:
            return pos + leaf - a
        pos += b - a + 1
    raise AssertionError((e['edition'], 'leaf outside the scored leaves', leaf))


def leaf_at(e, pos):
    """The leaf at an index in the pages the tool holds: the inverse of leaf_pos. With `leafRanges` the runs need not
    touch (Schroeder, December 19, 2026: leaves 450 to 459 lie between two runs), so first leaf plus index is wrong
    after the first gap."""
    for a, b in leaf_ranges(e):
        if pos <= b - a:
            return a + pos
        pos -= b - a + 1
    raise AssertionError((e['edition'], 'page index outside the scored leaves', pos))


def apply_hand_fixes(raw_pages, e):
    if os.environ.get('BIB_DROP_LINES'):  # a per-book list of printed running heads and scan noise to leave out (checked against the pages)
        D_ = json.load(open(os.environ['BIB_DROP_LINES'], encoding='utf-8'))
        for _, ls_ in raw_pages:
            ls_[:] = [l for l in ls_ if l.get('hand') or not (l['text'].strip() in D_['exact'] or any(re.search(r, l['text']) for r in D_['regex']))]
    for f in e.get('handFixes', []):
        lines = raw_pages[leaf_pos(e, f['leaf'])][1]
        hits = [l for l in lines if l['text'] == f['ocr']] or [l for l in lines if f['ocr'] in l['text']]
        assert len(hits) == 1 and hits[0]['text'].count(f['ocr']) == 1, (e['edition'], f, len(hits))
        if f['reading'] == '':
            assert hits[0]['text'] == f['ocr'], ('only a whole line may be dropped', f)
            lines.remove(hits[0])
        else:
            hits[0]['text'] = hits[0]['text'].replace(f['ocr'], f['reading'])
        hits[0]['hand'] = True  # checked on the page image: body() never drops it as a running head or noise
        if f['reading'] == f['ocr']:
            hits[0]['kept'] = True  # a keep mark: printed body text as read, never the start of a footnote
        if f.get('heading'):
            hits[0]['heading'] = True  # a heading set apart on the page (checked on the image): its own paragraph



def explode_newlines(lines):
    """A handFix may insert printed lines (an omission row of asterisks) by putting newlines in `reading`."""
    out = []
    for l in lines:
        if '\n' not in l['text']:
            out.append(l)
            continue
        for i, part in enumerate(l['text'].split('\n')):
            nl = dict(l)
            nl['text'] = part
            nl['y'] = l['y'] + i
            out.append(nl)
    return out


def verse_paras(raw_pages, e, heads, stamps, V):
    """Keep each printed verse line, and open a new stanza where the scan leaves a wider gap than about one and a half times the line spacing
    (or where a handFix inserted a blank line). Hyphenated run-overs and ordinary line-end hyphens are left as printed."""
    paras = []
    for height, ls in raw_pages:
        ls = [l for l in ls if not is_stamp(l['text'], stamps)]
        ls = body(ls, height, heads, keep_roman=True)  # no vocabulary: a Latin heading would look unread and be dropped as a rule
        if drop_stamps_on(e):
            ls = drop_scan_stamps(ls)
        ls = explode_newlines(ls)
        if not ls:
            continue
        solid = [l for l in ls if l['text'].strip()]
        gaps = [b['y'] - a['y'] for a, b in zip(solid, solid[1:]) if b['y'] > a['y']]
        step = statistics.median(gaps) if gaps else 20
        cur, prev = [], None
        for l in ls:
            if not l['text'].strip():
                if cur:
                    paras.append(cur)
                    cur = []
                prev = l
                continue
            if prev is not None and l['y'] - prev['y'] > 1.45 * step and cur:
                paras.append(cur)
                cur = []
            cur.append(l['text'])
            prev = l
        if cur:
            paras.append(cur)
    return bounded(paras, e)


def bounded(paras, e):
    """One article cut from shared pages (an encyclopedia entry, November 20, 2026): with `startsWith` and `endsWith` in
    the spec, keep the paragraphs from the first one that starts with the one through the first later one that ends
    with the other. Matching ignores runs of spaces; both must be found, or nothing is kept."""
    if not (e.get('startsWith') or e.get('endsWith')):
        return paras
    n = lambda t: re.sub(r'\s+', ' ', t).strip()
    a = next(i for i, p in enumerate(paras) if n(' '.join(p)).startswith(n(e['startsWith'])))
    b = next(i for i, p in enumerate(paras) if i >= a and n(' '.join(p)).endswith(n(e['endsWith'])))
    return paras[a:b + 1]


def hyphen_parts_ok(t, V, verified, lang):
    """A word with a hyphen inside is read only when every part is a word: a known word, a form checked on the page, or a word of the
    language (an elided l'/d' prefix is dropped). A line-end split that did not join ("Tindi-vidualisme") fails."""
    for x in t.split('-'):
        x = re.split("['\u2019]", re.sub(f"[^{LETTERS}'\u2019]", '', x))[-1]
        if not (len(x) < 2 or x in verified or known(x, V) or read_in_language(x, lang)):
            return False
    return True


def join_lines(p, V, lang=None):
    """One paragraph's OCR lines as one string: line-end hyphens and lost hyphens resolved by the vocabulary.
    Spec key rejoinLanguage (a language code): a joined word of that language also counts, accents kept."""
    text = ''
    for line in p:
        head = text.rsplit(' ', 1)[-1] if text else ''
        tail = line.split(' ', 1)[0]
        if text.endswith(HYPHENS) and line[:1].islower():
            joined = re.sub(r'[\W\d_]', '', re.split("['\u2019]", head)[-1] + tail) if lang else re.sub(r'[^A-Za-zæœ]', '', head + tail)
            text = text[:-1] + line if known(joined, V) or (lang and read_in_language(joined, lang)) else text[:-1] + '-' + line
        elif (head.isalpha() and (tc := re.sub(r"[^A-Za-z]+$", '', tail)).isalpha() and tc[:1].islower()
              and (not known(head, V) and not known(tc, V) and known(head + tc, V)
                   or V.get((head + tc).lower(), 0) >= 3 and (not known(head, V) or not known(tc, V)))):
            # OCR lost the line-end hyphen: neither half is a word and the whole is; or one half is not a word and the
            # whole is a common one ("imagina" / "tion", "per" / "formances"; November 21, 2026)
            text = text + line
        else:
            text = (text + ' ' + line).strip()
    return text


LANGS = ('lat', 'ita', 'fra', 'deu', 'spa', 'por', 'grc-translit', 'grc', 'heb')  # grc and heb: forms in Greek and Hebrew script


def foreign_sample(edition, lang, forms):
    """The random sample of distinct word forms to check against the page images: at least 10% of the forms and at least
    30 (or every form, if there are fewer), drawn with a seed made of the edition id and the language so anyone can
    draw the same sample again."""
    forms = sorted(set(forms))
    n = min(len(forms), max(30, math.ceil(0.1 * len(forms))))
    return sorted(random.Random(f'{edition}:{lang}').sample(forms, n))


def foreign_read(e):
    """Sample-verified foreign words (owner approval, November 22, 2026): a language's unread forms count as read when every
    form in the drawn sample was checked against the page images and found correct; if any sampled form was wrong,
    every form of that language must be checked by hand (`allChecked`) and only the correct ones count. Returns
    (set of forms read, record for the source record)."""
    read, rec = set(), {}
    for lang, d in (e.get('foreignWords') or {}).items():
        assert lang in LANGS, (e['edition'], lang, 'language must be one of', LANGS)
        forms = sorted(set(d['forms']))
        wrong = sorted(set(d.get('wrong', [])))
        sample = foreign_sample(e['edition'], lang, forms)
        if wrong or d.get('allChecked'):
            assert d.get('allChecked'), (e['edition'], lang, 'a wrong sampled form means every form must be checked by hand')
            assert set(wrong) <= set(forms), (e['edition'], lang)
            ok, result = [f for f in forms if f not in wrong], 'a sampled form was wrong, so every form was checked by hand'
        else:
            assert sorted(set(d.get('checked', []))) == sample, (e['edition'], lang, 'checked must be exactly the drawn sample')
            ok, result = forms, 'every sampled form correct'
        read |= set(ok)
        rec[lang] = {'forms': forms, 'sampleSize': len(sample), 'sample': sample, 'wrong': wrong, 'result': result,
                     'seed': f"{e['edition']}:{lang}"}
    return read, rec


def tesseract_workers():
    """Half the logical processors, between 4 and 8: the rest is left to the OCR server and whatever else runs."""
    return max(4, min(8, (os.cpu_count() or 8) // 2))


def ocr2_requests():
    """Pages asked of the OCR-2 server at once (UNLIMITED_OCR_CONCURRENCY). The documented server takes four."""
    return max(1, int(os.environ.get('UNLIMITED_OCR_CONCURRENCY', '4')))


def read_pages(e, objs, cache, client):
    """Fill the raw OCR-2 cache for every leaf that lacks it, several pages at once. Each page is still its own
    request, so what is asked and what is cached are the same as one at a time."""
    from concurrent.futures import ThreadPoolExecutor

    def one(o):
        img = page_image(e['ia'], o, cache, 1)
        path = Path(cache) / 'uocr' / e['ia'] / (img.stem + '.txt')
        if path.exists():
            return
        for attempt in range(3):
            try:
                raw = client.raw_for_images([img])
                break
            except (OSError, ValueError):
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))
        path.parent.mkdir(parents=True, exist_ok=True)
        write_whole(path, raw.encode('utf-8'))

    pool = ThreadPoolExecutor(ocr2_requests())
    try:
        for _ in pool.map(one, objs):
            pass
    finally:
        pool.shutdown(cancel_futures=True)  # after one page fails for good, do not ask for the rest


def ocr2_client(endpoint):
    from ocr.unlimited.client import UnlimitedOCRClient, UnlimitedOCRConfig
    return UnlimitedOCRClient(UnlimitedOCRConfig(endpoint=endpoint, page_window=1))


def edition_langs(e):
    """The non-English languages whose word lists choose_lines() may use for this edition (spec `language`, or secondOcr.langs of a -ne edition)."""
    allowed, _ = read_languages.allowed_languages(e)
    return [l for l in (allowed or ()) if l != 'en']


def second_ocr(e, objs, raw_pages, cache, V, verified):
    """Re-OCR each leaf's page image with Tesseract and let choose_lines() pick per line (spec `secondOcr`:
    {"engine": "tesseract", "langs": "eng+lat+ita", "scale": 1}). Images and Tesseract output are cached."""
    cfg = e['secondOcr']
    assert cfg.get('engine', 'tesseract') == 'tesseract', cfg
    langs, scale = cfg.get('langs', 'eng'), cfg.get('scale', 1)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(tesseract_workers()) as pool:
        tess = list(pool.map(lambda o: tesseract_lines(page_image(e['ia'], o, cache, scale), langs, int(o.get('width'))), objs))
    counts = collections.Counter()
    for i, (height, ls) in enumerate(raw_pages):
        chosen, c = choose_lines(ls, tess[i], V, verified, langs=edition_langs(e))
        raw_pages[i] = (height, chosen)
        counts += c
    return {'engine': tesseract_version(), 'langs': langs, 'scale': scale, 'lineChoices': dict(counts)}


_THIRD_CTX = None


def _third_ocr_page(task):
    from ocr.unlimited.postprocess import RUNNING, blocks_missing_text, lost_runs, take_blocks, page_lines as uocr_lines, parse as uocr_parse
    e, V, verified = _THIRD_CTX
    leaf, raw_path_s, width, obj_h, height, ls = task
    raw = Path(raw_path_s).read_text(encoding='utf-8')
    pages = uocr_parse(raw)
    lines = uocr_lines(pages[0] if pages else [], width, obj_h)
    if drop_stamps_on(e):
        lines = drop_scan_stamps(lines)
    inserts, read_all = [], lines
    there = 0
    ltext = None
    kept_d = (0, 0, 0)
    not_blank = leaf not in e.get('blankLeaves', [])
    if not_blank:
        there = sum(count_words(l['text']) for l in lines if l.get('label') not in RUNNING)
        ltext = (leaf, words_key(' '.join(l['text'] for l in lines if l.get('label') not in RUNNING)))
        if e.get('keepOcr2Only'):
            missing = blocks_missing_text(ls, lines)
            stay, inserts = take_blocks(ls, lines, missing)
            if inserts:
                kept_d = (len(missing), len(ls) - len(stay),
                          sum(len(WORD.findall(l['text'])) for _, new in inserts for l in new)
                          - sum(len(WORD.findall(l['text'])) for l in ls) + sum(len(WORD.findall(l['text'])) for l in stay))
                ls, lines = stay, [l for l in lines if l['block'] not in missing]
    chosen, c = choose_lines(ls, lines, V, verified, engine='unlimited-ocr', langs=edition_langs(e))
    for at, new in reversed(inserts):  # from the end, so earlier positions stay right
        chosen[at:at] = new
    if os.environ.get('BIB_SUBS'):  # readings from two blind readers of the page crop, applied to the engine's own text (never new words from a model)
        for sub_ in json.load(open(os.environ['BIB_SUBS'], encoding='utf-8')):
            for l_ in chosen:
                if sub_[0] in l_['text']:
                    l_['text'] = l_['text'].replace(sub_[0], sub_[1]); l_['hand'] = True
    is_short = False
    is_lost = False
    if not_blank:
        have = sum(count_words(l['text']) for l in chosen)
        if there - have >= 20 and have < 0.9 * there:
            is_short = True
        if lost_runs(chosen, read_all):
            is_lost = True
    return height, chosen, c.get('unlimited-ocr', 0), kept_d, there, ltext, is_short, is_lost


CLEAN_DENSITY = 0.6  # a leaf is clean only with at least this share of the edition's median words per non-empty leaf


def clean_leaves(e, raw_pages, V, verified):
    """Leaves the Unlimited-OCR-2 pass can skip (--unlimited-dirty-only): after the second OCR the chosen lines have no unread word in
    the edition's languages, and the leaf has normal density (CLEAN_DENSITY of the median words of the non-empty leaves), so a page
    where a block was dropped, or that is short, still goes to OCR-2. Blank leaves (checked on the image) are skipped too.
    Returns ({index: words}, {index of a blank leaf}, median)."""
    langs = edition_langs(e)
    counts = []
    for i, (_, ls) in enumerate(raw_pages):
        counts.append(sum(count_words(l['text']) for l in ls))
    full = sorted(c for c in counts if c)
    median = statistics.median(full) if full else 0
    blank = {i for i in range(len(raw_pages)) if e.get('firstLeaf', 0) + i in e.get('blankLeaves', [])}
    clean = {}
    for i, (_, ls) in enumerate(raw_pages):
        if i in blank or not counts[i] or counts[i] < CLEAN_DENSITY * median:
            continue
        if sum(unread(l['text'], V, verified, langs) for l in ls) == 0:
            clean[i] = counts[i]
    return clean, blank, median


def third_ocr(e, objs, raw_pages, cache, V, verified, endpoint, client=None, dirty_only=False):
    """Optional third engine, off by default: Baidu's Unlimited-OCR-2 served by SGLang at `endpoint`
    (tools/ocr/unlimited/), chosen per line by the same rule as Tesseract (choose_lines). Runs only when the command line
    gives --unlimited-ocr and --unlimited-endpoint; never in validate, build, or CI. Each leaf's page image is sent as a
    one-page request and the raw layout output is cached; each block is cut back into the printed lines it covers. Like every engine,
    its readings still need page-image verification before anything is hosted."""
    global _THIRD_CTX
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    client = client or ocr2_client(endpoint)
    clean, blank, median = {}, set(), 0
    if dirty_only and e.get('keepOcr2Only'):
        print(f"WARNING {e['edition']}: --unlimited-dirty-only is ignored: keepOcr2Only needs OCR-2's reading of every leaf.", file=sys.stderr)
        dirty_only = False
    if dirty_only:
        clean, blank, median = clean_leaves(e, raw_pages, V, verified)
    skip = set(clean) | blank
    read_pages(e, [o for i, o in enumerate(objs) if i not in skip], cache, client)
    tasks = []
    for i, o in enumerate(objs):
        if i in skip:
            continue
        leaf = e.get('firstLeaf', 0) + i
        img = page_image(e['ia'], o, cache, 1)
        raw_path = Path(cache) / 'uocr' / e['ia'] / (img.stem + '.txt')
        height, ls = raw_pages[i]
        tasks.append((leaf, str(raw_path), int(o.get('width')), int(o.get('height') or 3000), height, ls))
    _THIRD_CTX = (e, V, verified)
    try:
        workers = min(12, os.cpu_count() or 4)
        if len(tasks) >= 8 and workers > 1 and 'fork' in multiprocessing.get_all_start_methods():
            ctx = multiprocessing.get_context('fork')
            with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as pool:
                results = list(pool.map(_third_ocr_page, tasks, chunksize=max(1, len(tasks) // (workers * 4))))
        else:
            results = [_third_ocr_page(t) for t in tasks]
    finally:
        _THIRD_CTX = None
    if skip:  # a skipped leaf keeps its chosen lines; its own words stand in for OCR-2's count, so it adds no gap to completeness()
        it = iter(results)
        full = []
        for i in range(len(objs)):
            if i in blank:
                full.append((raw_pages[i][0], raw_pages[i][1], 0, (0, 0, 0), 0, None, False, False))
            elif i in clean:
                height, ls = raw_pages[i]
                text = ' '.join(l['text'] for l in ls)
                full.append((height, ls, 0, (0, 0, 0), clean[i], (e.get('firstLeaf', 0) + i, words_key(text)), False, False))
            else:
                full.append(next(it))
        results = full
    counts = collections.Counter()
    kept, total, short, leaf_text, lost_text = collections.Counter(), 0, [], [], []
    order_bad = []
    for i, (height, chosen, u_cnt, kept_d, there, ltext, is_short, is_lost) in enumerate(results):
        leaf = e.get('firstLeaf', 0) + i
        raw_pages[i] = (height, chosen)
        if (os.environ.get('BIB_ORDER') != '0'):  # order check: lines of a one-column page that run against the page position
            g_ = [l for l in chosen if 'top' in l and 'x2' in l and len(l.get('text', '')) > 4]
            if len(g_) > 3:
                colp_ = sum(1 for p_, a_ in enumerate(g_) for b_ in g_[p_ + 1:]
                            if min(a_['y'], b_['y']) - max(a_['top'], b_['top']) > 0.5 * min(a_['h'], b_['h']) and (a_['x2'] < b_['x'] or b_['x2'] < a_['x']))
                if colp_ < 4 and any(b_['top'] < a_['top'] - 1.2 * max(a_['h'], b_['h']) for a_, b_ in zip(g_, g_[1:])):
                    order_bad.append(leaf)
        counts['unlimited-ocr'] += u_cnt
        if kept_d != (0, 0, 0):
            kept['blocks'] += kept_d[0]
            kept['linesReplaced'] += kept_d[1]
            kept['wordsAdded'] += kept_d[2]
        if ltext is not None:
            total += there
            leaf_text.append(ltext)
        if is_short:
            short.append(leaf)
        if is_lost:
            lost_text.append(leaf)
    sent = {'dirtyOnly': True, 'pagesSentToOcr2': len(objs) - len(skip), 'pagesSkippedClean': len(clean), 'pagesSkippedBlank': len(blank),
            'cleanDensityMin': CLEAN_DENSITY, 'medianLeafWords': median} if dirty_only else {}
    return {'engine': 'unlimited-ocr-2 (SGLang, OpenAI-compatible API)', 'lineChoices': dict(counts), **sent,
            **({'keptOnly': {k: kept[k] for k in ('blocks', 'linesReplaced', 'wordsAdded')}} if e.get('keepOcr2Only') else {}),
            'completeness': {'ocr2Words': total, 'shortLeaves': short, 'leavesLostText': lost_text, 'leafText': leaf_text, 'leavesOutOfOrder': order_bad}}


def count_words(text):
    """The words the gate counts: Latin-letter words and Greek and Hebrew ones."""
    return len(WORD.findall(text)) + len(SCRIPT_ANY.findall(text))


def words_key(text):
    return [k for k in (re.sub(r'[^a-z0-9]', '', w.lower()) for w in text.split()) if k]


def lost_words(leaf_words, output_key, window=30, trigrams=None):
    """The most words of any stretch of `window` words of a leaf that the output does not have (a word counts as present
    when it stands in the output with its neighbours, three in a row)."""
    there = [False] * len(leaf_words)
    for i in range(len(leaf_words) - 2):
        tri = ''.join(leaf_words[i:i + 3])
        if (trigrams is not None and tri in trigrams) or tri in output_key:
            there[i:i + 3] = [True] * 3
    return max((there[i:i + window].count(False) for i in range(max(1, len(there) - window + 1))), default=0)


PAGE_GAP = 70  # words: the longest stretch of one leaf's reading that may be absent from the output unexplained
PAGE_GAP_LOST = 60  # of those, how many must be absent (running heads and a stray margin word do not make a passage)


def loop_run(words, longest_period=40):
    """The longest stretch of words that only repeats itself: w[i] == w[i + p] without a break, for some period p up to
    `longest_period` ("I I I I", "the first of the first of", or one sentence over and over: OCR-2 gave a sentence of
    Bonaventure 529 times). A genealogy ("which was the son of Amos, which was the son of
    Naum") breaks at every name, so it is no loop."""
    best = 0
    for p in range(1, longest_period + 1):
        run = 0
        for i in range(len(words) - p):
            run = run + 1 if words[i] == words[i + p] else 0
            if run > best:
                best = run
    return best


def counting_run(words):
    """The longest run of bare numbers in a row (OCR-2 on a preface page, December 30, 2026: "637 638 639 640 ..." for 700 words)."""
    best = run = 0
    for w in words:
        run = run + 1 if w.isdigit() else 0
        best = max(best, run)
    return best


LOOP_RUN = 40  # words of pure repetition, or of bare numbers in a row, that make a reading (or the output) a loop


def looping(words, least=LOOP_RUN):
    """True when a reading holds a loop: `least` words or more that only repeat themselves, or that many bare numbers in a row
    (OCR-2 on December 29, 2026: "I" 3,632 times; "S. M. W. K. R. Y." 663 times). Twenty "Amen"s are not a loop."""
    return len(words) > least and (loop_run(words) >= least or counting_run(words) >= least)


def page_faults(e, readings, out):
    """Leaves that must fail the read gate whatever the book's average (December 30, 2026: Scheeben's Manual, volume 2, was
    scheduled with all of printed page 232 absent, and 633 pages in books that passed had a looped or empty OCR-2 reading).
    readings: {engine: [(leaf, words_key of that engine's reading)]}. A leaf is at fault when
      'missing': an engine read a passage there, PAGE_GAP words long, of which PAGE_GAP_LOST or more are not in the output;
      'loop': the output itself holds a loop (the looped reading was used). Its leaf is the first whose reading loops, or -1.
    A reading that holds a loop is never a witness for 'missing', and a looped reading alone is no fault: tried on the PC over
    495 books on December 30, 2026, such leaves were blank pages and plates the engine had filled with repetition, while the
    output was sound. Bare numbers are not counted as lost words. Leaves the spec explains are left out: blankLeaves, omitted
    leaves, and acceptedPageFaults (checked on the page image: an index, an advertisement, a table). No check is made where
    the text is cut on purpose (startsWith, endsWith, canonsOnly), as in completeness()."""
    if any(e.get(k) for k in ('startsWith', 'endsWith', 'canonsOnly')):
        return []
    skip = set(e.get('blankLeaves', [])) | set(e.get('acceptedPageFaults', []))
    for o in e.get('omitted', []):
        if isinstance(o, dict) and isinstance(o.get('leaves'), list) and len(o['leaves']) == 2:
            skip.update(range(o['leaves'][0], o['leaves'][1] + 1))
    out_words = words_key(' '.join(out))
    trigrams = {a + b + c for a, b, c in zip(out_words, out_words[1:], out_words[2:])}
    by_leaf = collections.defaultdict(dict)
    for engine, leaves in readings.items():
        for leaf, words in leaves or []:
            by_leaf[leaf][engine] = words
    faults = []
    for leaf in sorted(by_leaf):
        if leaf in skip:
            continue
        loops = {k for k, w in by_leaf[leaf].items() if looping(w)}
        sound = {k: w for k, w in by_leaf[leaf].items() if k not in loops}
        hit = None
        for engine, w in sorted(sound.items()):
            w = [x for x in w if not x.isdigit()]  # page, verse and note numbers are not the passage
            if len(w) >= PAGE_GAP_LOST:
                lost = lost_words(w, '', window=PAGE_GAP, trigrams=trigrams)
                if lost >= PAGE_GAP_LOST:
                    hit = {'leaf': leaf, 'kind': 'missing', 'engine': engine, 'words': lost}
                    break
        if hit:
            faults.append(hit)
    if loop_run(out_words) >= LOOP_RUN:  # numbers in a row are not judged in the output: an index or a table has them
        first = next((leaf for leaf in sorted(by_leaf) if any(looping(w) for w in by_leaf[leaf].values())), -1)
        faults.append({'leaf': first, 'kind': 'loop', 'engine': 'output', 'words': loop_run(out_words)})
    return faults


def completeness(e, words, report, out=()):
    """Report only, never part of the gate: how the output's word count compares with what OCR-2 read on the scored pages.
    Text cut on purpose (startsWith, endsWith, canonsOnly) makes the comparison meaningless, so none is made then."""
    leaves = report.pop('leafText', [])
    if any(e.get(k) for k in ('startsWith', 'endsWith', 'canonsOnly')) or not report['ocr2Words']:
        return
    ratio = round(words / report['ocr2Words'], 4)
    out_words = words_key(' '.join(out))
    key = ''.join(out_words)
    trigrams = {a + b + c for a, b, c in zip(out_words, out_words[1:], out_words[2:])}
    lost = [leaf for leaf, text in leaves if len(text) >= 20 and lost_words(text, key, trigrams=trigrams) >= 20]  # a passage gone, however full the rest is
    report.update(outputWords=words, ratio=ratio, leavesMissingRuns=lost)
    if ratio < 0.97 or report['shortLeaves'] or lost or report.get('leavesLostText'):
        print(f"WARNING {e['edition']}: the output has {words} words, OCR-2 read {report['ocr2Words']} ({ratio:.1%}); "
              f"leaves with much less text than OCR-2: {report['shortLeaves'] or 'none'}; leaves with 20 or more words of "
              f"OCR-2's text missing from the output: {lost or 'none'}; leaves where OCR-2 read a run of words that the chosen "
              f"lines do not have: {report.get('leavesLostText') or 'none'}. Check them against the scan "
              f"(spec key keepOcr2Only keeps lines that only OCR-2 has).", file=sys.stderr)


# The Google logo as OCR reads it: "L^ooQle", "kjOOQle", "wooqIc", "CjOO^Ic", or the word itself
LOGO = r'(?:[oO0]{2}[\^gqGQ]{1,2}[lI]?[ecCE]|[Gg][oOaA0]{2}g[lI][ec]|OOQ)'


def drop_stamps_on(e):
    """Scan stamps are dropped (after the footnotes are found) unless the spec says dropScanStamps false or BIB_ORDER=0."""
    if 'dropScanStamps' in e:
        return bool(e['dropScanStamps'])
    return os.environ.get('BIB_ORDER') != '0'


def strip_scan_stamp(text):
    """The line without a scanner's "Digitized by Google" stamp ('' when the line was only the stamp), or unchanged.
    Only the stamp's own words are ever cut from a line with other text."""
    words = [w for w in text.split() if re.search('[A-Za-z]', w)]
    alone = ''.join(words)
    if words and len(words) <= 2 and (re.fullmatch(r'\W*\w{0,3}\W?' + LOGO + r'\w{0,3}\W*', alone)
                                      or difflib.SequenceMatcher(None, re.sub('[^a-z]', '', alone.lower()), 'google').ratio() >= 0.8):
        return ''  # the stamp set as two lines: the logo on its own
    for m in re.finditer(r'([A-Za-z0-9!|]{7,11})[^A-Za-z0-9]{0,3}by(?![a-z])', text):
        word = m.group(1).lower()
        logo = re.compile(r'[^A-Za-z0-9]{0,3}(?:[A-Za-z]{1,3}[ .^]{1,2})?(?:\S{0,4}?' + LOGO + r'\S{0,3}|Google\S{0,2})').match(text, m.end())
        # without the logo after it, the word must end as "digitized" does: "dignified by" is body text
        if difflib.SequenceMatcher(None, word, 'digitized').ratio() < 0.75 or not (logo or re.search('[zs2][ec]d$', word)):
            continue
        before, after = text[:m.start()], text[logo.end() if logo else m.end():]
        if not re.search('[A-Za-z0-9]', before):
            before = ''
            if len(re.sub('[^A-Za-z0-9]', '', after)) <= (2 if logo else 8):  # nothing left but a logo read as noise
                return ''
        return ' '.join((before + ' ' + after).split())
    return text


def drop_scan_stamps(lines, found=None):
    """strip_scan_stamp() over a page's lines; `found` collects what was dropped and cut."""
    out = []
    for l in lines:
        text = strip_scan_stamp(l['text'])
        if text != l['text']:
            if found is not None:
                found['cut' if text else 'dropped'].append(l['text'])
            if not text:
                continue
            l = dict(l, text=text)
        out.append(l)
    return out


def build(e, cache, V, unlimited=None, dirty_only=False):
    xml, meta = fetch(e['ia'], cache)
    ortho = set_orthography(e)
    root = ET.fromstring(xml)
    allobjs = root.findall('.//OBJECT')
    objs = [o for a, b in leaf_ranges(e) for o in allobjs[a:b + 1]]
    raw_pages = [(int(o.get('height') or 3000), page_lines(o)) for o in objs]
    for leaf in e.get('blankLeaves', []):  # checked on the page image: no print, only show-through or a tissue guard
        assert any(x <= leaf <= y for x, y in leaf_ranges(e)), (e['edition'], 'blankLeaves must lie inside the scored range', leaf)
        k = leaf_pos(e, leaf)
        raw_pages[k] = (raw_pages[k][0], [])
    # the archive's own reading of each leaf, before any other engine has a say: the witness for page_faults()
    arch_leaves = [(e.get('firstLeaf', 0) + i, words_key(' '.join(l['text'] for l in ls))) for i, (_, ls) in enumerate(raw_pages)] \
        if not e.get('leafRanges') else []
    stamps_found = {'dropped': [], 'cut': []}
    foreign, foreign_rec = foreign_read(e)
    verified = set(e.get('verifiedWords', [])) | foreign | read_set(e)  # a hand fix's Greek or Hebrew reading was checked on the image
    hyphen_check = e.get('checkHyphens', True)  # on for new reads; false reproduces the scores made before 22 December 2026
    verified |= {norm_word(w) for w in verified if SCRIPT_ANY.search(w)}
    # the graphics card reads ahead while the processor runs Tesseract; third_ocr() then finds the pages cached
    ahead = None
    if unlimited and e.get('secondOcr') and not dirty_only:  # dirty-only waits for the second OCR to say which leaves need the graphics card
        from concurrent.futures import ThreadPoolExecutor
        reader = ThreadPoolExecutor(1)
        ahead = reader.submit(read_pages, e, objs, cache, ocr2_client(unlimited))
        reader.shutdown(wait=False)
    allowed, allowed_src = read_languages.allowed_languages(e)
    info = {'language': ({'allowed': allowed, 'source': allowed_src} if allowed else None), 'orthography': ortho, 'longSTokens': 0,
        'foreignWords': foreign_rec, 'secondOcr': second_ocr(e, objs, raw_pages, cache, V, verified) if e.get('secondOcr') else None,
        'unread': collections.Counter(),
        'languages': collections.defaultdict(lambda: {'words': 0, 'unread': 0, 'readByList': 0, 'forms': collections.Counter()})}
    if unlimited:  # optional third engine: only with --unlimited-ocr and --unlimited-endpoint (off by default)
        if ahead:
            ahead.result()
        info['thirdOcr'] = third_ocr(e, objs, raw_pages, cache, V, verified, unlimited, dirty_only=dirty_only)
    if drop_stamps_on(e):
        # only counted here: they are taken out after body() has judged the page foot, or a footnote's short last line
        # becomes the bottom line and goes as a running foot (Trent, Dolman 1848, December 12, 2026)
        for _, ls in raw_pages:
            drop_scan_stamps(ls, stamps_found)
        info['scanStamps'] = {'linesDropped': len(stamps_found['dropped']), 'cutFromLines': stamps_found['cut']}
    apply_hand_fixes(raw_pages, e)
    global RECUR
    # how often each form stands in the lines of this book: a form that recurs and is commoner than the word it would be
    # repaired to is the book's own spelling (Barcelone, a Latin abbreviation "D. Thom."), not an OCR slip
    RECUR = collections.Counter(re.sub(r"^[^\w]+|[^\w]+$", '', t).lower() for _, ls_ in raw_pages for l in ls_ for t in l['text'].split())
    firsts = collections.Counter(norm_head(ls[0]['text']) for _, ls in raw_pages if ls and len(ls[0]['text']) < 70)
    heads = {h for h, n in firsts.items() if n >= 3 and h}
    # keepRepeatedCapitals: a volume of several works repeats its own headings ("CANON III."), which are not a library's stamp
    stamps = set() if e.get('keepRepeatedCapitals') else library_stamps(raw_pages, heads)
    paras, corrections, flagged, pending = [], [], [], []
    cur, prev_end = [], ''
    def prose_paras(pages, first_leaf=None):
        """Paragraphs, footnotes, and headings for a run of prose pages (the default layout)."""
        paras, pending = [], []
        cur, prev_end = [], ''

        def close(par):
            paras.append(par)
            while pending:  # a page's footnotes follow the paragraph that was running on that page
                paras.append([note_text(pending.pop(0))])
        dropped_body = info.setdefault('droppedBodyLines', [])
        dropped_heads = info.setdefault('droppedHeadings', [])
        for n_page, (height, ls) in enumerate(pages):
            raw_ls = ls
            ls = [l for l in ls if not is_stamp(l['text'], stamps)]
            all_ls = ls
            ls = body(ls, height, heads, V)
            for gone in dropped_division_heads(raw_ls, ls):
                dropped_heads.append([leaf_at(e, n_page), gone.strip()[:40]])
            for gone in dropped_body_lines(all_ls, ls, heads):
                dropped_body.append([leaf_at(e, n_page), gone[:70]])
            if canons and canons.rescue:  # a heading at the top of a page can look like a running head to body(): put it back
                ls = [l for l in all_ls if any(l is k for k in ls) or canons.rescue.match(l['text'].strip())]
            if drop_stamps_on(e):
                ls = drop_scan_stamps(ls)
            ls = explode_newlines(ls)  # a handFix reading with a newline restores a printed line the OCR lost (a numeral above a title)
            if notes_off(e, leaf_at(e, n_page)):  # a decree set in smaller type is not a footnote (Trent, Session XXI, chapter VI)
                ls, notes = ls, []
            elif canons:  # canons and decrees only: the history, commentary, summaries, and footnotes are not part of this text
                ls, notes = canons(leaf_at(e, n_page), ls, height), []  # split_notes would take a canon set in smaller type for notes
            else:
                ls, notes = split_notes(ls, height)
            if not ls:
                pending.extend(notes)
                continue
            margin = statistics.median(l['x'] for l in ls)
            # Two-column pages (an encyclopedia, November 20, 2026): a line set higher than the one before it starts the
            # next column. The OCR opens a new paragraph there, but the text runs on unless the line is indented.
            wide = [l['x'] for l in ls if len(l['text']) > 30]
            two_col = bool(wide) and max(wide) - min(wide) > 300
            prev_y = None
            prev_solo = False
            prev_head = False
            for k, l in enumerate(ls):
                col_top = two_col and prev_y is not None and l['y'] < prev_y - 3 * l['h']
                prev_y = l['y']
                if col_top:
                    left = min(x['x'] for x in ls if abs(x['x'] - l['x']) < 120)
                    indent = l['x'] > left + 25 and not prev_end.endswith('-')
                    sentence_end = bool(re.search(r'[.!?:;"”’)]\s*[\d*°†‡§]{0,2}$', prev_end))
                    heading = l['text'].isupper() and len(l['text'].split()) <= 10 and not prev_end.endswith('-')
                    if cur and (heading or (indent and sentence_end)):
                        close(cur); cur = []
                    cur.append(l['text']); prev_end = l['text']
                    continue
                # on a two-column page the indent is measured from the line's own column
                left = min(x['x'] for x in ls if abs(x['x'] - l['x']) < 120) if two_col else margin
                indent = l['x'] > left + 25 and not prev_end.endswith('-')
                sentence_end = bool(re.search(r'[.!?:;"”’)]\s*[\d*°†‡§]{0,2}$', prev_end))  # a note mark may follow
                heading = l['text'].isupper() and len(l['text'].split()) <= 10 and not prev_end.endswith('-')
                # a chapter numeral or an ornament row restored by hand stands alone, as printed
                solo = l.get('hand') and alone(l['text'])
                new = cur and (heading or solo or l.get('heading') or prev_head or (l['paraStart'] and sentence_end) or (indent and sentence_end)
                               or (cur and cur[-1].isupper() and len(cur[-1].split()) <= 10) or (cur and alone(cur[-1]) and prev_solo))
                if new:
                    close(cur); cur = []
                cur.append(l['text']); prev_end = l['text']; prev_solo = bool(solo); prev_head = bool(l.get('heading'))
            pending.extend(notes)
        if cur:
            close(cur)
        while pending:  # notes on the last pages
            paras.append([note_text(pending.pop(0))])
        return paras

    canons = canon_filter(e['canonsOnly']) if e.get('canonsOnly') else None
    ranges = e.get('verseLeaves')  # per-leaf verse layout (Meyer, November 23, 2026): [[first, last], ...] leaves in verse
    if e.get('layout') == 'verse':
        paras = verse_paras(raw_pages, e, heads, stamps, V)
        kinds = [True] * len(paras)
    elif ranges:
        assert not e.get('startsWith') and not e.get('endsWith'), 'verseLeaves with an article cut is not supported'
        in_verse = lambda k: any(a <= e['firstLeaf'] + k <= b for a, b in ranges)
        paras, kinds, k = [], [], 0
        while k < len(raw_pages):  # consecutive leaves of one kind form a run; a paragraph never crosses a run edge
            j = k
            while j < len(raw_pages) and in_verse(j) == in_verse(k):
                j += 1
            run = verse_paras(raw_pages[k:j], {'dropScanStamps': drop_stamps_on(e)}, heads, stamps, V) if in_verse(k) else prose_paras(raw_pages[k:j])
            paras += run
            kinds += [in_verse(k)] * len(run)
            k = j
    else:
        paras = bounded(prose_paras(raw_pages, e['firstLeaf']), e)
        kinds = [False] * len(paras)
    out = []
    hint = read_languages.hint_language(e)

    def score_line(line, bad):
        toks = []
        parts = line.split(' ')
        langs = read_languages.assign([re.sub(f"[^{LETTERS}]", '', t) or '_' for t in parts], default=hint, allowed=allowed)  # the language of each word, by its neighbours; the spec's ocrHints language where none wins
        for t, lang in zip(parts, langs):
            stem = re.sub(r"^[^\w]+|[^\w]+$", '', t)
            nwords = len(WORD.findall(t))
            L = info['languages'][lang]
            L['words'] += nwords
            if stem in verified:
                toks.append(t)
                continue  # checked against the page image: do not auto-repair (vilia must not become villa)
            for w in SCRIPT_ANY.findall(t):  # Greek and Hebrew: unread unless checked on the image or a word of the hosted texts
                if not script_read(w, V, verified):
                    bad.append(w)
                    info['unread'][w] += 1
            if hyphen_check and re.search(f"[{LETTERS}]-[{LETTERS}]", t):
                # a word with a hyphen inside is checked part by part (new reads; spec key checkHyphens false keeps the old rule)
                if not hyphen_parts_ok(t, V, verified, e.get('rejoinLanguage') or lang):
                    form = re.sub(r"^[^\w]+|[^\w]+$", '', t)
                    bad.append(t)
                    info['unread'][form] += 1
                    L['unread'] += 1
                    L['forms'][form] += 1
                toks.append(t)
                continue
            m = re.match(f"^[^{LETTERS}]*([{LETTERS}][{LETTERS}0-9'*]*?)[^{LETTERS}]*$", t)
            if m and not known(m.group(1), V) and read_in_language(m.group(1), lang):
                L['readByList'] += 1
                toks.append(t)
                continue  # a word of this passage's language list
            if LONG_S in t:
                info['longSTokens'] += 1  # looked up with the long s as s; the text keeps it
            f, ch = repair(t, V, allowed)
            if isinstance(ch, tuple):
                corrections.append({'ocr': ch[0], 'reading': ch[1]})
            elif ch == 'unknown':
                bad.append(t)
                form = re.sub(r"^[^\w]+|[^\w]+$", '', t)
                info['unread'][form] += 1
                L['unread'] += 1
                L['forms'][form] += 1
            toks.append(f)
        return ' '.join(toks)

    # opt-in (spec key rejoinVerified): a name the person checked against the page counts as known when a hyphen at a
    # line end is resolved, so "Clo-" / "dia" joins to Clodia (December 11, 2026)
    VJ = {**V, **{re.sub(r"[^a-zæœ]", "", w.lower()): 1 for w in verified}} if e.get("rejoinVerified") else V
    for p, verse in zip(paras, kinds):
        bad = []
        if verse:
            out.append('\n'.join(score_line(line, bad) for line in p))
        else:
            text = join_lines(p, VJ, e.get('rejoinLanguage'))
            text = re.sub(r'\s+([,;:.!?])', r'\1', re.sub(r'\s+', ' ', text))
            text, nj = re.subn(r'(?<=[A-Za-z]) j(?= [a-z])', ';', text)  # a semicolon the OCR read as a lone "j"
            corrections.extend({'ocr': 'j', 'reading': ';'} for _ in range(nj))
            if os.environ.get('BIB_SUBS'):  # the same per-book readings, applied after lines are joined (a word split in two pieces across a line end)
                for old_, new_ in json.load(open(os.environ['BIB_SUBS'], encoding='utf-8')):
                    text = text.replace(old_, new_)
            text = score_line(text, bad)
            out.append(text)
        if bad:  # the first 8 unread words are listed; n counts them all (a cap here once hid unread words)
            flagged.append({'block': len(out) - 1, 'words': bad[:8], **({'n': len(bad)} if len(bad) > 8 else {})})
    words = sum(count_words(p) for p in out)
    faults = page_faults(e, {'archive': arch_leaves, 'ocr2': (info.get('thirdOcr') or {}).get('completeness', {}).get('leafText', [])}, out)
    if faults:
        info['pageFaults'] = faults
        print(f"WARNING {e['edition']}: {len(faults)} leaves fail the page check (an engine read a passage that the output does not "
              f"have, or an engine's reading is a loop): {[(f['leaf'], f['kind'], f['engine']) for f in faults][:30]}. Check each against "
              f"the scan; a leaf that is right as it stands is listed in the spec key acceptedPageFaults.", file=sys.stderr)
    if info.get('thirdOcr'):
        completeness(e, words, info['thirdOcr']['completeness'], out)
    unknown = sum(f.get('n', len(f['words'])) for f in flagged)
    info['scripts'] = script_report(out, V, verified, e.get('disclosedUncertain'))
    gone = info.get('droppedBodyLines', [])
    if gone:
        print(f"WARNING {e['edition']}: {len(gone)} lines that look like body text were taken out as a running head or page number, "
              f"on leaves {sorted({x[0] for x in gone})[:40]} (first: {gone[0][1]!r}). Check them against the scan; a line that is text "
              f"is put back with a handFix whose reading equals its ocr.", file=sys.stderr)
    gone = info.get('droppedHeadings', [])
    gone = not_running_heads(gone)
    info['droppedHeadings'] = gone
    if gone:
        print(f"WARNING {e['edition']}: {len(gone)} lines that read as a division heading (e.g. {gone[0][1]!r}) were taken out as a running "
              f"head or library stamp, on leaves {sorted({x[0] for x in gone})[:40]}. A heading that repeats through the book is dropped "
              f"this way. Check the scan: a heading that is printed is kept with a handFix (heading: true, reading equal to its ocr) and "
              f"the spec key keepRepeatedCapitals.", file=sys.stderr)
    return out, corrections, flagged, words, unknown, meta, xml, info


def later_printing(e):
    """For a pd-date edition: None when the printing year itself is public domain by date. For a later printing, the
    first-publication year that makes it so (Queen of Seven Swords: 1933 printing, first published 1926; December 12,
    2026), taken only from a `firstPublished` that is a bare year, or a year and a parenthesis with no digits; anything
    else fails closed. Only the work's own text is covered: what the later printing added (a new preface, notes) is not,
    so the spec's `note` must say it was checked as absent or left out."""
    year = int(e['year'])
    if pd_by_date(year):
        return None
    m = re.fullmatch(r'(\d{4})(?: \([^()\d]*\))?', str(e.get('firstPublished') or ''))
    first = int(m.group(1)) if m else None
    assert first is not None and first <= year and pd_by_date(first), \
        (e['edition'], f'a {year} printing is pd-date only if firstPublished is a plain first-publication year that is public domain')
    assert e.get('note'), (e['edition'], 'a later printing needs a note: say that what it added is absent or left out')
    return first


NOTE_RE = re.compile(r"\[Editor’s note ([A-Za-z0-9-]+): ([^\]]*)\]")
NOTE_WITH_WORD = re.compile(r"\S+ ?\[Editor’s note [A-Za-z0-9-]+: [^\]]*\]")
_CORE = re.compile(r"^[^\w]+|[^\w]+$")


def disclosed_notes(entries, text):
    """Disclosed-uncertain words (owner approval, December 16, 2026). An entry {word, leaf, footnote, readings} is accepted only if
    the text prints, once, "WORD [Editor’s note ID: ... uncertain in the scan; the readings differ: X / Y ...]" with the word
    right before the note, the id the entry names, and every reading of the entry quoted exactly in the note. Returns
    (text with the accepted notes cut out, so the readings they quote are not scored, Counter of accepted words, problems).
    A word with no such footnote, or a footnote that does not match, is not accepted and stays unread."""
    notes = {}
    for m in re.finditer(r"(\S+) ?" + NOTE_RE.pattern, text):
        notes.setdefault(m.group(2), []).append(m)
    ok, words, problems = [], collections.Counter(), []
    for en in entries or []:
        w, nid, rd = en.get('word'), str(en.get('footnote', '')), en.get('readings') or []
        why = None
        if not (w and nid and en.get('leaf') is not None):
            why = 'needs word, leaf and footnote'
        elif len(notes.get(nid, [])) != 1:
            why = f'footnote {nid} is printed {len(notes.get(nid, []))} times, not once'
        else:
            m = notes[nid][0]
            body = m.group(3)
            if _CORE.sub('', m.group(1)) != w:
                why = f'footnote {nid} does not follow the word {w}'
            elif 'uncertain in the scan' not in body or 'the readings differ' not in body:
                why = f'footnote {nid} does not say the scan is uncertain and the readings differ'
            elif len(set(rd)) < 2 or any(r not in body for r in rd):
                why = f'footnote {nid} does not quote at least two differing readings exactly'
        if why:
            problems.append({'word': w, 'footnote': nid, 'why': why})
        else:
            ok.append(notes[nid][0])
            words[w] += 1
    for m in sorted(ok, key=lambda m: -m.start()):
        text = text[:m.start() + len(m.group(1))] + text[m.end():]
    return text, words, problems


def script_report(paras, V, read, disclosed=None):
    """Words and unread words per script (owner decision, December 11, 2026): the Latin alphabet (every word of English, Latin,
    Italian, French, German, and transliterated Greek), then Greek and Hebrew. A Greek or Hebrew word is unread unless
    script_read() says a person checked it on the page image or the proofread hosted texts have it."""
    text = '\n'.join(paras)
    text, disc, _ = disclosed_notes(disclosed, text)  # accepted footnotes: their quoted readings are not scored
    stripped = SCRIPT_ANY.sub(' ', text)
    latin_words = len(WORD.findall(stripped))
    rep = {'latin': {'words': latin_words}}
    for name, rx in SCRIPTS.items():
        c = collections.Counter(rx.findall(text))
        if not c:
            continue
        bad = {w: n for w, n in c.items() if not script_read(w, V, read)}
        for w in list(bad):  # a disclosed occurrence counts as read; any other occurrence of the same form does not
            bad[w] -= min(bad[w], disc.get(w, 0))
            if not bad[w]:
                del bad[w]
        rep[name] = {'words': sum(c.values()), 'unread': sum(bad.values()), 'unreadForms': dict(sorted(bad.items(), key=lambda x: -x[1]))}
    return rep


def script_rates(rep, unknown):
    """Per-script read rates from script_report(); the Latin alphabet's unread count is everything not Greek or Hebrew."""
    other = sum(d.get('unread', 0) for k, d in rep.items() if k != 'latin')
    rep = {k: dict(d) for k, d in rep.items()}
    rep['latin']['unread'] = max(0, unknown - other)
    for d in rep.values():
        d['readRate'] = round(1 - d['unread'] / max(1, d['words']), 4)
    return rep


def language_rates(langs):
    """Per-language words, unread words and rate (a guess by read_languages.assign, reported and never gated)."""
    out = {}
    for k, d in sorted(langs.items(), key=lambda x: -x[1]['words']):
        if d['words']:
            out[k] = {'name': read_languages.NAMES.get(k, k), 'words': d['words'], 'unread': d['unread'], 'readByList': d['readByList'],
                      'readRate': round(1 - d['unread'] / max(1, d['words']), 4)}
    return out


MIN_SCORED_WORDS = 200  # fewer words than this is no text to score: a title page at most, or an empty OCR file


def read_rate(words, unknown):
    """The share of words read. A text with almost no words has no rate to speak of and scores 0, never 1: on December 27, 2026 two
    reads whose archive text was empty at that moment scored 0 unread of 0 words, "100%", and were listed as passing."""
    return 0.0 if words < MIN_SCORED_WORDS else round(1 - unknown / max(1, words), 4)


def gate_passes(readRate, scripts, gate=0.995, mode=None):
    """The read gate (rule 1): the whole text reaches the gate and, in 'each' mode, so does every script in it (a Greek word
    wrong in a hundred must not hide in a 100,000-word book). Returns (passes, why-not list)."""
    mode = mode or SCRIPT_GATE
    bad = [] if readRate >= gate else ['overall']
    if mode == 'each':
        bad += [k for k, d in (scripts or {}).items() if d['readRate'] < gate]
    return not bad, bad


def read_gate_record(e, words, unknown, info):
    """How the score was made, printed and saved with it so it can be reproduced (owner, November 22, 2026)."""
    so = info.get('secondOcr')
    faults = info.get('pageFaults') or []
    # BIB_PAGE_FAULTS=report keeps the old score beside the list (for a trial run over cached reads); by default a faulty leaf fails the book
    fail = bool(faults) and os.environ.get('BIB_PAGE_FAULTS') != 'report'
    return {'gate': 0.995, 'words': words, 'unknown': unknown, 'readRate': 0.0 if fail else read_rate(words, unknown),
            **({'wordReadRate': read_rate(words, unknown), 'failedOn': 'pageFaults'} if fail else {}),
            **({'pageFaults': faults} if faults else {}),
            **({'tooFewWords': True} if words < MIN_SCORED_WORDS else {}),
            'scorer': 'tools/transcribe_scan.py; vocabulary of the proofread hosted texts in data/texts (ia-* excluded)',
            'engine': ('archive.org djvu.xml OCR' + (f", with {so['engine']} ({so['langs']}, image scale {so['scale']}) chosen per "
                       f"line where it reads more words" if so else '')),
            **({'lineChoices': so['lineChoices']} if so else {}),
            **({'thirdOcr': info['thirdOcr']} if info.get('thirdOcr') else {}),
            **({'scripts': script_rates(info['scripts'], unknown)} if info.get('scripts') else {}),
            'scriptGate': SCRIPT_GATE, 'scorerVersion': SCORER_VERSION,
            **({'languages': language_rates(info['languages'])} if info.get('languages') else {}),
            **({'languageLists': list(LANG_SOURCES)} if LANG_SOURCES else {}),
            **({'ocrHints': e['ocrHints']} if e.get('ocrHints') else {}),
            **({'language': info['language']} if info.get('language') else {}),
            **({'orthography': {**info['orthography'], 'longSTokens': info.get('longSTokens', 0),
                                'note': 'lookup only: the text keeps its long s and its u/v and i/j; every f/s repair is in the corrections'}}
               if info.get('orthography') else ({'longSTokens': info['longSTokens']} if info.get('longSTokens') else {})),
            'leavesScored': [e['firstLeaf'], e['lastLeaf']],
            **({'leafRanges': e['leafRanges']} if e.get('leafRanges') else {}),
            **({'scanStamps': info['scanStamps']} if info.get('scanStamps') else {}),
            'omitted': e.get('omitted', []),
            **({'blankLeaves': e['blankLeaves']} if e.get('blankLeaves') else {}),
            'handFixes': len(e.get('handFixes', [])), 'verifiedWords': len(e.get('verifiedWords', [])),
            **({'disclosedUncertain': len(e['disclosedUncertain'])} if e.get('disclosedUncertain') else {}),
            'foreignWords': {k: {x: v[x] for x in ('sampleSize', 'wrong', 'result')} | {'forms': len(v['forms'])}
                             for k, v in info.get('foreignWords', {}).items()},
            'droppedBodyLines': len(info.get('droppedBodyLines', [])),  # lines that look like text and were taken out as a running head or number; listed in the warning
            'droppedHeadings': len(info.get('droppedHeadings', [])),  # division headings taken out as a running head or stamp; listed in the warning
            'hyphenCheck': e.get('checkHyphens', True),  # true: a word with a hyphen inside was checked part by part; absent on records made before 22 December 2026
            'measured': time.strftime('%Y-%m-%d')}


def rescore_record(rec, V, text=None):
    """Score a hosted record's text again under scorer version 2: Greek and Hebrew words counted, accented words counted, and a
    per-language breakdown. Reads the hosted text between the START marker and the end; a word counts as read only if a person
    checked it on the page image (verifiedWords, a clean foreignWords sample, a hand fix's Greek or Hebrew reading), the hosted
    texts' vocabulary has it, or an optional language list (load_lang_vocab) has it for its passage's language. Needs no OCR,
    network or GPU. The record's own figures are the base; the new ones are added: `accentUnread` (words with an accented
    letter the version-1 scorer never checked), the Greek and Hebrew words, and the per-language table."""
    if text is None:
        text = (ROOT / rec['text']).read_text(encoding='utf-8')
    body_text = text.split('*** START OF THE TRANSCRIPTION ***', 1)[-1].split(END, 1)[0]
    read = read_set(rec)
    gate = rec.get('readGate') or {}
    allowed = (gate.get('language') or {}).get('allowed')
    set_orthography({'orthography': bool(gate.get('orthography'))})  # the record says whether the early-modern lookups were on
    verified = set(rec.get('verifiedWords', []))
    for lang, d in (rec.get('foreignWords') or {}).items():
        ok = {w for w in d['forms'] if w not in d.get('wrong', [])}
        verified |= ok
        if lang in ('grc', 'heb'):
            read |= {x for w in ok for x in (w, norm_word(w))}
    rep = script_report(body_text.split('\n\n'), V, read, rec.get('disclosedUncertain'))
    body_text, disc, _ = disclosed_notes(rec.get('disclosedUncertain'), body_text)
    disc_left = collections.Counter(disc)
    removed = 0  # disclosed Latin-letter words the record's own unknownWords counted as unread
    paras = body_text.split('\n\n')
    langs = collections.defaultdict(lambda: {'words': 0, 'unread': 0, 'readByList': 0})
    accent = collections.Counter()
    forms = collections.Counter()  # (language, form) of every unread Latin-alphabet word
    latin_words = 0
    for p in paras:
        parts = p.split(' ')
        for t, lang in zip(parts, read_languages.assign([re.sub(f"[^{LETTERS}]", '', t) or '_' for t in parts], allowed=allowed)):
            n = len(WORD.findall(SCRIPT_ANY.sub(' ', t)))
            latin_words += n
            langs[lang]['words'] += n
            if re.sub(r"^[^\w]+|[^\w]+$", '', t) in verified or repair(t, V, allowed)[1] != 'unknown':
                continue
            m = re.match(f"^[^{LETTERS}]*([{LETTERS}][{LETTERS}0-9'*]*?)[^{LETTERS}]*$", t)
            if m and read_in_language(m.group(1), lang):
                langs[lang]['readByList'] += 1
                continue
            if disc_left[re.sub(r"^[^\w]+|[^\w]+$", '', t)] > 0:  # disclosed in an accepted footnote: counted read
                disc_left[re.sub(r"^[^\w]+|[^\w]+$", '', t)] -= 1
                if not re.search(r"[^\x00-\x7f]", m.group(1) if m else ''):
                    removed += 1  # the record's flagged count had this unaccented word; accented ones are counted below
                continue
            langs[lang]['unread'] += 1
            forms[(lang, re.sub(r"^[^\w]+|[^\w]+$", '', t))] += 1
            if re.search(r"[^\x00-\x7f]", m.group(1) if m else ''):
                accent[re.sub(r"^[^\w]+|[^\w]+$", '', t)] += 1
    extra_words = sum(d['words'] for k, d in rep.items() if k != 'latin')
    extra_unread = sum(d.get('unread', 0) for k, d in rep.items() if k != 'latin')
    words = latin_words + extra_words
    unknown = rec['unknownWords'] - removed + sum(accent.values()) + extra_unread
    scripts = script_rates({**rep, 'latin': {'words': latin_words}}, unknown - extra_unread)
    rate = round(1 - unknown / max(1, words), 4) if words else 0.0  # a hosted text that is there; an empty one never passes
    ok, failing = gate_passes(rate, scripts)
    return {'words': words, 'unknown': unknown, 'readRate': rate, 'recordedRate': rec.get('readRate'), 'scripts': scripts,
            'disclosedWords': dict(disc),
            'accentUnread': sum(accent.values()), 'accentForms': dict(accent.most_common(12)),
            'languages': language_rates(langs), 'unreadForms': forms, 'passes': ok, 'failing': failing}


def check_omitted(e):
    """Back matter only (owner, November 22, 2026): an index, bibliography, or long appendix after the body may be left out,
    with a note on the text page and a link to the scan. Body text, footnotes, and front matter are never dropped."""
    for o in e.get('omitted', []):
        assert o['leaves'][0] > e['lastLeaf'] and o['leaves'][0] <= o['leaves'][1], (e['edition'], 'only back matter after the body', o)
        assert o.get('what') and o.get('pages'), (e['edition'], o)


def omitted_sentence(e):
    om = e.get('omitted', [])
    if not om:
        return ''
    parts = [f"{o['what']} (pages {o['pages']})" for o in om]
    listed = parts[0] if len(parts) == 1 else ' and '.join(parts) if len(parts) == 2 else ', '.join(parts[:-1]) + ', and ' + parts[-1]
    return f" Left out of this text: {listed}; read them in the full scan at https://archive.org/details/{e['ia']}."


def main(spec, cache, measure=None, unlimited=None, lang_vocab=None, hunspell=None, dirty_only=False):
    V = vocabulary(cache)
    if lang_vocab:
        load_lang_vocab(lang_vocab, V)
    if hunspell:
        load_hunspell(hunspell)
    for e in json.loads(Path(spec).read_text()):
        check_omitted(e)
        out_path = ROOT / f"data/texts/{e['edition']}.txt"
        if measure:  # score only: nothing is hosted, and the method and every unread form are saved for review
            paras, corrections, flagged, words, unknown, meta, xml, info = build(e, cache, V, unlimited, dirty_only)
            rg = read_gate_record(e, words, unknown, info)
            out = Path(measure) / f"{e['edition']}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({'edition': e['edition'], 'ia': e['ia'], 'readGate': rg,
                                       'unreadForms': dict(info['unread'].most_common())}, ensure_ascii=False, indent=1) + '\n')
            print(e['edition'], json.dumps(rg, ensure_ascii=False))
            continue
        assert not out_path.exists(), f"{e['edition']}: already hosted; a pinned text never changes"
        basis = e.get('rightsBasis', 'pd-date')
        later = None
        if basis == 'pd-date':
            later = later_printing(e)
        else:  # pd-nonrenewal: the evidence must pass, and the scan must be the printing it names
            assert basis == 'pd-nonrenewal', basis
            assert not nonrenewal_problems(e.get('nonRenewal')), (e['edition'], nonrenewal_problems(e.get('nonRenewal')))
            assert e['nonRenewal']['scan'] == e['ia'], e['edition']
        paras, corrections, flagged, words, unknown, meta, xml, info = build(e, cache, V, unlimited, dirty_only)
        meta_year = int((re.search(r'\d{4}', str(meta.get('date') or '')) or re.search(r'\d{4}', str(e['year']))).group())  # a catalogue date such as "[190-?]" has no year: use the spec's
        year = int(e['year'])
        publisher = e.get('publisher') or meta.get('publisher')
        if basis == 'pd-date':
            if meta_year != year:
                assert e.get('note'), (e['edition'], 'IA catalog date differs from the printed year; record it in note')
        else:
            assert year == e['nonRenewal']['firstPublicationYear'], (e['ia'], year)
        T = e['title']
        if e.get('layout') == 'verse':
            cleaned = ("running heads and page numbers removed, verse lines and stanza breaks kept as printed, "
                       "words not rejoined across line breaks, and ")
        elif e.get('verseLeaves'):
            cleaned = ("running heads and page numbers removed, words rejoined across line breaks except on the verse leaves ("
                       + ', '.join(f'{a}-{b}' for a, b in e['verseLeaves']) + "), where printed lines and stanza breaks are kept, and ")
        else:
            cleaned = "running heads and page numbers removed, words rejoined across line breaks, and "
        head = [T, '', f"By {e['author']}", '', f"First published {e['firstPublished']}. Public domain in the USA.", '',
                f"Transcribed for Bibliotheca Catholica from the Internet Archive scan {e['ia']} "
                f"({publisher or 'publisher not recorded'}, {year}; https://archive.org/details/{e['ia']}). "
                f"The OCR was cleaned by tools/transcribe_scan.py: {cleaned}"
                f"{len(corrections)} common OCR confusions repaired where only one reading is a "
                f"known word. {len(flagged)} paragraphs keep a word the tool could not read; they are listed in the "
                f"provenance record. No missing words were supplied. Not a manual proofread."
                + (f" {len(e['handFixes'])} misreadings were corrected by hand against the page images of the same scan; "
                   f"each is listed in the provenance record." if e.get('handFixes') else '')
                + (f" {e['correction']}" if e.get('correction') else '') + omitted_sentence(e), '',
                '*** START OF THE TRANSCRIPTION ***', '']
        data = ('\n'.join(head) + '\n\n'.join(paras) + '\n\n' + END + '\n').encode('utf-8')
        out_path.write_bytes(data)
        sha = hashlib.sha256(data).hexdigest()
        body_text = '\n\n'.join(paras)
        rec = {'id': e['edition'], 'kind': 'ocr-transcription', 'title': e['sourceTitle'], 'author': e['author'],
               'rights': (f"Public domain in the USA. First published {e['firstPublished']}; the scanned printing is of {year}."
                          if basis == 'pd-date' else f"Public domain in the USA. First published in the United States in "
                          f"{year} and not renewed; the evidence is in nonRenewal."),
               'rightsBasis': basis, **({'nonRenewal': e['nonRenewal']} if basis == 'pd-nonrenewal' else {}),
               **({'firstPublicationYear': later} if later else {}),
               'volumes': [{'identifier': e['ia'], 'url': f"https://archive.org/details/{e['ia']}", 'year': year,
                            'publisher': publisher, 'ocr': f"{e['ia']}_djvu.xml",
                            'ocrSha256': hashlib.sha256(xml).hexdigest(), 'leaves': [e['firstLeaf'], e['lastLeaf']],
                            **({'leafRanges': e['leafRanges']} if e.get('leafRanges') else {})}],
               'method': ('tools/transcribe_scan.py: Internet Archive djvu.xml OCR, running heads and page numbers removed, '
                         'verse lines and stanza breaks kept as printed, words not rejoined across line breaks, unique '
                         'known-word OCR repairs recorded, unread words flagged and kept as printed.'
                         if e.get('layout') == 'verse' else
                         'tools/transcribe_scan.py: Internet Archive djvu.xml OCR, running heads and page numbers removed, '
                         'paragraphs from the scan, words rejoined across line breaks, the space the printer set before '
                         'punctuation closed, unique known-word OCR repairs recorded, unread words flagged and kept as printed.'),
               'words': words, 'unknownWords': unknown, 'readRate': read_rate(words, unknown),
               'flaggedBlocks': len(flagged), 'flagged': flagged, 'corrections': len(corrections),
               'correctionList': corrections, 'text': f"data/texts/{e['edition']}.txt", 'sha256': sha,
               'checked': time.strftime('%Y-%m-%d')}
        if e.get('handFixes'):
            rec['handFixes'] = [{k: f[k] for k in ('leaf', 'page', 'ocr', 'reading')} for f in e['handFixes']]
            rec['method'] += (f" {len(e['handFixes'])} misreadings corrected by hand against the page images of this "
                              f"scan, each listed in handFixes; no wording was taken from another edition.")
        used = [w for w in e.get('verifiedWords', []) if w in body_text]  # a form that is not in the final text (a cut leaf, a fixed line) is not listed
        if used:
            rec['verifiedWords'] = used
            rec['method'] += (f" {len(used)} words the vocabulary does not know (names, Latin, and foreign "
                              f"titles) were checked by hand against the page images and are listed in verifiedWords.")
        if e.get('disclosedUncertain'):
            rec['disclosedUncertain'] = e['disclosedUncertain']
        rg = read_gate_record(e, words, unknown, info)
        rec['readGate'] = rg
        if info.get('secondOcr'):
            rec['volumes'][0]['secondOcr'] = info['secondOcr']
            rec['method'] += (f" A second OCR ({info['secondOcr']['engine']}, {info['secondOcr']['langs']}) was run on the scan's page "
                              f"images and its reading taken for a line only where it read more words "
                              f"({info['secondOcr']['lineChoices'].get('tesseract', 0)} of "
                              f"{sum(info['secondOcr']['lineChoices'].values())} lines).")
        stamped = info.get('scanStamps')
        if stamped:
            rec['method'] += (f" The scanner's \"Digitized by Google\" stamp was dropped on {stamped['linesDropped']} lines and cut "
                              f"from {len(stamped['cutFromLines'])} lines that had other text (dropScanStamps).")
        kept = (info.get('thirdOcr') or {}).get('keptOnly')
        if kept and kept['blocks']:
            rec['method'] += (f" Where the Internet Archive OCR skipped text, {kept['blocks']} blocks were taken whole from "
                              f"Unlimited-OCR-2's reading of the same page images, adding {kept['wordsAdded']} words "
                              f"(keepOcr2Only).")
        if info.get('foreignWords'):
            rec['foreignWords'] = info['foreignWords']
            rec['method'] += (" Foreign words were counted as read by language after a random sample of their forms was checked "
                              "against the page images (foreignWords).")
        if e.get('omitted'):
            rec['omitted'] = e['omitted']
        if e.get('layout'):
            rec['layout'] = e['layout']
        if e.get('verseLeaves'):
            rec['verseLeaves'] = e['verseLeaves']
            rec['method'] += (' Verse lines and stanza breaks are kept as printed on the verse leaves ('
                              + ', '.join(f'{a}-{b}' for a, b in e['verseLeaves']) + '), and words are not rejoined there.')
        if e.get('note'):
            rec['note'] = e['note']
        (ROOT / f"data/sources/{e['edition']}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n')
        print(e['edition'], sha[:12], f"{words} words, read rate {rec['readRate']:.2%}, {len(corrections)} repairs, {len(flagged)} flagged")
        print(json.dumps(rg, ensure_ascii=False))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('--cache', default='/tmp/transcribe-scan-cache')
    ap.add_argument('--measure', metavar='DIR', help='score only: write DIR/<edition>.json (method and unread forms); host nothing')
    ap.add_argument('--rescore', action='store_true', help='score every hosted scan edition again with Greek and Hebrew counted (CPU only; changes nothing)')
    ap.add_argument('--lang-vocab', metavar='DIR', default=os.environ.get('BIB_LANG_VOCAB'), help='optional word lists DIR/<lang>-<source>.txt (see tools/build_lang_vocab.py); the scorer runs without them')
    ap.add_argument('--hunspell', metavar='DIR', default=os.environ.get('BIB_HUNSPELL'), help='optional: the LibreOffice dictionaries folder (needs spylls); read in place, never copied')
    ap.add_argument('--sample', action='store_true', help="print each foreignWords language's sample to check on the images")
    ap.add_argument('--unlimited-ocr', action='store_true', help='also try Unlimited-OCR-2 per line (optional; needs --unlimited-endpoint)')
    ap.add_argument('--unlimited-endpoint', metavar='URL', help='a running SGLang server for Unlimited-OCR-2, e.g. http://127.0.0.1:10000')
    ap.add_argument('--unlimited-dirty-only', action='store_true', help='send only the leaves that still need it to Unlimited-OCR-2: skip a leaf whose chosen lines (after the second OCR) have no unread word and normal density; off by default')
    a = ap.parse_args()
    if bool(a.unlimited_ocr) != bool(a.unlimited_endpoint):
        ap.error('--unlimited-ocr and --unlimited-endpoint go together')
    if a.unlimited_dirty_only and not a.unlimited_ocr:
        ap.error('--unlimited-dirty-only needs --unlimited-ocr')
    Path(a.cache).mkdir(parents=True, exist_ok=True)
    if a.rescore:
        V = vocabulary(a.cache)
        if a.lang_vocab:
            load_lang_vocab(a.lang_vocab, V)
        if a.hunspell:
            load_hunspell(a.hunspell)
        for p in sorted((ROOT / 'data/sources').glob('*.json')):
            r = json.loads(p.read_text(encoding='utf-8'))
            if r.get('words') and r.get('text') and ('readGate' in r or r.get('kind') == 'ocr-transcription'):
                rs = rescore_record(r, V)
                gr = {k: v for k, v in rs['scripts'].items() if k != 'latin'}
                print(json.dumps({'id': r['id'], 'recorded': rs['recordedRate'], 'rescored': rs['readRate'], 'passes': rs['passes'],
                                  'failing': rs['failing'], 'accentUnread': rs['accentUnread'], 'accentForms': rs['accentForms'],
                                  'scripts': {k: [v['words'], v['unread'], v['readRate']] for k, v in gr.items()},
                                  'languages': {k: [v['words'], v['unread']] for k, v in rs['languages'].items()}}, ensure_ascii=False))
    elif a.sample:
        for e in json.loads(Path(a.spec).read_text()):
            for lang, d in (e.get('foreignWords') or {}).items():
                print(e['edition'], lang, json.dumps(foreign_sample(e['edition'], lang, d['forms']), ensure_ascii=False))
    else:
        main(a.spec, a.cache, a.measure, a.unlimited_endpoint if a.unlimited_ocr else None, a.lang_vocab, a.hunspell, a.unlimited_dirty_only)
