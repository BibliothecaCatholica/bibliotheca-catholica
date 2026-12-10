# Design rules

The site should read as a calm reading library: few choices per screen, type doing the work, and portraits of the saints and authors as the visual interest. These rules apply to every page and to both themes. When a rule here and the existing code disagree, follow the code and record the mismatch (AGENTS.md rule 11). The owner approved this pass on November 12, 2026.

## Type

- **Serif for reading.** Everything a reader reads (titles, headings, descriptions, notes, rows, the hosted texts) is set in the existing serifs: `--display` (Cormorant Garamond) for headings and `--serif` (EB Garamond) for text. Sans-serif (`--sans`) is only for small controls: buttons, form fields, the toolbar, and the navigation.
- **Measure.** Running text sits at 60 to 70 characters a line (`max-width: 66ch` on prose). The reader's text column is `26em`, measured at a median of 67 characters a line in EB Garamond at every text size; because it is in em, it holds when the reader changes the size.
- **Labels** (section labels, footer headings, filter labels) are serif small caps (`font-variant-caps: all-small-caps; letter-spacing: .06em`), not tracked uppercase sans. Status badges and rights chips are indicators, not labels: they stay small sans.
- **Numerals** in running text are old-style (`font-variant-numeric: oldstyle-nums`); tables and counters may use lining figures.
- **One type scale:** 14, 16, 18, 21, 26, 34, 48 px (`--t-xs` to `--t-3xl`). **One spacing scale:** 4, 8, 12, 16, 24, 32, 48, 64 px (`--s-1` to `--s-8`). No other sizes in new rules.
- No new fonts.

## Controls

Exactly three styles:

1. **Filled primary** (`.btn`): rubric fill. **At most one per screen.** It is the single thing the page wants you to do (for example "Read here", "Enter the reading room").
2. **Outlined secondary** (`.btn.ghost`): a hairline rubric border, no fill.
3. **Text link**: underlined serif or small sans, rubric. Use this for everything else, including rows of actions.

Gold buttons (`.btn.gold`) and pill buttons are retired, and so is the filled pill for the current section (it is underlined). Buttons have 6 px corners, not pills. Icon buttons (theme, menu) keep their square shape.

## Portraits

List thumbnails (home row, author and saint rows) are the self-hosted public-domain set in `assets/portraits/` (160 px WebP, `data/portraits.json` with checksums and credits, from `tools/fetch_portraits.py`), drawn at a fixed size with lazy loading; anything else shows a quiet initial. Person pages show the larger Wikimedia image with its credit line beneath.

## Home

Redesign, owner's brief of December 9, 2026 (supersedes "Saints first" of November 17); `home_hero()`, `home_paths()` in `tools/site_copy.py`, `ask_block('home')` in `tools/study_partner.py`, `styles/home.css`.
- **Hero:** full-width gradient `#2a0a12` to `#561826` (62%) to `#8a3a30`; Doré's Empyrean (Paradiso XXXI) cropped to a circle with a gold glow that brightens slowly once on load (off for reduced motion); "Tolle Lege" (the h1, with the site name visually hidden), one line, one gold (`#f4d58a`) button "Enter the reading room", and "Help me choose a book" as a text link. The credit line stays under the circle. The hero title is the one size outside the type scale.
- **Palette:** ivory `#faf6ec` page and ink `#1c1a2e` text, now site-wide (owner, December 9, 2026): the variables sit in `:root` and `[data-theme=dark]` in `styles.css`, the old paper-and-brown palette and the page background gradients are gone, and the rubric stays oxblood (`#8b1e2d`, `#e8838c` in dark). Dark mode inverts it: `#1c1a2e` page, `#faf6ec` text, `#f4d58a` gold.
- **Body:** the Today link, four saints in tall arched frames (Augustine, Aquinas, Teresa of Ávila, Newman; `HOME_PEOPLE`, `HOME_BEGIN`) with name, dates ("354 to 430"), and a starting work, which rotate by the reader's own day: with JavaScript `homeSaints()` in `app.js` shows four of the six in `HOME_POOL` (the four above plus Bede the Venerable and Catherine of Siena; `homePool` in `data/site-copy.js`), one step a day, and the fixed four stay as the no-JavaScript and crawler view. Pool portraits must be public-domain originals at least 600 px wide (Therese of Lisieux, Ignatius of Loyola, and Jerome were tried and are too small); then "All saints and authors" (to `/authors/`); then one Magisterium AI block: a short paragraph, one outlined button (`rel="noopener sponsored"`), and the non-endorsement note and affiliate line directly beneath, no sample questions. The newsletter, About, and Explore rows left the body; the footer carries them.
- Mismatch recorded: "Gold buttons are retired" above, and the 8-portrait home and Explore rows of the earlier pass, no longer hold on the home page by the owner's explicit request. Portraits are the 160 px self-hosted set, shown at most 200 px wide.

