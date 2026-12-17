# Search inside the texts; paragraph links and citations

<!-- claude-projects-attribution: {"github_login":"BibliothecaCatholica"} -->
_Requested by **Micah**_

Two reader features, built in this repository's own style, with no server, no outside service, no new fonts, and no analytics event.

## 1. Search inside the texts (`/search-texts/`)

- **The page.** A new static page, linked from **Search and browse** (the plain directory) and from every search results page ("Search inside the texts for …"). Type words, or a phrase in quotation marks. Each result shows the book, its author, the chapter or section, a short snippet with the words marked, and the edition line; it links to the exact paragraph: the chapter page's `#reading-p-N` when the book has chapter pages (works without JavaScript), else the reader at that paragraph.
- **The index.** `tools/build_text_search.py` (new; in `npm run build`, after `build_text_pages.py`) writes `data/search/`:
  - `manifest.json`: the 166 editions searched (current hosted editions; retired files are left out), the common words not indexed, and a fingerprint of every input;
  - 512 word shards `t/NNN.json`: for each word, the paragraphs that contain it (edition and paragraph numbers in base 36). A word's shard is FNV-1a of the word, mod 512, so a query loads one shard per word;
  - `h/<edition>.json`: the edition's headings and chapter pages, for the result's "where".
- **Positions, not passages.** The index lists words and paragraph numbers only. Snippets are read from the hosted TXT itself (`/data/texts/…`, the very bytes indexed), and a quoted phrase is checked word for word against that paragraph, so common words like "the" and "of" need not be indexed. Paragraph N is the reader's `reading-p-N` (the same `splitText()` blocks).
- **Only when texts change.** The build is skipped when the fingerprint (each hosted TXT's SHA-256, the chapter maps, the tool version) matches. `data/search/` is generated and git-ignored, like `pagefind/`, so it is built on deploy.

### Sizes (166 editions, 104,817 distinct words)

| Part | Files | Raw | Gzip | Largest file (gzip) |
|---|---|---|---|---|
| Word shards `t/` | 512 | 18.5 MB | 9.9 MB | 45 KB |
| Headings `h/` | 166 | 0.22 MB | 0.08 MB | 7 KB |
| `manifest.json` | 1 | 48 KB | 11 KB |  |
| **Whole index** | 679 | 18.8 MB | 10.0 MB |  |

Per query: the manifest (11 KB gzip, once per visit) plus one shard per uncommon word (about 19 KB gzip on average, 45 KB at most), plus a few KB of headings. Snippets need the book's TXT: **Cloudflare Pages ignores byte-range requests** (checked: a `Range` request to `/data/texts/…` returns 200 with the whole file), so the page fetches a book's TXT whole, once per visit, for the first three books on each page of results; other books show a "Show passages from …" button. A typical book is about 134 KB compressed (90th percentile 380 KB; the Summa volumes are about 1 MB).

## 2. Paragraph links and citations

- **Anchors.** Every paragraph already had `id="reading-p-N"` in the reader (N is its block number in the hosted TXT, so it is stable across rebuilds and never random). The chapter and story pages now carry the same anchors (`reading_block(..., True)` in `part_pages()`), and a linked paragraph is tinted (`:target`). `app.js` now keeps a static-only page (chapter pages, the Summa pages, the search page) when its URL has a plain fragment such as `#reading-p-30`; before this, such a link was routed as a page name.
- **Controls.** `scripts/cite.js` (new) adds one small "¶" button at the end of each paragraph, on the chapter pages and in the reader. It is a real `<button>` with a label naming the paragraph's first words, shown on hover and on keyboard focus (always shown on touch screens), and opens a small dialog: **Copy link** and **Copy citation** (Escape closes it and returns focus). The button holds no text (the "¶" is CSS), so a paragraph's `textContent`, which saved highlights are measured against, is unchanged; highlighting was checked in the reader with the control present. Print hides it.
- **Citation.** Author. Title. Translated by … (when the edition credits a translator). Chapter N, "Title." The edition as the page credits it (`editionCredit`, else the edition label). Bibliotheca Catholica. The paragraph URL (its chapter page when it has one, else the reader). Example: `G. K. Chesterton. Orthodoxy. Chapter II, “The Maniac.” Bibliotheca Catholica edition, checked against the printing (New York; London: John Lane Company; John Lane, The Bodley Head, 1909). Bibliotheca Catholica. https://bibliothecacatholica.com/work/orthodoxy/ch/02-the-maniac/#reading-p-30`
- **Without JavaScript** the anchors still work, and the search page says how to search without it.

## Rules kept

- No hosted TXT byte changes; no read-gate, rights, or notice change.
- No new third-party request, font, or analytics event. The search term stays in the page's own address (`?q=`); the page view strips it, as it does every query string.
- No em-dashes or en-dashes in new copy.

## Tests

- `tests/test_text_search.py`: the index's paragraphs are the reader's (`split_text`) for four editions, including CRLF and a byte-order mark; Gutenberg header and licence are not indexed; a known phrase ("thoroughly worldly people never understand even the world") is found in Orthodoxy at paragraph 24, the first paragraph of Chapter II; quoted phrases with common words; positions only (no run of text in the index); shard count, sizes, and determinism; the skip when nothing changed; chapter pages carry every anchor and the citation attributes; the search page; Python and JavaScript fold, split, and hash words the same way.
- `tests/text-search.test.js`: the citation format, paragraph URLs, the control adds no text, search helpers (parsing, postings, ranking, snippets, links), and the static-page fragment rule.
- Full suite green locally (`npm run validate`).

## Screenshots

- `docs/research/text-search/search-page.jpg`: a search for restless heart (the Confessions first).
- `docs/research/text-search/reading-page-cite.jpg`: Orthodoxy, Chapter II, opened from a paragraph link (`#reading-p-28`, tinted), with that paragraph's Copy link and Copy citation open.

## For the owner

This changes how pages look (a new page, a "¶" control on reading pages, a tint on a linked paragraph), so it waits for your review (rule 14). Open choices:

1. **The "¶" control**: shown only on hover or keyboard focus (as built), or always, faintly? On touch screens it is always shown.
2. **Citation style**: the plain form above, or a named style (Chicago or MLA, with an access date)?
3. **Where search lives**: its own page (as built), or a "Inside the texts" section on the main search results?
4. **The Study desk's Pagefind search** (`/study/`) also searches hosted passages. Keep both, or point the Study desk here later?

🤖 Generated with [Claude Code](https://claude.com/claude-code)
