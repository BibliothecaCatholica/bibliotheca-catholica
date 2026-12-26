# Saints & Hagiography (v15, phase 1)

The saints section is a small, sourced guide to 185 pilot saints, built from the research spec (`saints-hagiography-spec.md`) and its pilot files. It lives at `#/saints` and has static entry pages under `/saints/`.

## What shipped

- **185 saints** in `data/saints.json`: 139 tier 1 (writers already in the library), 34 tier 2 (saints people often look up), and 12 tier 3 (the hard cases of tradition and legend).
- **Pages:** the landing page (alias search, the Hodie block, and tiles), A–Z, a 12-month calendar with day pages, Writers who are saints, Saints of legend, the hagiography shelf (31 public-domain books with edition, imprint, translator, and rights evidence), Sources & method, and profiles.
- **Tier 1 saints** open their existing author page (`#/author/<id>`), which gains a Saint panel: status, tradition flag, labelled feast dates, New Advent, Vatican News, and CatholicSaints.Info links (in that order), and pointers into the hosted lives of the saints.
- **Tier 2 and 3 profiles** (`#/saints/<id>`, static `/saints/<id>/`): status with its source, tradition flag and note, link chips (New Advent, Vatican News, Wikipedia, Wikidata), labelled feast dates, works to read here and LibriVox audio, lives of the saints, and other names.
- **Search:** a `Saint` result group and an alias table (`data/saints-aliases.json`) that pins the exact saint ("Little Flower", "Therese", and "Thomas Aquinas"), or shows "Did you mean" for bare names such as "John".
- **Home page:** a Saints & Hagiography card next to Doctors of the Church, and an "On this feast day" line in the Hodie panel on days when Vatican News lists a saint in the guide.
- **Analytics:** `saint_open` (`saint_id`, `saint_tier`) through `BCAnalytics.track`.

## Data and build

```sh
python3 tools/import_saints_pilot.py --research /path/to/research   # research files -> data/saints.json
python3 tools/build_saints.py                                        # validate, alias table, data/saints.js
python3 tools/build_static.py                                        # /saints/ pages and sitemap
```

