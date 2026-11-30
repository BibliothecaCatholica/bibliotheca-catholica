"""The `normalized_text` layer: one language-agnostic folding for both the index and the query.

Folding is deliberately the same for every language, so a query needs no language detection: whatever a reader
types goes through `normalize()` and is matched against passages that went through it too. Collisions it causes
(Latin `uile` and English `vile`) cost a little precision and never lose a match.

Steps, in order (NORMALIZATION_ID names this exact sequence; change the ID if the steps change):
1. The letter folds that `scripts/search.js` already applies (ł, ø, đ, ð, þ, æ, œ, ß, ı, ħ), so site search and
   corpus search agree.
2. Unicode NFD, then every combining mark dropped: Latin diacritics, Greek accents and breathings, the diaeresis,
   and the iota subscript (U+0345 and its spacing forms).
3. Lower case (casefold), and Greek final sigma to medial sigma.
4. Latin orthographic variants: j to i, v to u (after case folding, so J/V too).
5. Apostrophe-like modifier letters (ʼ in ἀπʼ) dropped; every punctuation and symbol character to a space (Greek ano teleia and question mark included), then
   whitespace collapsed. Digits are kept.
"""
import re
import unicodedata

NORMALIZATION_ID = 'bc-norm/1'

# Same table as FOLD in scripts/search.js (lower-cased here, since step 3 lower-cases anyway).
_FOLD = {'ł': 'l', 'ø': 'o', 'đ': 'd', 'ð': 'd', 'þ': 'th', 'æ': 'ae', 'œ': 'oe', 'ß': 'ss', 'ı': 'i', 'ħ': 'h'}
_LATIN = {'j': 'i', 'v': 'u'}
_SPACE = re.compile(r'\s+')
# Dropped outright: ʼ ʻ ʽ ʹ (modifier letters), the Greek numeral signs, and U+037A (spacing ypogegrammeni, which
# NFD keeps; U+1FBE prosgegrammeni is left alone because NFD turns it into a plain iota).
_DROP = set('\u02bc\u02bb\u02bd\u02b9\u0374\u0375\u037a')


def _fold_char(c):
    return _FOLD.get(c, c)


def normalize(text):
    """Return the normalized form of `text` (str). Idempotent: normalize(normalize(t)) == normalize(t)."""
    if not text:
        return ''
    s = ''.join(_fold_char(c) for c in str(text).lower())
    s = unicodedata.normalize('NFD', s)
    out = []
    for c in s:
        cat = unicodedata.category(c)
        if cat.startswith('M'):          # combining marks, including U+0345 COMBINING GREEK YPOGEGRAMMENI
            continue
        if c in _DROP:                   # apostrophe-like modifier letters, Greek numeral signs, spacing iota subscript
            continue
        c = c.casefold()
        if c == 'ς':
            c = 'σ'
        c = _LATIN.get(c, c)
        if cat[0] in 'PSZ' or cat in ('Cc', 'Cf'):
            out.append(' ')
        else:
            out.append(c)
    return _SPACE.sub(' ', unicodedata.normalize('NFC', ''.join(out))).strip()


def tokens(text):
    return normalize(text).split()
