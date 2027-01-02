# Design rules

The site is a calm reading library: few choices on a screen, type doing the work, light used as a signal, and the engravings and portraits as the only decoration. One system covers every page and both themes. The owner's full design sweep of December 10, 2026 replaced the earlier pass-by-pass rules with this description and may change any design rule here, in markup, generators, scripts, CSS, interface copy, and the tests that pin the old look. Content is outside it: hosted words, rights facts and source records, required credits and disclosures, URLs, reader data, analytics, and accessibility do not change. Per-page status is in `design-audit.md` (private `bibliotheca-ops` repository, `site-notes/docs/`).

## Shape and light

- **Two shapes:** the arch (saints, authors) and the circle (icons, glyph rings). Rectangles are for text and rows, and for the full-width painted heroes (home and the reading room), whose edges fade into the oxblood ground with a mask, never a border. Corners on controls are 6 px.
- **Light is a signal:** gold (`--gold`, `#f4d58a` on dark grounds, `--gold-ink` on ivory) marks the one current or primary thing, a focus, or a hairline. A soft glow (`--illum`, `--glow`) appears only on the home hero and on keyboard focus of fields. Motion has a clear start and end, follows an action or a single load, and is off under `prefers-reduced-motion`.
- **Palette:** ivory `#faf6ec` page, ink `#1c1a2e` text, oxblood `#8b1e2d` rubric (`#e8838c` in dark), the oxblood gradient `#2a0a12`, `#561826` at 62 percent, `#8a3a30` for bands and the home hero. Dark mode inverts ground and text. Colors come from tokens in `:root` and `[data-theme=dark]` (`styles.css`); no one-off hex in a page rule. No Google four-color dots, sparkles, AI gradients, or pulsing badges.

## Type

- **Serif for reading.** Headings are `--display` (Cormorant Garamond), text is `--serif` (EB Garamond). Sans (`--sans`) is only for small controls: buttons, form fields, and the navigation. No new fonts.
- **Measure:** running text at 60 to 70 characters (`max-width: 66ch`); the reader column is `26em`.
- **Labels** (section labels, footer headings, filter labels) are serif small caps (`font-variant-caps: all-small-caps; letter-spacing: .06em`).
- **Numerals** in running text are old-style; tables and counters use lining figures.
- **Scale:** type 14, 16, 18, 21, 26, 34, 48 px (`--t-xs` to `--t-3xl`); spacing 4, 8, 12, 16, 24, 32, 48, 64 px (`--s-1` to `--s-8`). No other sizes in new rules. The home hero title is the one exception.

## Links, buttons, and rows

- **Underline only for links inside running prose** (paragraphs, definitions, notices, captions). In prose it is a one-pixel gold hairline that thickens on hover and focus, a second cue beyond color. Lists, rows, navigation, tabs, filters, chips, and jump bars have **no underline at rest**: the current item is marked by an oxblood color and a gold hairline under it, and hover and focus add the hairline and keep the focus ring, so no state relies on color alone. Hosted book text keeps its own faint underline.
- **Buttons, three styles:** filled primary `.btn` (at most one per screen, the one thing the page wants), outlined secondary `.btn.ghost`, and text. Gold buttons are only on the oxblood hero. Icon buttons (theme, menu) stay square.
- **Rows, not cards:** a list of works, editions, people, or links is a list of rows on hairline dividers: a title link, one muted line, and at most one or two quiet actions in serif italic. No pill chips, no emoji or symbol icons, no bordered card inside a bordered panel, no shadows. A container has a border or a tint, never both.
- **Badges** are small tracked text separated by middots, in one muted color; status is never a colored pill.
- **Filters** are folded under one quiet "Refine" or "Filters" toggle unless a filter is active; the search field comes first.
- **Notices** are one muted italic serif line (`.notice`), once per page, beside what they concern (see Notices below).
- **Page head:** an eyebrow, one title, one line of standfirst, and a short gold hairline; pages with an engraving use the oxblood band (`.page-head.has-art`).
- **Icons** are gold-ringed circles with a serif glyph in text presentation.
- **Disclosures** (`<details>`) fold evidence, method, and secondary choices; their summaries are 17 px serif with a gold chevron.
- **Focus** outlines use `--focus` (`#1f3a5f` light, `#e9c46a` dark), on keyboard focus only.

## Portraits