`data/saints.js` is about 310 KB, so it is lazy-loaded by `BCSaints.load()` rather than included as a script tag (a change from the spec's suggestion).

Every claim carries a `source_url`. Fields deliberately left out: emblems (phase 4; patronage now comes from the calendar, see "Profile additions"), the CatholicSaints.Info cross-check dates, and the 30 tier 2 and 3 name-match-only CatholicSaints.Info links. Wikidata birth years that fall after the death year (century-precision values) are dropped.

## Saints and their books

Each saint record links to the reading room three ways (`data/saints.json`, validated by `tools/build_saints.py`):

- `reading_room_works`: library works by the saint. A tier 1 writer's own books come from the work's `authorId` in `data/library.json`, so list here only what that cannot carry: a shared volume (the Apostolic Fathers for Clement, Ignatius, and Polycarp) or, for tier 2 saints, the Scripture books whose Douay-Rheims titles name them (the epistles of St. Paul, St. Peter, and St. John).
- `lives_about`: hagiography-shelf books about the saint (shelf ids).
- `works_about`: other library works about the saint (work ids): a life, a named chapter, or a novel in which the saint is a character. Add a link only when the title, a chapter title, or the text itself shows it. Novels are also listed in the top-level `novels` array and are labelled.

Saint profiles and the Saint panel on author pages show these under "Read about this saint"; work pages link back ("Saint:" or "Saints in this book:"), and the timeline lists them. When a hosted book by a saint arrives, set its `authorId`; when a book about a saint arrives, add it to `works_about`.

## Profile additions (December 22, 2026)

Two additions on every profile and every writer-saint's Saint panel, both built by `tools/build_saints.py` into `data/saints.js` and written into the static pages by `tools/build_static.py`:

- **In their own words** (`data/saints-words.json`, 27 saints with a hosted text): one short line copied exactly from the first hosted edition of a work the saint wrote, linked to its paragraph in the reader (`#/read/<work>/<edition>/<section>/<block>`). It must be the saint's own voice: never an editor, translator, compiler, or another speaker, and nothing from an adapted edition (Ignatius of Loyola's Principle and Foundation is left out because the only hosted edition is Coppens' adaptation; Catena Aurea is not used for Aquinas). A hard line wrap in the TXT counts as one space. `python3 tools/saints_words.py check` (also run by the build and `tests/test_saints_profile.py`) fails if a line is not verbatim in the named block, if the work is not the one the reader opens first, or if the saint is not in the guide. Helpers: `find <edition> <regex>` and `block <edition> <n>`. Not yet covered: Jerome (the hosted edition is Latin, so a line needs the labelled English beside it).
- **Patronage and a short facts line** (born, died, beatified, canonized, patronage) from `data/saints-days.json`, the facts-only calendar the owner approved on November 9, 2026 for "the existing saints and calendar features" (see [SAINTS-CALENDAR](SAINTS-CALENDAR.md)). Same data, same source credit (a "Facts from the calendar credited on the Resources page" line, no per-saint CatholicSaints.Info link), nothing new fetched. Only the first sentence of each fact is kept, parentheticals are dropped, and a patronage entry that is a bare count ("7 dioceses") is left out. Where the calendar's sources disagree (different days, or different birth or death details) the profile says so in the calendar's own neutral wording. `tools/saints_profile.py` builds both.

## The painted saint page (December 22, 2026)

Approved by the owner on December 22 ("much MUCH better"; "so far yes it looks good"). One template, `pageV2()` in `scripts/saints.js`, with two looks: a **painted** hero (a dark single-figure museum painting from `data/saints-art.json`, files in `assets/saint-art/`, caption and credit beside it) and a **simple** light hero for every saint without one. A part with no data is left out, never shown empty. Today the painted look is Peter (Ribera, Art Institute of Chicago 1993.60), Francis (Rubens, Chicago 1983.372), and Mary Magdalene (La Tour, Met 1978.517, canvas edge cropped); each opens at `#/saints/<id>` (`/saints/<id>/` static), and Francis keeps his author page behind an "as an author" link. A saint opens the simple look at `#/saints/preview/<id>` until the owner chooses it for everyone.

Parts, in order: hero (feast, born, died, canonized, beatified, patronage chips), In their own words (`data/saints-words.json`), A short life (`data/saints-lives.json`, one passage of a hosted pre-1931 life copied exactly, with its named printing and a note where the source's view needs one; `tools/saints_lives.py` checks it like the own-words lines), Start here (`data/saints-start.json`, one hosted book and one factual sentence about it), Read here (covers of hosted works by and about the saint), Related saints (`related` in the bundle: guide saints named in the saint's Wikidata family, teachers, and pupils by exact guide name, plus `data/saints-related.json`, each with a hosted block that names both), Keep the feast (a calendar link), At a glance, and a folded "Sources and where dates differ". The prayer card shows only where the prayer cards work has a named hosted prayer (`card` in the art data); a saint without one shows no card.

**At a glance** labels every fact with its source. From the saints calendar: born, died, beatified, canonized (date and pope), patronage. From Wikidata (CC0, one snapshot of 2026-12-22 in `data/saints-wikidata.json`, folded in by `tools/import_saints_wikidata.py` from two SPARQL result files; Wikidata's query service allows one request a minute): religious order, occupations, places of work and residence, family, teachers and pupils, burial place, cause of death, places of birth and death. From the Vatican News list: feast days. Wikidata's patron-of back-links are not used (they name chapels and parishes). Nothing is filled from memory, and where a source is silent the row is simply absent. The Book of Saints (1921) is the planned source for the short lives still missing, once the PC has read it; see the lives plan in the project files.

## Labels

Richard Rolle, Julian of Norwich, and Joachim of Fiore carry no "Saint" or "Blessed" label, since none is formally canonized or beatified: list them by name and historical role (owner, December 1, 2026; #195). Rolle's September 29 is his death date, not a feast.

## Dates

Three kinds of date, always labelled:

1. **Vatican News “Saint of the day”**: what that page lists. It includes saints of the Roman Martyrology who are not in the General Roman Calendar, so it is never presented as the official calendar.
2. **General Roman Calendar**: `null` for every saint, shown as "Not yet checked against the Roman Missal".
3. **Other calendars (Wikidata)**: P841 values, shown as unverified.

## Rights

- **CatholicSaints.Info is link-only.** Its robots.txt bars crawling and its terms forbid copying. No biographies are copied or fetched at build or run time. The separate approved facts-only calendar is documented in [SAINTS-CALENDAR](SAINTS-CALENDAR.md). Profile links appear only for the 139 hand-checked tier 1 matches (138 high confidence, plus Hippolytus at medium), after New Advent and Vatican News, with an archived copy link. No outreach to its author.
- No biographies are written in phase 1. Profiles show only sourced fields (status, dates, and the historicity note from the spec).
- The shelf connects hosted reading copies and external editions. Hosting follows the project’s pre-1931 rule and edition-specific evidence; see [CATALOG](CATALOG.md).
- Flagged authors (`hubAuthors` in `data/editorial-flags.json`) can never be saints in the guide; `build_saints.py` fails if one is.

## Tests

`tests/test_saints.py` (schema, counts, no tier 2 or 3 CatholicSaints.Info links, the 12 tradition flags, unique aliases, the alias JSON equal to the JS, the build being current, and static pages with canonicals) and `tests/saints.test.js` (key normalization, alias lookup, collisions, and day lists).

## Full-year calendar

See [SAINTS-CALENDAR](SAINTS-CALENDAR.md): one merged, facts-only list for every day of the year, built from `data/saints-days.json` when present.

## Deferred

- Phase 4: emblems in art.
- Further profile growth beyond the pilot. The full-year facts calendar and Hodie feature already exist; see [SAINTS-CALENDAR](SAINTS-CALENDAR.md).
- General Roman Calendar dates and ranks (Roman Missal check), and Dicastery for the Causes of Saints status checks.
- Roman Martyrology dates per saint, images, and short original biographies.
- CatholicSaints.Info links for tiers 2 and 3 remain unapproved; a hand check alone does not authorize publication.

## Prayer cards

`data/prayer-cards.json` holds the saints' prayer cards (a museum painting on the front, a short prayer on the back), rendered by `tools/prayer_cards.py` as the static page `/prayer-cards/` and as a "Pray with" block on the saint's profile or author page (the in-app pages read the same fields from `data/saints.js`, copied in by `tools/build_saints.py`). Rules: open-license art (CC0 or public domain) showing the right saint, one large figure in the dark Spanish and Dutch manner; the prayer copied exactly from a named printing, ideally a text we host, never composed; a doubtful attribution is labelled ("attributed to") or the prayer is left out. Add a card by adding an entry and `assets/prayer-cards/<saintId>.webp` (900x1260). Credits appear on `/credits/#images`.

## Corrections log

- **2026-12-24:** the calendar entry for Blessed Elisabetta Canori Mora (5 February) carried Agatha of Sicily's name list and death, and was linked to Agatha's guide page, so Agatha's page showed "Beatified 24 April 1994 by Pope John Paul II". The entry now holds only Elisabetta's own facts (Rome, 21 November 1774 to 5 February 1825, beatified 24 April 1994; the date is stated in John Paul II's address of 25 April 1994 on vatican.va) and is no longer linked to Agatha. Bede's "Canonized: 1899 by Pope Leo XIII" was removed: the Catholic Encyclopedia says Leo XIII decreed his feast and the title of Doctor in 1899, after a local cult that was never a canonization decree; the page still shows him as Doctor, 1899, Leo XIII. Found by script (death before birth, beatified or canonized by a modern pope for a death before 1000, beatified after canonized, beatified before death) over all 185 guide saints: 3 hits, 2 corrected, Benedict of Nursia (canonized 1220 by Honorius III) kept as a true medieval canonization.
