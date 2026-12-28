"""Which language each word of a text is in, for the read gate's per-language report (owner decision, December 11, 2026).

Not a general language identifier: a small, deterministic, dependency-free guess that works the same in CI and on the owner's PC.
Each word gets the language whose stopwords and spelling cues are densest in the 4 words either side of it; a word with no
clear winner is English (the library's own language). It is good enough to say "about 300 of the unread words sit in French
passages" and to look a word up in that language's list. It is never used to decide that a word is wrong, and the gate does not
rest on it: the gate stays on the whole text and on each script (docs/PROJECT-RULES.md, rule 1). `lingua-language-detector`
(local only) is used by tools/lang_coverage.py to check this guess.

Accents and the letters that give a language away (the scorer keeps every one of them inside a word):
  German ä ö ü ß; French é è ê ë à â ç î ï ô û ù œ; Italian à è é ì ò ù; Spanish ñ á é í ó ú ¿ ¡; Portuguese ã õ ç á â ê ô.
"""
import re
import unicodedata

LANGS = ('en', 'fr', 'de', 'it', 'es', 'pt', 'la')
NAMES = {'en': 'English', 'fr': 'French', 'de': 'German', 'it': 'Italian', 'es': 'Spanish', 'pt': 'Portuguese', 'la': 'Latin',
         'other': 'unassigned'}

# Stopwords chosen to be frequent and mostly not English words ("a", "in", "on", "me" are left out of the lists where they would
# mislead). Written for this tool, not taken from any package.
STOP = {
    'en': 'the of and to that is was for with as by this his which are from but not be he it had have they their been were who her '
          'she there would an or its may must shall than these those them when what will',
    'fr': 'le la les des du de et est une un que qui dans pour pas sur avec ce cette il elle nous vous ils ont sont au aux ne se '
          'par mais ou où comme plus être avait leur ses son sa ses sans sous aussi tout',
    'de': 'der die das und ist nicht ein eine zu den dem von mit auf für sich auch es wir werden sind wie aber oder nach bei aus '
          'dass wird hat sein ihre einer eines zum zur als noch nur über unter wenn',
    'it': 'il lo la gli le di che è e un una per con non sono del della nel dei alla anche come più questo ma ha ai agli delle '
          'nella nei dal dalla suo sua loro essere stato fu ogni tutti cui quale',
    'es': 'el los las del y que es un una por con para no se su como más pero sus al lo está son fue ha han esta este todo '
          'también muy sin sobre entre cuando donde',
    'pt': 'os as do da dos das em não uma para com por se mais são ao também mas foi tem seu sua como já ele ela eles elas '
          'nos nas pelo pela isso este esta',
    'la': 'et est non quod qui quae quam cum ad ut sed sunt esse ab ex per enim autem eius sicut ergo omnia etiam ipse ipsa '
          'ipsum quia nec neque vel aut si sit erat fuit nam tamen atque inter apud ante post sine super sub',
}
WORDSET = {k: set(v.split()) for k, v in STOP.items()}
AMBIGUOUS = {'a', 'in', 'on', 'me', 'no', 'si', 'son', 'sin', 'ha', 'fu', 'sa', 'ne', 'ma', 'nos', 'ou'}  # words of several languages
for _l in LANGS[1:]:
    WORDSET[_l] -= WORDSET['en'] | AMBIGUOUS
CUES = [  # (letters, language, weight): the spelling gives it away
    ('ßäöü', 'de', 2), ('ñ¿¡', 'es', 3), ('ãõ', 'pt', 3), ('çèêëâîïôûùœ', 'fr', 1), ('ìò', 'it', 2), ('áíóú', 'es', 1),
]


def fold(w):
    return unicodedata.normalize('NFC', w).lower().strip("'’")


def cue_score(w):
    out = {}
    for letters, lang, weight in CUES:
        if any(c in w for c in letters):
            out[lang] = out.get(lang, 0) + weight
    if 'ç' in w:
        out['pt'] = out.get('pt', 0) + 1
    return out