List thumbnails are the self-hosted public-domain set in `assets/portraits/` (160 px WebP, `data/portraits.json` with checksums and credits, from `tools/fetch_portraits.py`), in small gold-hairlined arches; anything else shows a quiet initial. Person pages show the larger Wikimedia image with its credit beneath. The saints landing and the home pool use the 600 px originals in `assets/home-portraits` (a pool portrait must be a public-domain original at least 600 px wide).

## Home

`home_hero()` and `home_paths()` in `tools/site_copy.py`, `styles.css` (the painted-look block at the end). The oxblood hero (`--v2-ground`) holds Piazzetta's Martyrdom of Saint James (1722, San Stae, Venice; public domain, credited on the page and on /credits/; record and checksums in `data/painted-art.json`), built by `tools/make_home_hero.py <source image>` into one wide picture on the oxblood ground (painting at the right, its left side fading into the ground so the title sits on the dark side; the same file at every size, phones show its right part), with "Tolle Lege" (the h1; the site name is visually hidden), one gold "Enter the reading room" button, and "Help me choose a book" as a text link, with the credit line under the button. The header turns oxblood on pages whose first screen is a painted hero. The body has the Today link, four saints in tall arches that rotate by the reader's day (`homeSaints()` in `app.js`, six in `HOME_POOL`; the fixed four are the no-JavaScript and crawler view), "All saints and authors", and one Magisterium AI block (short paragraph, one outlined button with `rel="noopener sponsored"`, and the non-endorsement note and affiliate line directly beneath). Newsletter, About, and Explore live in the footer.

## Catalogue pages

Design refresh, owner's pick of November 17, 2026 ([design directions](research/design-directions-2026-11.md)): the reading room is the "Faceted catalogue" (v1) and the author index the "Printed shelf list" (v2).
- **Reading room** (`library()` in `scripts/library.js`, `styles/library.css`): a facet column beside the shelves. Find a work, Subject as radio buttons with counts (one choice, as before), Format, and Hosted here only (renamed from Read on this site, P2, November 29, 2026); the column is sticky on wide screens and sits above the results on phones. The shelves of rows, the four-per-shelf preview, and "See all" links are unchanged. The same `filter_use` events as before. Since P2 (November 29, 2026) the catalog is headed "All works in the reading room" (first "Curated Catalog") with a one-click "Hosted here only" toggle, subjects with fewer than five works sit on a broader shelf (display only), and Recently added groups one author's additions on one day into one row.
- **Author index and Doctors** (`authors()` in `app.js`, `styles.css`): one filter bar (Find, Era, Type, Order) with the count, a jump line of eras with counts, and names with dates in two columns under a small-caps era heading. No portraits or descriptions in the index; they stay on each author page. No pill chips.
- **Form fields** use the `--field` border (`#94805c` light, `#84796a` dark), at least 3:1 against every background, and are 44 px tall.

## Reading pages

Design refresh, owner's pick of November 17, 2026: the "Margin contents" (v2) shown only at the start of each part, with the "Chapter strip" (v3) endings ([design directions](research/design-directions-2026-11.md)). `part_pages()` in `tools/build_static.py`, `styles/library.css`.
- **Contents at the start:** the book's title, author, and contents sit in a left column beside the opener, with the current part marked (`aria-current`) and "Chapter N of M" under them. They scroll away with the opener; nothing stays pinned while reading. On phones they fold into a closed "Contents" disclosure above the opener.
- **Measure and leading:** the text column stays 26em; static chapter pages use a line height of 1.65.
- **Continue reading:** each part but the last ends with the ornament, "End of …", and a block with "Next: N. Title" and the next part's first sentence, quoted from the hosted text (display only; underscores dropped), then the reading-room link.
- **End of the book:** the last part ends with three ornaments, "Finis", and a centered colophon of facts already in the records: the work, the edition and its release, length, checked date, the TXT file and its SHA-256, other formats, and the typefaces. Rights and quality notes stay in the Edition details (once per page). The section is `.end-colophon`; the one-line `.colophon` of the Sources and credits page (rights basis, source, checked date, and a link to the full record on `/credits/`) follows the Gutenberg sentence.
- New blocks use only faces the page already loads: the quoted sentence is roman with CSS quotation marks and "Finis" is in small capitals, so no italic font file is fetched for them (an extra face cost 2 Lighthouse points).
- The Gutenberg sentence, the prev/next pager, and the Edition details stay after the text. The contents list no longer repeats after the pager. Print hides the contents and the Continue block.

## Licensing & credits

