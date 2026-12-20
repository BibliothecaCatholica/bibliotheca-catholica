"""Reading paths for the liturgical seasons (December 20, 2026): /reading/advent/, /reading/christmas/,
/reading/lent/, /reading/easter/, and /reading/ordinary-time/.

A seasonal path is a reading list (tools/reading_lists.py appends SEASONS to its shelves) whose every entry is a
text hosted in the reading room, in a suggested order. Two things set it apart from the other shelves:

  season   the list carries `season: True` and `when`, the dates of the season for the years in YEARS
           (General Roman Calendar, computed here, never typed in), so a page can say when the season next runs.
  COMING   books the home PC queue is transcribing for a season. An entry here names a title and an author
           surname; it joins its path by itself, at its place in the order, once a hosted work with that title
           and author is in data/library.json. Until then it is left out and nothing on the site mentions it.
           So a new Lent book needs no edit here: host it, run `npm run build`, and it is on the path.

Every blurb states only what the hosted text or the calendar shows. docs/READING-GUIDES.md has the details.
"""
import datetime
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
YEARS = range(2026, 2033)   # liturgical years listed in `when`; tests/test_seasonal_paths.py fails a year before this runs out
ORDER = ['advent', 'christmas', 'lent', 'easter', 'ordinary-time']
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


# --- the calendar ---------------------------------------------------------------------------------
def easter(y):
    """Easter Sunday in the Gregorian calendar (the anonymous Gregorian computus)."""
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 19 * l) // 433
    month = (h + l - 7 * m + 90) // 25
    return datetime.date(y, month, (h + l - 7 * m + 33 * month + 19) % 32)


def first_sunday_of_advent(y):
    """The fourth Sunday before December 25 (a Sunday Christmas counts back a full week first)."""
    c = datetime.date(y, 12, 25)
    return c - datetime.timedelta(days=((c.weekday() + 1) % 7 or 7) + 21)


def baptism_of_the_lord(y):
    """The Sunday after January 6 (General Roman Calendar; where Epiphany moves to a Sunday the day can differ)."""
    e = datetime.date(y, 1, 6)
    return e + datetime.timedelta(days=(6 - e.weekday()) % 7 or 7)


def spans(season, y):
    """The season's spans that begin in civil year y: [(start, start name, end, end name)]."""
    D, day = datetime.date, datetime.timedelta(days=1)
    E = easter(y)
    if season == 'advent':
        return [(first_sunday_of_advent(y), 'the First Sunday of Advent', D(y, 12, 24), 'Christmas Eve')]
    if season == 'christmas':
        return [(D(y, 12, 25), 'Christmas Day', baptism_of_the_lord(y + 1), 'the Baptism of the Lord')]
    if season == 'lent':
        return [(E - 46 * day, 'Ash Wednesday', E - day, 'Holy Saturday')]
    if season == 'easter':
        return [(E, 'Easter Sunday', E + 49 * day, 'Pentecost')]
    if season == 'ordinary-time':
        return [(baptism_of_the_lord(y) + day, '', E - 47 * day, ''),
                (E + 50 * day, '', first_sunday_of_advent(y) - day, '')]
    raise KeyError(season)


def when(season):
    return [{'from': a.isoformat(), 'fromName': an, 'to': b.isoformat(), 'toName': bn}
            for y in YEARS for a, an, b, bn in spans(season, y)]


def long_date(iso, year=True):
    d = datetime.date.fromisoformat(iso)
    return MONTHS[d.month - 1] + ' ' + str(d.day) + (', ' + str(d.year) if year else '')


def current_span(L, today=None):
    """The span running today, else the next one; None when the table has run out."""
    t = (today or datetime.date.today()).isoformat()
    return next((s for s in L.get('when') or [] if s['to'] >= t), None)


def when_line(L, today=None):
    """'Ash Wednesday, February 10, to Holy Saturday, March 27, 2027.' Mirrored by seasonWhen() in app.js."""
    s = current_span(L, today)
    if not s:
        return ''
    same = s['from'][:4] == s['to'][:4]
    part = lambda name, iso, year: (name + ', ' if name else '') + long_date(iso, year)
    line = part(s['fromName'], s['from'], not same) + (',' if s['fromName'] or not same else '') + ' to ' + part(s['toName'], s['to'], True) + '.'
    return line[0].upper() + line[1:]


# --- the paths ------------------------------------------------------------------------------------
def W(work, blurb):
    return {'work': work, 'b': blurb}


def C(title, author, blurb):
    return {'title': title, 'author': author, 'b': blurb}


