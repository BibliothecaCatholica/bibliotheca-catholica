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