Design refresh, owner's pick of November 17, 2026: "Contents rail" ([design directions](research/design-directions-2026-11.md)); `licensing_html()` in `tools/rights_pages.py`, `styles/rights.css`. The page shows `LICENSING.md` word for word; only the layout changes.
- No panel border around the text. A sticky "On this page" list sits beside it on wide screens (Summary, the five numbered sections, then Rights & Permissions and Takedown requests) and becomes a two-column list above the text on phones.
- The list uses buttons that scroll to a section and move focus to its heading (`.lic-j` in `app.js`), not `#anchors`: the hash router would read an anchor as a route and count a page view.
- The summary table keeps its stacked, labelled rows on phones; its header is small sans over a dark rule, the Material column in semibold.

## Navigation and footer

Design refresh, owner's pick of November 17, 2026: "Masthead" ([design directions](research/design-directions-2026-11.md)); the header and footer markup in `index.html` are unchanged, and the rules are the last block of `styles/refresh.css`.
- **Masthead (1000 px and wider):** the search field on the left, the cross and the wordmark centered with "free to read, free to keep" in small capitals under it, Support and the theme button on the right. The header stays sticky at about its former height, because the reader, the author tabs, and the editions page measure it.
- **Sections:** one row on a hairline, in serif small capitals (18 px, `.06em`), centered. The current section is burgundy with a gold hairline under it; no filled pill. Phones keep the search, theme, and menu buttons; the open menu is a list of full-width rows (48 px), the current section in burgundy.
- **Redesign (December 9, 2026):** the header was Read, Explore, Pray (each with a list), Search, and Support; since the December 30 overhaul it is Library, People, Pray, Resources, Search, and Support, and the notes below about the first tap opening a list apply to the lists that remain. Search is a link to `/search/` that, with JavaScript, opens the search field under the masthead at any width (`.nav-search` in `app.js`). The footer has the newsletter and four columns: Study tools, Libraries, About, and Rights & disclosure. Every earlier header and footer destination is still in one of them. On touch tablets wider than 720 px (hover: none), the first tap on Read, Explore, or Pray opens its list (`nav-open`) and the second follows the link; footer and home links keep a 28 px minimum target. Since December 22, 2026 "Sources and credits" is reached through "Licensing & credits", which links it at the top, not by its own footer link.
- **Footer:** `.footer-intro` (the project's name, description, newsletter line, and the non-affiliation and social-account lines) alongside `.footer-groups` in three link columns (`Read`, `Explore & tools`, `The project`), serif links in `--ink2`, small-caps headings in `--gold-ink`, and one sans credit line.
- **Focus:** outlines use `--focus` (`#1f3a5f` light, `#e9c46a` dark), not gold, which was 2.78:1 on the light background.

## Containers

- A container has **a border or a tint, never both**, and no shadow.
- **No bordered card inside a bordered panel.**
- Prefer **rows separated by hairline dividers** to grids of cards. A list of works, editions, or links is a list of rows.

## Notices

- Each notice appears **once** on a page, at the **smallest legible size** (14 px), **nearest the thing it concerns**.
- Longer evidence (rights notes, checked dates, method, licence text) sits behind a `<details>` disclosure on the same page, or at the end of the text in the reader. It is never removed from the page source.
- Caveats that apply to the whole site ("listing is not endorsement", "files are served by the original library", "dates are distinct") live once on the policy or about page, not on primary surfaces.
- Required notices (the FTC affiliate line beside affiliate links, Project Gutenberg notices, Wikipedia and portrait credits, rights badges, editorial context notes on flagged titles) are never removed; they are made small and placed beside what they concern. Wikipedia and portrait credits are kept in full on Sources and credits, with a small link beside what they concern.
- Placement since the owner rule change of November 14, 2026 ([PROJECT-RULES](PROJECT-RULES.md) rules 2, 7, 10, and 11): the Gutenberg notice is the licence's own 1.E.1 sentence, verbatim, once per page after the text; quality labels only in the edition details; the affiliate line "Affiliate links: we may earn a commission. Details." once per page; rights badges only on a record's or edition's own page; the footer in two link columns with one line of credits.
- Credits placement since the owner direction of November 15, 2026 (rules 2, 10, and 11): full credits and rights records live on one **Sources and credits** page (`/credits/`), generated from data with a stable anchor per entry. A book ends with a one-line colophon (rights basis, source, checked date, and a link to its record) after the source's notice; an author page shows a small "Image credit" or "Text credit" link instead of the credit text. The affiliate line, the Gutenberg sentence, context notes, and the takedown link are unchanged.
- **Painting credits (December 23, 2026):** every painting shown at the top of a page is credited in the "Paintings" section of `/credits/`, driven by one list, `PAINTINGS` in `tools/credits_page.py`.
  1. To credit a new painting, append ONE dict to `PAINTINGS` with `id` (anchor), `used` (page name), `href`, `title`, `artist`, `date`, `museum` (with accession or inventory number), `license` (license and source line), and optionally `source` (URL) and `note`.
  2. Plain text only, no dashes or en-dashes; keep the existing anchors (`home-engraving`, `art-library`, `art-prayers`).
  3. Record the files and checksums in `data/painted-art.json`; the short line under the picture comes from `PAINTED_SHORT` in `tools/site_copy.py`.
  4. `tests/test_credits_page.py` fails if an entry lacks a field or is missing from `/credits/`.

## Editions

Designed editions (Part D; the Orthodoxy pilot, November 15, 2026) read as books. The parts below come from `PART_D` in `tools/build_text_pages.py` and `.edition-designed` in `styles/library.css`.
- **Paragraphs:** first-line indents of 1.5em and no space between paragraphs. The first paragraph after a heading is not indented and carries a drop cap. Verse, headings, and the title page keep their own spacing.
- **Chapter opener:** a small-caps "Chapter" label, a large burgundy numeral, the title, and one gold ornament (❦). On static chapter pages it replaces the page head and buttons above the text. In the reader the label and ornament are CSS, so the text still comes only from the TXT.
- **Chapter ending:** the ornament, "End of Chapter N", and a link to the next chapter (and, on chapter pages, to the reading room). On static chapter pages the link is a Continue reading block (see Reading pages).
- **Work page as a title page:** a facts line computed from the TXT (words and reading time at 230 words a minute), the reading actions (below), and "About this edition". Full source and rights stay behind the edition row's toggle.
- **Reading actions (owner, December 6, 2026):** every work page with a hosted text leads with one filled "Read" ("Read here" on unmapped works) and one outlined "More ways to read" button beside it. That button opens a tinted panel of compact rows: Excerpt (where there is one), Listen (LibriVox, short labels with the full title in the tooltip), Download (this edition's EPUB first, then the plain text and "EPUB help"; outside copies on a small "Other copies" line), Find in a library, and Buy in print last with the one disclosure line under it. The panel starts closed. Works with no hosted text show it open under "Ways to read". In the app it is a button with `aria-expanded` (`work()` in `scripts/library.js`); on the static page it is a `<details>`, so it works without JavaScript (`reading_actions()` in `tools/build_static.py`). It replaced the "Other ways to read" section and the Listen and Download links beside Read. Print hides it.
- **Print:** each chapter starts a new page.
- **Covers:** design C, "Banded": a burgundy upper panel with the title in cream capitals and the category with its ornament, a gold rule, and a cream band with the author and the cross. Volumes and same-titled works carry a gold volume line. Every hosted edition has one (`tools/covers.py --build`; SVG source, WebP 480 by 720, social JPEG 1200 by 630, checksums in `data/covers.json`). Used beside the title on work pages, small in library rows and author lists, as the social image of a work's pages, first in print, and as the EPUB cover. The site's own `assets/og-image.png` stays for every other page.

## Pages with their own rules

- **Saints landing:** one line of ways in, a gallery of six large arches, then "All N saints, A to Z". **Timeline:** centuries fold (first open), a gold chevron marks each card. **Authors directory:** eras fold (first open, an era jump opens its section). **Prayers:** two daily links, the rest folded. **Study desk (`/study/`):** one tool at a time with JavaScript, all on the page without it; its masthead is the shared header spliced at build (`<!-- site-header -->`), run by `scripts/chrome.js`.
- **Reading room rows:** a cover only once loaded (`ld` and `gone` classes in `scripts/library.js`), one action per row ("Read here" or "Read at source"; "Find a copy" only for works with neither).
- **Header:** Library, People, Pray, Resources, Search, Support (lists open on hover or focus; the list sits on the same oxblood as the bar with a gold hairline and no shadow, and fades in over 160 ms unless the reader prefers reduced motion); the current section is oxblood with a gold hairline. Choosing a link in a list closes it (`setNav` in `app.js`, mirrored in `chrome.js`).
- **Footer:** a quiet colophon: gold hairline, serif small-caps headings, centered credit line; every destination still present.
- **Reader:** quiet serif toolbar and contents; only the current section is oxblood.

## Accessibility

Visible focus on every control, keyboard access, contrast of at least 4.5:1 for text in both themes, fixed image dimensions so nothing jumps while loading, and no horizontal overflow at 390 px.