PATHS = {
 'advent': dict(
  t='Advent', ic='☼', sub='Four weeks of watching: the prophets, the Annunciation, and the last things',
  audience='The weeks before Christmas',
  start='Begin with the short Catholic Encyclopedia article on the season, then read Isaias a few chapters at a time. From December 17 the O Antiphons give each evening its own title of Christ.',
  see=[['reading/advent-2026', 'Advent with the Fathers, a daily plan for Advent 2026']],
  items=[
   W('catholic-encyclopedia-advent', 'A short account of the season, its length, and its customs, from the 1907 encyclopedia.'),
   W('prophecy-of-isaias-douay-rheims', 'The prophet of the season: the virgin shall conceive, and the people that walked in darkness have seen a great light.'),
   W('prophecy-of-micheas-douay-rheims', 'Seven chapters, with the promise to Bethlehem in the fifth.'),
   W('prophecy-of-malachias-douay-rheims', 'The last book of the prophets: “Behold I send my angel, and he shall prepare the way before my face.”'),
   W('gospel-of-luke-douay-rheims', 'Read the first chapter for the Annunciation, the Visitation, the Magnificat, and the Benedictus.'),
   W('catholic-encyclopedia-o-antiphons', 'The seven antiphons sung at Vespers from December 17 to 23, explained one by one.'),
   W('apocalypse-douay-rheims', 'Advent also looks to the Lord’s coming in glory; the book closes with the prayer, “Come, Lord Jesus.”'),
   W('lord-world', 'Benson’s 1907 novel of the last days, for the season’s other horizon.')]),
 'christmas': dict(
  t='Christmas', ic='✶', sub='The Word made flesh: the Gospels of the Nativity and the writers who wondered at it',
  audience='Christmas Day to the Baptism of the Lord',
  start='Begin with the second chapter of Luke and the first chapter of John. Then let Chesterton’s chapter “The God in the Cave” open the mystery from another side.',
  items=[
   W('gospel-of-luke-douay-rheims', 'The second chapter: the manger, the shepherds, Simeon, and Anna.'),
   W('gospel-of-john-douay-rheims', 'The prologue: “And the Word was made flesh, and dwelt among us.”'),
   W('gospel-of-matthew-douay-rheims', 'The second chapter: the wise men, the flight into Egypt, and the Holy Innocents.'),
   W('john-1-douay-rheims', 'A short letter on the Word of life and the love of God.'),
   W('everlasting-man', 'Part II opens with “The God in the Cave,” Chesterton on Bethlehem.'),
   W('poems-1915', 'Chesterton’s religious poems include “The Wise Men” and “The House of Christmas.”'),
   W('anselm-proslogium-monologium-cur-deus-homo', 'Cur Deus Homo asks the season’s question: why God became man.'),
   W('legends-of-the-madonna', 'Anna Jameson on how painters have shown the Nativity and the Mother of God.')]),
 'lent': dict(
  t='Lent', ic='✝', sub='Forty days of prayer, fasting, and conversion, ending at the Cross',
  audience='Ash Wednesday to Holy Saturday',
  start='Begin with Joel, three chapters long, then choose one book to stay with for the forty days. The Imitation of Christ reads well a chapter a day. Keep the Lamentations and the Passion according to John for Holy Week.',
  items=[
   W('prophecy-of-joel-douay-rheims', 'The call of Ash Wednesday: “Be converted to me with all your heart, in fasting, and in weeping, and in mourning.”'),
   W('book-of-psalms-douay-rheims', 'The seven penitential psalms are 6, 31, 37, 50, 101, 129, and 142 in this numbering.'),
   W('imitation-of-christ', 'Short chapters for daily reading; the second book ends with the royal way of the holy Cross.'),
   W('confessions', 'A conversion told as a prayer, and the pattern of every return to God.'),
   W('spiritual-combat', 'Scupoli’s practical counsels for the fight against oneself.'),
   C('The Seven Words Spoken by Christ on the Cross', 'Bellarmine', 'Bellarmine’s meditations on the seven last words.'),
   C('The Passion and the Death of Jesus Christ', 'Liguori', 'Alphonsus Liguori’s meditations on the Passion.'),
   C('The Clock of the Passion', 'Liguori', 'The Passion followed hour by hour.'),
   C('The Dolorous Passion of Our Lord Jesus Christ', 'Emmerich', 'Meditations on the Passion from the visions of Anne Catherine Emmerich.'),
   C('The History of the Sacred Passion', 'Palma', 'Luis de la Palma’s history of the Passion, translated from the Spanish.'),
   C('Meditations on the Life and Passion of Our Lord', 'Tauler', 'Meditations long printed under Tauler’s name.'),
   C('The History of the Passion of Our Lord Jesus Christ', 'Groenings', 'The Passion explained and applied to Christian life.'),
   C('The Watches of the Sacred Passion', 'Gallwey', 'Peter Gallwey’s long companion to the Passion.'),
   W('dark-night-of-the-soul', 'John of the Cross on the purifying darkness through which God leads the soul.'),
   W('anselm-proslogium-monologium-cur-deus-homo', 'Cur Deus Homo: Anselm’s account of why the Cross was needed.'),
   W('revelations-divine-love', 'Julian’s showings begin with a sight of the Passion.'),
   W('friendship-of-christ', 'Part III has Benson’s meditations on the seven words from the Cross.'),
   C('Lent and Holy Week', 'Thurston', 'Herbert Thurston on the history of the Lenten rites.'),
   C('The Stations of the Cross', 'Thurston', 'The history and purpose of the devotion.'),
   W('lamentations-of-jeremias-douay-rheims', 'Sung at Tenebrae in Holy Week.'),
   W('gospel-of-john-douay-rheims', 'Chapters 18 and 19, the Passion read on Good Friday.')]),
 'easter': dict(
  t='Easter', ic='☧', sub='Fifty days of the Resurrection, from the empty tomb to Pentecost',
  audience='Easter Sunday to Pentecost',
  start='Begin with the last two chapters of John, then read the Acts of the Apostles through the season, as the Church does at Mass. The second chapter of Acts is the reading for Pentecost.',
  items=[
   W('gospel-of-john-douay-rheims', 'Chapters 20 and 21: Mary Magdalen at the tomb, Thomas, and the shore of Tiberias.'),
   W('acts-douay-rheims', 'The Church’s Easter book, from the Ascension and Pentecost to Paul in Rome.'),
   W('corinthians-1-douay-rheims', 'Chapter 15: “If Christ be not risen again, your faith is vain.”'),
   W('peter-1-douay-rheims', 'A letter of “lively hope, by the resurrection of Jesus Christ from the dead.”'),
   W('apocalypse-douay-rheims', 'The Lamb that was slain, and the new Jerusalem.'),
   W('city-of-god', 'Book XXII treats the resurrection of the body and the eternal happiness of the saints.'),
   W('divine-comedy', 'The Paradiso, the third part of the poem, for the season’s joy.'),
   W('hopkins-poems', '“Let him easter in us, be a dayspring to the dimness of us.”')]),
 'ordinary-time': dict(
  t='Ordinary Time', ic='❦', sub='The long green weeks: following Christ day by day',
  audience='The weeks between the great seasons',
  start='Begin with the Gospel of Mark, the shortest of the four. Then take one book for the daily life of prayer; Introduction to the Devout Life was written for people with work and families.',
  items=[
   W('gospel-of-mark-douay-rheims', 'The shortest Gospel, sixteen chapters.'),
   W('introduction-to-the-devout-life', 'Francis de Sales on prayer and virtue for people living in the world.'),
   W('story-of-a-soul', 'Thérèse of Lisieux and her little way.'),
   W('abandonment', 'Caussade on finding God’s will in the present moment.'),
   W('way-of-perfection', 'Teresa of Ávila teaches her sisters to pray, with a commentary on the Our Father.'),
   W('friendship-of-christ', 'Benson on Christ as a friend, within the soul and in the world.'),
   W('book-of-psalms-douay-rheims', 'The prayer book of the Church, for every day of the year.'),
   W('orthodoxy', 'Chesterton on how the faith keeps the ordinary world astonishing.')]),
}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().casefold()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def hosted_works(root=ROOT):
    p = root / 'data/library.json'
    if not p.exists():
        return []
    return [w for w in json.loads(p.read_text(encoding='utf-8'))['works']
            if any(e.get('text') and not e.get('retired') for e in w['editions'])]


