"""Which of the four narrators reads which hosted work (owner picked the voices December 18 to 19, 2026; assignment by rule,
December 19, 2026; change a rule here and re-run build_audio.py --voice auto for the works it touches).

  bf_isabella  women authors (Teresa of Avila, Julian, Catherine, Therese, Anna Jameson), Marian and devotional works,
               and the gentler Scripture books (Ruth, Canticle, Lamentations, Psalms, Wisdom, Tobias, Judith, Esther)
  bm_fable     British voices of the 1800s and 1900s: Chesterton, Newman, Belloc, Benson, Baring-Gould, Hopkins, poetry
  bm_daniel    the Fathers, medieval and scholastic works, history, philosophy, the Magisterium, and the rest of Scripture
  af_bella     American authors and biography, lives of the saints, and stories
"""
import re

ISABELLA_AUTHORS = re.compile(r'teresa|julian|catherine|th[eé]r[eè]se|jameson|faustina|hildegard|gertrude|mechthild', re.I)
FABLE_AUTHORS = re.compile(r'chesterton|newman|belloc|benson|baring-gould|hopkins|dickens|stevenson|coventry|patmore|thompson', re.I)
GENTLE_BOOKS = re.compile(r'ruth|canticle|lamentations|psalm|wisdom|tobias|judith|esther', re.I)
AMERICAN_AUTHORS = re.compile(r'walsh|cassidy|haas|sheen|mcginley|farley|kelly', re.I)


def voice_for(work):
    """work: a data/library.json work. Returns a Kokoro voice id."""
    author, title, cat = work.get('author', ''), work.get('title', ''), work.get('category', '')
    if cat == 'Scripture':
        return 'bf_isabella' if GENTLE_BOOKS.search(title) else 'bm_daniel'
    if ISABELLA_AUTHORS.search(author) or re.search(r'our lady|mary|rosary', title, re.I):
        return 'bf_isabella'
    if FABLE_AUTHORS.search(author) or cat == 'Poetry':
        return 'bm_fable'
    if AMERICAN_AUTHORS.search(author) or cat == 'Biography':
        return 'af_bella'
    return 'bm_daniel'
