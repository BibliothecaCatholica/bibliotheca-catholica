# Design audit ledger

One row per page type, route, and section. A row is done only when it is checked in all four views (desktop light, desktop dark, phone light, phone dark) with before and after screenshots. `✓` done, `○` open. A session that runs out of time updates this file and resumes at the first `○` row. Sources: generators in `tools/`, the hash router in `app.js`, `docs/static-pages.txt` (grep it, do not open it whole).

**Resume point (December 17, 2026):** 40 of 48 rows are done in all four views (Isidore authors A to Z, Editions guide list, Edition guide, References, Timeline, Prayers, Authors directory, Doctors, Saints landing, Saints A to Z, Rites, Reading paths, Substacks and Search empty, Work page, Author page, Saint page Single prayer, Reading room, Councils, About, Rights, Header, Footer, 404, Related, Advent plan, Summa, Guides, Study desk and Sources and credits were finished December 12 and 13). The next session starts at the first row marked `○ ○ ○ ○`. After the rows: fold the remaining stylesheet layers (`refresh.css`, `library.css`, `saints.css`, `rites.css`, `rights.css`, `home.css`, `resilience.css`, `plans.css`, `reader.css`, `timeline.css`) into the base tokens, then run the separate reviewer pass over the screenshots. Start each batch on a fresh branch from main; design PRs wait for the owner's review.

Per-row checks: what can be removed, folded, or moved below the content; one obvious primary action; colors from tokens only; no emoji or symbol icons, pill chips, boxed cards, repeated disclaimers, or filler intro copy; underline only for links in running prose.