def assign(words, radius=4, default="en", allowed=None):
    """A language code for each word of `words` (a list of strings): the language with the most stopword and spelling hits among
    the word and the `radius` words either side, if it has at least 3 hits and beats English; otherwise 'en', or `default` (the
    language the book's spec gives in `ocrHints`) when English has fewer than 3 hits too: a passage with no clear language is read as
    the book's own language, not as English.
    `allowed` (a list of language codes: the spec's `language`, see allowed_languages()) limits the answer to those languages: a
    language outside it never wins, English is not a candidate unless it is listed, and a passage with no clear winner is read as
    the first allowed language (or `default` if that is allowed)."""
    if allowed:
        allowed = [l for l in allowed if l in LANGS]
        default = default if default in allowed else allowed[0]
    f = [fold(w) for w in words]
    hits = [{l: (1 if x in WORDSET[l] else 0) for l in LANGS} for x in f]
    for i, x in enumerate(f):
        for l, n in cue_score(x).items():
            hits[i][l] += n
    out = []
    for i in range(len(f)):
        tot = {l: 0 for l in LANGS}
        for j in range(max(0, i - radius), min(len(f), i + radius + 1)):
            for l in LANGS:
                tot[l] += hits[j][l]
        if allowed:
            others = [l for l in allowed if l != 'en']
            best = max(others, key=lambda l: tot[l]) if others else None
            if best is not None and tot[best] >= 3 and ('en' not in allowed or tot[best] > tot['en']):
                out.append(best)
            else:
                out.append('en' if 'en' in allowed and tot['en'] >= 3 else default)
            continue
        best = max(LANGS[1:], key=lambda l: tot[l])
        # the word itself must be a stopword or carry a cue, or have a strong neighbourhood, so one French "le" does not paint a sentence
        out.append(best if tot[best] >= 3 and tot[best] > tot['en'] else ('en' if tot['en'] >= 3 else default))
    return out


def detect_text(text):
    """[(word, language)] for the letter-words of a paragraph."""
    ws = re.findall(r"[^\W\d_][\w'’]*", text)
    return list(zip(ws, assign(ws)))


HINT_CODES = {'eng': 'en', 'fra': 'fr', 'fre': 'fr', 'deu': 'de', 'ger': 'de', 'ita': 'it', 'spa': 'es', 'por': 'pt', 'lat': 'la'}


def hint_language(e):
    """The language a spec states in `ocrHints` ({"lang": "spa", "year": 1911, "script": "antiqua"}) as a code of LANGS; 'en' if none."""
    h = ((e or {}).get('ocrHints') or {}).get('lang', '')
    h = HINT_CODES.get(h, h)
    return h if h in LANGS else 'en'


TESSERACT_CODES = {'eng': 'en', 'lat': 'la', 'fra': 'fr', 'deu': 'de', 'ita': 'it', 'spa': 'es', 'por': 'pt'}


def allowed_languages(e):
    """(languages, source) an edition's words may be in, or (None, None) when the spec says nothing (the old, unrestricted guess).
    Spec key `language`: a code of LANGS ("fr") or a list (["fr", "la"]); the first is the book's own language, read wherever no
    language wins. When it is absent, an edition whose id ends in `-ne` (a non-English original) takes the languages of its
    `secondOcr.langs` ("fra+lat" is ["fr", "la"]; English is dropped when another language is listed, as the original is not English)."""
    spec = (e or {}).get('language')
    if spec:
        codes = [spec] if isinstance(spec, str) else list(spec)
        codes = [HINT_CODES.get(c, c) for c in codes]
        bad = [c for c in codes if c not in LANGS]
        assert not bad, ('language: unknown code', bad, LANGS)
        return list(dict.fromkeys(codes)), 'spec'
    langs = (((e or {}).get('secondOcr') or {}).get('langs') or '')
    if str(e.get('edition', '')).endswith('-ne') and langs:
        codes = [TESSERACT_CODES[c] for c in langs.split('+') if c in TESSERACT_CODES]
        codes = [c for c in dict.fromkeys(codes)]
        if len(codes) > 1 and 'en' in codes:
            codes.remove('en')
        if codes:
            return codes, 'secondOcr.langs'
    return None, None