def find_coming(entry, works):
    """The hosted work a COMING entry names: the same title (a subtitle may follow)
    and the author's surname. Two matches are a mistake in the entry, so they fail the build."""
    t, a = norm(entry['title']), norm(entry['author'])
    hit = [w for w in works
           if a in norm(w['author']) and (norm(w['title']).startswith(t) or norm(re.split(r'[:;]', w['title'])[0]) == t)]
    assert len(hit) < 2, 'seasonal path entry %r matches %s' % (entry['title'], [w['id'] for w in hit])
    return hit[0]['id'] if hit else None


def build(works=None):
    """The seasonal reading lists, in calendar order, in the shape of tools/reading_lists.py shelves."""
    works = hosted_works() if works is None else works
    out = []
    for sid in ORDER:
        P = PATHS[sid]
        items, seen = [], set()
        for it in P['items']:
            wid = it.get('work') or find_coming(it, works)
            if wid and wid not in seen:
                seen.add(wid)
                items.append({'workIds': [wid], 'b': it['b']})
        L = {k: P[k] for k in ('t', 'sub', 'ic', 'audience', 'start')}
        L.update(id=sid, season=True, when=when(sid), items=items)
        if P.get('see'):
            L['see'] = P['see']
        out.append(L)
    return out


def coming(works=None):
    """[(season, title, author)] still waiting for a hosted text (for docs and the test)."""
    works = hosted_works() if works is None else works
    return [(sid, it['title'], it['author']) for sid in ORDER for it in PATHS[sid]['items']
            if 'title' in it and not find_coming(it, works)]


if __name__ == '__main__':
    for L in build():
        print(L['id'], len(L['items']), 'books;', when_line(L))
    for sid, t, a in coming():
        print('  waiting:', sid, '·', t, '(' + a + ')')