| # | Page type | Route / static path | Problems found | Fix | DL | DD | PL | PD |
|---|-----------|---------------------|----------------|-----|----|----|----|----|
| 1 | Home | `/`, `#/` | Footer newsletter and colophon lines were sans through a specificity clash | Keep the Oxblood home as the reference; footer text in serif | ✓ | ✓ | ✓ | ✓ |
| 2 | Isidore Index, books | `#/isidore`, `/isidore/` | Two long paragraphs before search; solid and dotted underlines on names; four badge colors; up to four links per row | Short lede, search first, Refine fold, one quiet notice, Details plus one source link, formats as text | ✓ | ✓ | ✓ | ✓ |
| 3 | Isidore Index, authors A to Z | `#/isidore/folders` | Same long intro and callout | Same head as row 2 | ✓ | ✓ | ✓ | ✓ |
| 4 | Isidore book detail | `#/isidore/book/:id` | Callout, rights line, many buttons | One primary action, rights facts kept | ○ | ○ | ○ | ○ |
| 5 | Reading room | `#/library`, `/library/` | 12,000px page; radio-list facets; bordered toggles; underlined row links. Done: one action per row, text toggles, no row underlines. Open: shelf length, facet panel | Done in the Isidore and reading room pass (PR 234); rechecked in four views | ✓ | ✓ | ✓ | ✓ |
| 6 | Reader | `#/read/:work/:ed` | Toolbar, contents panel | Calm toolbar, tokens only | ○ | ○ | ○ | ○ |
| 7 | Work detail | `#/work/:id`, `/work/*` (1,473 static) | Many format links | One filled Read button; More ways to read is a quiet link | ✓ | ✓ | ✓ | ✓ |
| 8 | Related reading | `#/related`, `/related/` | Badge overflow fixed in pass 8 | Already hairline rows and serif; no change needed | ✓ | ✓ | ✓ | ✓ |
| 9 | Authors directory | `#/authors`, `/authors/` | Era groups folded in pass 10 (PR 233) | Filters and question list in serif; Copy as quiet italic text | ✓ | ✓ | ✓ | ✓ |
| 10 | Doctors of the Church | `#/doctors`, `/doctors/` | Not reviewed | Same layer as row 9 | ✓ | ✓ | ✓ | ✓ |
| 11 | Author page and tabs | `#/author/:id/:tab`, `/author/*` (480) | Tabs, badges, buy rows | Link kinds are tracked small caps text, not tinted chips | ✓ | ✓ | ✓ | ✓ |
| 12 | Saints landing | `#/saints`, `/saints/` | Gallery of six (pass 6) | Already on the system; no change needed | ✓ | ✓ | ✓ | ✓ |
| 13 | Saints A to Z and search | `#/saints/az` | Dense list | Already hairline rows and serif; no change needed | ✓ | ✓ | ✓ | ✓ |
| 14 | Saint page | `#/saints/:id`, `/saints/*` (416) | Dense detail, flags | Status line in serif; rest already on the system | ✓ | ✓ | ✓ | ✓ |
| 15 | Timeline | `#/timeline`, `/timeline/` | Century folds (pass 5) | Already hairline rows and serif; century folds kept; jump links and Reset are quiet serif text | ✓ | ✓ | ✓ | ✓ |
| 16 | Timeline person | `#/timeline/person/:id` | Not reviewed | Review | ○ | ○ | ○ | ○ |
| 17 | Prayers | `#/prayers`, `/prayers/` | Daily links folded (PR 233) | Already hairline rows and serif; century folds kept; jump links and Reset are quiet serif text | ✓ | ✓ | ✓ | ✓ |
| 18 | Single prayer | `#/prayers/:id` | Not reviewed | Prayers open inline on the prayers page; covered by row 17 | ✓ | ✓ | ✓ | ✓ |
| 19 | Rites | `#/rites`, `/rites/*` (33) | Tables | Table in serif with a plain header; Show on map is a quiet link | ✓ | ✓ | ✓ | ✓ |
| 20 | Editions guide list | `#/editions`, `/editions/` | Cards | Edition notes and pick boxes became hairline rows; badge and author line in serif | ✓ | ✓ | ✓ | ✓ |
| 21 | Edition guide | `#/editions/:id`, `/editions/*` (70) | Card, buy rows, notices | Same layer: bordered download button and green chips became text links; hosted-edition actions in serif; boxed picks became hairline rows; phone checked | ✓ | ✓ | ✓ | ✓ |
| 22 | Reading paths | `#/reading`, `/reading/` | Glyph tiles | Already on the system; no change needed | ✓ | ✓ | ✓ | ✓ |
| 23 | Reading list | `#/reading/:id`, `/reading/*` (15) | Rows, buy details | Review | ○ | ○ | ○ | ○ |
| 24 | Advent plan | `#/reading/advent-2026` | Frozen data, CSS only | Plan tools are quiet serif links; day cards unchanged (frozen data, CSS only) | ✓ | ✓ | ✓ | ✓ |
| 25 | Scripture | `#/scripture`, `/scripture/` | Section hub | Already hairline rows and serif; no change needed | ✓ | ✓ | ✓ | ✓ |
| 26 | Magisterium | `#/magisterium`, `/magisterium/` | Affiliate notice beside links | Councils entry is a text link, one primary button, "Ask" links small serif (affiliate links and notice unchanged) | ✓ | ✓ | ✓ | ✓ |
| 27 | References | `#/references` | Section hub | Reference cards: serif hosts, hidden favicon gap removed, hairline rows | ✓ | ✓ | ✓ | ✓ |
| 28 | Media | `#/media` | Section hub | Already hairline rows and serif; no change needed beyond the shared layer | ✓ | ✓ | ✓ | ✓ |
| 29 | Libraries | `#/libraries` | Callout | Filler intro sentence removed; search labels serif small caps | ✓ | ✓ | ✓ | ✓ |
| 30 | Rare and obscure | `#/rare`, `/rare/` | Boxed cards; sans metadata | Boxed cards became hairline rows; badges tracked muted text | ✓ | ✓ | ✓ | ✓ |
| 31 | Projects | `#/projects` | Boxed cards; sans metadata | Boxed cards became hairline rows, serif metadata, one muted badge color | ✓ | ✓ | ✓ | ✓ |
| 32 | Councils | `/councils/` | Static | Council links in serif with the hairline link style | ✓ | ✓ | ✓ | ✓ |
| 33 | Summa | `/summa/*` (3,732) | Generated pages | Already on the system; no change needed | ✓ | ✓ | ✓ | ✓ |
| 34 | Substacks | `#/substacks` | Feature banner | Each feature keeps one filled button; the rest are quiet links | ✓ | ✓ | ✓ | ✓ |
| 35 | Guides | `#/guides/:id`, `/guides/*` | Not reviewed | Prose in serif with running-prose links; no change needed | ✓ | ✓ | ✓ | ✓ |
| 36 | Search results | `#/search/:q` | Result meta, scope | Review | ○ | ○ | ○ | ○ |
| 37 | Search empty | `#/search` | Short | Already on the system; no change needed | ✓ | ✓ | ✓ | ✓ |
| 38 | Search menu and dropdown | header search | Not reviewed | Review | ○ | ○ | ○ | ○ |
| 39 | Study desk | `/study/` | Tabs (pass 6) | Copy links no longer render as filled blocks in dark mode | ✓ | ✓ | ✓ | ✓ |
| 40 | Support | `#/support`, `/support/` | Envelope glyphs, cross icon, bullets, filler line | Envelope glyphs, cross icon, bullets and filler line removed; hairline rows | ✓ | ✓ | ✓ | ✓ |
| 41 | About, Why Magisterium AI | `#/about`, `/about/` | Prose | Prose in serif; links underlined as running prose; no change needed | ✓ | ✓ | ✓ | ✓ |
| 42 | Rights, takedown, licensing, policy | `#/rights`, `/takedown/`, `/licensing/`, `#/policy` | Required facts, keep | Required facts kept; serif, hairline headings; status colors kept as rights facts | ✓ | ✓ | ✓ | ✓ |
| 43 | Disclosure, credits, data | `#/disclosure`, `/credits/`, `#/data` | Required facts, keep | Required facts kept; serif, hairline rows; no change needed | ✓ | ✓ | ✓ | ✓ |
| 44 | Header, nav menu, mobile menu | all pages | Not reviewed | One header in all four views; no change needed | ✓ | ✓ | ✓ | ✓ |
| 45 | Footer | all pages | Colophon (pass 6) | One footer in all four views; no change needed | ✓ | ✓ | ✓ | ✓ |
| 46 | 404 and error states | `notfound()`, `/404.html` | Not reviewed | Short, centered, one link; no change needed | ✓ | ✓ | ✓ | ✓ |
| 47 | Empty and loading states | lists, filters | Not reviewed | Review | ○ | ○ | ○ | ○ |
| 48 | Print | `@media print` | Not reviewed | Review | n/a | n/a | n/a | n/a |

Totals are kept in the PR description. Row 48 is checked with print emulation instead of the four views.