## Catalogue pages

Design refresh, owner's pick of November 17, 2026 ([design directions](research/design-directions-2026-11.md)): the reading room is the "Faceted catalogue" (v1) and the author index the "Printed shelf list" (v2).
- **Reading room** (`library()` in `scripts/library.js`, `styles/library.css`): a facet column beside the shelves. Find a work, Subject as radio buttons with counts (one choice, as before), Format, and Hosted here only (renamed from Read on this site, P2, November 29, 2026); the column is sticky on wide screens and sits above the results on phones. The shelves of rows, the six-per-shelf preview, and "See all" links are unchanged. The same `filter_use` events as before. Since P2 (November 29, 2026) the catalog is headed "Curated Catalog" with a one-click "Hosted here only" toggle, subjects with fewer than five works sit on a broader shelf (display only), and Recently added groups one author's additions on one day into one row.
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
- **Masthead (1000 px and wider):** the search field on the left, the cross and the wordmark centered with "a library of libraries" in small capitals under it, Support and the theme button on the right. The header stays sticky at about its former height, because the reader, the author tabs, and the editions page measure it.
- **Sections:** one row on a hairline, in serif small capitals (18 px, `.06em`), centered. The current section is burgundy with a 2 px underline; no filled pill. Phones keep the search, theme, and menu buttons; the open menu is a list of full-width rows (48 px), the current section in burgundy.
- **Redesign (December 9, 2026):** the header is Read, Explore, Pray (each with a list), Search, and Support. Search is a link to `/search/` that, with JavaScript, opens the search field under the masthead at any width (`.nav-search` in `app.js`). The footer has the newsletter and four columns: Study tools, Libraries, About, and Rights & disclosure. Every earlier header and footer destination is still in one of them. On touch tablets wider than 720 px (hover: none), the first tap on Read, Explore, or Pray opens its list (`nav-open`) and the second follows the link; footer and home links keep a 28 px minimum target.
- **Section groups (P1, November 29, 2026, superseded by the redesign above):** five group links (Read, Explore, Index & Tools, Prayer, About & Support) replace the eight sections. Each opens its hub page, and its list of pages opens below it on hover or keyboard focus (`:focus-within`, so it works without JavaScript); Escape closes it. The phone menu shows every list in two columns and scrolls inside the header. The header height is unchanged. This supersedes "the header markup in index.html is unchanged" above.
- **Footer:** `.footer-intro` (the project's name, description, newsletter line, and "About this independent project") alongside `.footer-groups` in three link columns (`Read`, `Explore & tools`, `The project`), serif links in `--ink2`, small-caps headings in `--gold-ink`, and one sans credit line.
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

## Editions

Designed editions (Part D; the Orthodoxy pilot, November 15, 2026) read as books. The parts below come from `PART_D` in `tools/build_text_pages.py` and `.edition-designed` in `styles/library.css`.
- **Paragraphs:** first-line indents of 1.5em and no space between paragraphs. The first paragraph after a heading is not indented and carries a drop cap. Verse, headings, and the title page keep their own spacing.
- **Chapter opener:** a small-caps "Chapter" label, a large burgundy numeral, the title, and one gold ornament (❦). On static chapter pages it replaces the page head and buttons above the text. In the reader the label and ornament are CSS, so the text still comes only from the TXT.
- **Chapter ending:** the ornament, "End of Chapter N", and a link to the next chapter (and, on chapter pages, to the reading room). On static chapter pages the link is a Continue reading block (see Reading pages).
- **Work page as a title page:** a facts line computed from the TXT (words and reading time at 230 words a minute), the reading actions (below), and "About this edition". Full source and rights stay behind the edition row's toggle.
- **Reading actions (owner, December 6, 2026):** every work page with a hosted text leads with one filled "Read" ("Read here" on unmapped works) and one outlined "More ways to read" button beside it. That button opens a tinted panel of compact rows: Excerpt (where there is one), Listen (LibriVox, short labels with the full title in the tooltip), Download (this edition's EPUB first, then the plain text and "EPUB help"; outside copies on a small "Other copies" line), Find in a library, and Buy in print last with the one disclosure line under it. The panel starts closed. Works with no hosted text show it open under "Ways to read". In the app it is a button with `aria-expanded` (`work()` in `scripts/library.js`); on the static page it is a `<details>`, so it works without JavaScript (`reading_actions()` in `tools/build_static.py`). It replaced the "Other ways to read" section and the Listen and Download links beside Read. Print hides it.
- **Print:** each chapter starts a new page.
- **Covers:** design C, "Banded": a burgundy upper panel with the title in cream capitals and the category with its ornament, a gold rule, and a cream band with the author and the cross. Volumes and same-titled works carry a gold volume line. Every hosted edition has one (`tools/covers.py --build`; SVG source, WebP 480 by 720, social JPEG 1200 by 630, checksums in `data/covers.json`). Used beside the title on work pages, small in library rows and author lists, as the social image of a work's pages, first in print, and as the EPUB cover. The site's own `assets/og-image.png` stays for every other page.

## Accessibility

Visible focus on every control, keyboard access, and contrast of at least 4.5:1 for text in both themes. Fixed image dimensions so nothing jumps while loading.

## Inner pages (December 10, 2026)

The home identity carries across the site (owner brief, December 10, 2026); every rule below is in `styles/refresh.css` (the late override file) or the shared templates.

- **Section bands:** a page head with an engraving (`.page-head.has-art`: reading room, prayers, saints, timeline, authors, reading lists) is a compact oxblood band (`--oxblood`, the home gradient), gold eyebrow, Cormorant title, one italic line, and the engraving as a gold-ringed circle; on phones the circle sits above the text. The "Image credits" link stays under the band in muted ink.
- **Author portraits:** the tall arch (110 by 154 px, 76 by 106 on phones) with a gold hairline; list avatars stay small circles. The initial is the fallback.
- **Tags:** `.badge` is tracked small caps separated by dots, not a chip. Author tab counts are empty until known (`.tc:empty` is hidden), so no "..." flash.
- **Illumination:** one gold glow (`--illum`, `--glow`) on keyboard focus of inputs, selects, and the header search, and the slow glow on the home hero; none of it animates under `prefers-reduced-motion`. Reading surfaces stay plain.
- **Surfaces:** hairline parchment cards (`.sup-card`), one calm callout (thin oxblood rule, light tint), and the PayPal button in the same gold as the home button with dark ink.
- **Thumbnails:** reading-room cover images show only once loaded and disappear if they fail (`ld` and `gone` classes from `scripts/library.js`), so no row carries an empty box.
- **`/study/`:** its masthead is the shared header spliced in at build (`<!-- site-header -->` in `tools/templates/study/index.html`, `tools/build_static.py`), run by `scripts/chrome.js` because the page does not load `app.js`; Explore is underlined for it.
- **Navigation fixes:** choosing a link in a section list closes the list at once; the Search item's underline clears when you leave the search page (`setNav` in `app.js`, mirrored in `chrome.js`).

## Calm pass (December 10, 2026)

Owner's "de-AI" brief: subtract before decorating. `styles/calm.css` (screen only, linked last) holds every rule, so deleting that file restores the earlier look.

- **Boxes, shadows, and stripes become hairlines:** panels, the support card, resource cards, prayer rows, Advent days, the novena card, and notes use a top hairline and space, not borders or shadows. The left-stripe callouts and quote rules are gone; quotes are italic.
- **Pills become text:** author reference links, saint status and flag tags, rights badges, tab counts, and filter chips are plain tracked text or underlined links separated by middots; a current filter is oxblood with an underline.
- **One eyebrow per page head:** eyebrows inside sections are hidden; the page head keeps its one kicker.
- **Type:** headings balance and tighten (-0.015em), body keeps kerning, ligatures, and old-style figures, dates and counts use tabular lining figures, and the main column runs at 1.68 line height. Links hue-shift from oxblood toward bronze (gold in dark mode) on hover.
- **Header and footer:** the header keeps one hairline; the footer loses its tint and its links go to the secondary ink, every destination still present.
- **Reader:** the numbered section tiles are a quiet list; only the current section is oxblood.
- Not done: a collapsible reading-room filter rail and a collapsible reader contents drawer (both need markup and script changes, left for a later pass), and a restyle of the authors-directory filter bar beyond these shared rules.

## Polish pass (December 10, 2026)

Owner brief: carry the home identity across every page and icon. `styles/polish.css` (screen only, linked after `calm.css`, in `tools/templates/index.html` and the Study template) holds every rule, so deleting it restores the earlier look.

- **Icons:** the reading-list and section glyphs are a 44 px gold-ringed circle with the glyph in gold ink (display serif, text presentation, symbol-font fallbacks), not a filled oxblood rounded tile; the ring turns oxblood on hover.
- **Ornament:** plain page heads (no engraving) and person pages get one 44 px gold hairline under the title, the quiet counterpart of the oxblood bands.
- **Serif for what is read:** back links, author tabs, chips, result counts, saint fact lists, and the hosts and readings rows are EB Garamond; sans stays on controls and fields.
- **Alignment:** the author page column matches the page column; a one-line standfirst no longer takes a drop cap; `code` wraps inside the column on phones.
- **Dark mode:** primary buttons keep the oxblood with cream text instead of a pink fill. Focus rings stay on keyboard focus only.
- Not yet done (next PRs): saint page and author directory layout, reading-room tiles, reader chrome, tool pages.

**Polish pass 2 (December 10, 2026):** saint list portraits are small gold-hairlined arches (the home frame) with Cormorant names and small-caps status; the saints finder and its Find button take the 6 px corner; reading-list tiles carry a small-caps count and an italic serif tag; a three-letter glyph (GKC) widens its ring into a capsule instead of overflowing it.

**Polish pass 3 (December 10, 2026):** the libraries hub desk is a hairline section, not a bordered card; filter labels are serif small caps and checkbox labels serif; timeline status and connection text are serif; `.pill` links are underlined serif text. Still open: the timeline's top link pills, the reader's toolbar, and a full phone review of the tool pages.

**Polish pass 4 (December 10, 2026):** the reader's toolbar, contents drawer, and section list are serif; the timeline's top link chips are underlined text; phone heads on plain pages step down to 34 px. Open: disclosure summaries still in sans on tool pages.

**Polish pass 5 (December 10, 2026):** disclosure summaries on tool pages are 17 px serif.

**Polish pass 6 (December 10, 2026):** phone pass over the tool pages: no horizontal overflow on 35 checked pages (the related-writers badge now wraps); rites rows are hairline rows with serif small-caps labels; the footer newsletter line is serif.

**Polish pass 7 (December 10, 2026; owner brief: the reading comes first, with less to read around it):** the saints landing is one line of ways in and four saints to begin with, then "All N saints, A to Z" (the full list lives at A to Z); the timeline opens on its first century with the rest folded, and per-person tags show only for Doctors; the Study desk shows one tool at a time with JavaScript (all sections stay on the page without it); image credits and the non-affiliation line are small muted italic serif, wording and links unchanged (the affiliate disclosure keeps its documented size and sits beside the Magisterium links).

**Polish pass 8 (December 10, 2026):** the saints landing is a gallery of six large arched portraits (every saint with a 600 px or larger public-domain original in `assets/home-portraits`; two more need originals that size), the timeline card marker is a gold chevron, and the footer is a quiet colophon (gold hairline, serif small-caps headings, centered credit line).

**Polish pass 9 (December 10, 2026):** the authors directory opens on its first era and folds the rest under gold chevrons (an era jump opens its section); the Prayers page shows two daily-reading links and folds the rest under "More daily readings"; the copy note is a small italic caption; the recommended-tool box is narrower and quieter.

**Polish pass 10 (December 10, 2026; owner: underlines pull away from the aesthetic):** no link is underlined. Running-text links carry a one-pixel gold hairline (a second cue beyond colour, WCAG 1.4.1) that thickens on hover; list titles, jump bars, chips, tabs and the Today lines are colour only, with a gold hairline on hover and focus. Hosted book text keeps its own faint underline. Keyboard focus keeps its outline ring.
