# SEO and discoverability (v17, 2026-10-26)

Bibliotheca Catholica (https://bibliothecacatholica.com) is a static site. Google sees the pre-rendered HTML that `tools/build_static.py` writes, so every rule below is applied there; `tests/test_seo.py` checks it.

## What each page carries

| Page type | Title | Description | H1 | JSON-LD | Visible extras |
|---|---|---|---|---|---|
| Home (`index.html`) | `HOME_TITLE` | `HOME_DESC` (150–160 chars) | "Bibliotheca Catholica" | WebSite, Organization | a short landing (design part 2, owner-approved): two sentences about the library and at most 25 links before the footer; every section is linked through the footer |
| Section index (`/authors/`, `/saints/`, …) | section name + site name | fitted, 120–160 chars | section name | BreadcrumbList | intro paragraph (`INTRO`) and breadcrumb |
| Author (`/author/<id>/`) | name + site name | fitted from the bio, era, and tags | author name | Person, BreadcrumbList | At a glance, More sources, breadcrumb |
| Work (`/work/<id>/`) | title + site name | fitted | work title | Book, BreadcrumbList | "By <author>", editions count, Rights link |
| Edition guide, reading list, saint | name + site name | fitted | name | BreadcrumbList | breadcrumb |
| About (`/about/`) | "About the library" + site name | fitted | "About the library" | BreadcrumbList | what is here, sources, rights, policy |

`fit(parts, extra)` builds a description from real data and adds only true, generic sentences (variants in `DESC_EXTRA`) until it is 150–160 characters; it never invents facts. Long text is cut at a word boundary.

## Rules

- One GA4 tag per page with `send_page_view: false` (unchanged).
- Nav and footer links are real paths. `app.js` intercepts them on the root page only.
- `sameAs`: GitHub and X only (verified). Add Substack or others only after confirming the profile belongs to the project.
- No `SearchAction` (search is a hash route and Google retired the sitelinks search box), no FAQ, review, or rating schema, no hidden text, no keyword stuffing.
- Flagged titles never appear on the home page or in the sitemap; flagged book pages stay `noindex`.
- No `lastmod` until accurate dates are available.
- Script and stylesheet tokens are content hashes (`content_tokens()` in `build_static.py`, December 20, 2026; `tests/test_content_tokens.py`): every local `scripts/`, `data/`, and `styles/` file, `app.js`, and `styles.css` that a page loads gets `?v=` from its own bytes, on every pre-rendered page and `/study/`. Google's renderer keeps a fetched script under the same URL for weeks; the hand token on `data/library.js` (unchanged from November 15) made Googlebot render newer work pages as "Work not found" and older ones with their thin November text, and Search Console then reported 23 `/work/` pages as "Duplicate, Google chose different canonical than user". Tokens in `tools/templates/index.html` are placeholders; do not bump them by hand.
- `_redirects` (maintained by hand, like `_headers`; `tests/test_redirects.py`): 301s only for paths with no page of their own (bare `/author/`, `/work/`, the retired `/isidore/` paths to `/library/`, and renamed downloads), each to a built page. Never redirect a missing page to the home page. A rebuilt EPUB gets a new hashed filename; add a line for the old one when it may have been linked.
- **Seasonal blocks (December 21, 2026; `tools/site_copy.py`):** copy tied to dates (the Christmas Novena through December 24, the Lent 2027 EPUB Pilot waitlist from December 25 to February 10, the footer's newsletter line) is wrapped in `<!-- season from=… until=… -->` markers with `data-show-from`/`data-show-until`. `build_static.py` keeps only what is in season on the build date (America/Chicago; `BC_TODAY` overrides it), and `BCSeason()` in `scripts/boot.js` flips blocks in the reader's own date. Committed data keeps every block. `tests/test_conversion_discoverability.py`.
- **Guides (December 21, 2026):** the two research guides under `/guides/` are linked from the footer's Study tools on every page, the home page, `/about/`, and `/magisterium/` (`site_copy.GUIDES`); before that no page linked to them.
- **Structured data added December 21, 2026:** `Dataset` on `/data/` (from `data/open/manifest.json`, CC0, one `DataDownload` per JSON and CSV file); `Book.author.sameAs` with the author's Wikidata item where `catholic-hub.json` records one (no work-level QIDs exist in the data yet); `Article.author` with a `url` on the guides. A `noindex` page carries no canonical link.
- **Citation and feeds in `llms.txt` (December 22, 2026):** `llms.txt` (committed, about 12 KB) and `/llms-full.txt` (`tools/build_llms_full.py`) carry a How to Cite section (work, chapter or story, and Summa article URL patterns; `#reading-p-N` paragraph anchors on chapter and story pages only, as `scripts/cite.js` implements), the open data files, the feeds, and the licensing split as `/licensing/` states it. `tests/test_geo.py` checks that every URL path in `llms.txt` is a built page or file. Keep both in step with `/licensing/` and `scripts/cite.js`.
- **Library filters in the URL (December 22, 2026):** `/library/?q=&topic=&format=&hosted=1&sort=` is restored on load and kept with `history.replaceState` (`scripts/library.js`; `tests/library-url.test.js`). It is a view of the same page, not a new one: the canonical stays `/library/` and nothing is added to the sitemap. Analytics never reads these parameters (only `utm_` tags).
- **Titles and descriptions fixed at the source (December 22, 2026):** `updateMeta()` in `app.js` rewrites the description after the app renders, by scraping page text. On a pre-rendered page opened at its own path it now keeps the description the HTML carries (`bootDesc()`), and a sentence that ends in a link loses the link text (`trimTail()`); before, `/work/confessions/` read "Augustine of Hippo Augustine looks back ...", saint pages carried a footnote, and `/library/` ended with "Choose a reading path". Saint pages (`s_desc()`, `saint_ld()`): description from status, years, Vatican News feast dates, the tradition flag, and hosted works; `Person` JSON-LD with life dates only when the record has both years after the Common Era and no tradition flag, `sameAs` the recorded Wikidata item, none for an archangel. Author descriptions (`name_variant()`): the dates, the role line, a second name form when the linked English Wikipedia article title differs (also shown under At a glance and in the title), and what the page offers (hosted titles, else counts). Chapter titles (`part_title()`): "Confessions, Book I" when the heading only repeats the number; otherwise "Heading (Work, label)", shortened to about 60 characters with the site name when a unique shorter form exists. `tests/test_seo.py`, `tests/meta_desc.test.js`.
- The JavaScript-off notice (`<noscript>`, `data-nosnippet`) sits after `</main>`, so text-only crawlers read the page's title, author, and edition first.
- `google3b007babfa8923a4.html`, `.well-known/atproto-did`, `404.html`'s redirect, `robots.txt` rules, `/rights/`, and `/takedown/` are not part of SEO edits.

## Owner steps outside the repo

Search Console: URL inspection, then Request indexing for `/`, `/authors/`, `/author/thomas-aquinas/`, and `/work/confessions/`; confirm the sitemap shows about 6,000 discovered URLs (6,001 on 2026-11-29; `build_static.py` prints the current count). Bing Webmaster Tools: import from Search Console. Link the site from the project's own profiles. Branded results usually take several weeks to settle.
