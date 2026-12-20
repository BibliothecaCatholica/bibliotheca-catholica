# Publication standard

Every hosted edition should be a finished publication, not a text file in a web page. The reference is [Orthodoxy](https://bibliothecacatholica.com/work/orthodoxy/). An edition meets the standard when it passes all ten items below. This is a checklist for finishing books. It grants no hosting permission and changes no rule in [HOSTED-EDITIONS](HOSTED-EDITIONS.md) or [PROJECT-RULES](PROJECT-RULES.md): the words never change, and structure comes only from what a source marks.

Where each book stands: [PUBLICATION-STATUS](PUBLICATION-STATUS.md), written by `python3 tools/publication/publication_status.py`.

## Checklist

| # | Item | What the reader gets | Passes when | Made by | Proved by |
|---|---|---|---|---|---|
| 1 | Structured text | Real title page, headings, and chapters | `data/structured/<work>-<edition>.json` exists and its gate matches the TXT block for block | `tools/structure_text.py` | `tools/structure_text.py --check`, `tests/test_structured_text.py` |
| 2 | Chapter map | Named chapters or stories, in order | The edition is the mapped one in `data/text-pages.json` | draft with `tools/auto_map.py` (or `tools/draft_text_map.py`), read the CHECK lines, then `--write` or paste into `tools/text_pages.py` | `tools/build_text_pages.py`, `tests/test_text_pages.py` |
| 3 | Chapter pages | A page per chapter with opener, ending, and next link | `work/<id>/ch/<slug>/` (`story/` for story collections) is built for every mapped part | `tools/build_static.py` | `tests/test_text_pages.py`, `tests/test_part_d.py` |
| 4 | About note | "About this edition" under the title, with word count and reading time | The edition has a `PART_D` entry with `about` text, written from its source record | `tools/build_text_pages.py` (`PART_D`) | `tests/test_part_d.py` |
| 5 | EPUB | A download that matches the text, with the full source notice | Listed in `data/epubs.json` | `tools/build_epub.py --publish` | `tests/test_published_epub.py`, EPUBCheck in CI |
| 6 | Print edition | Print or save as PDF with the cover first and each chapter on a new page | The edition has a `PART_D` entry, which turns on the designed print layout | `scripts/reader.js`, `styles/library.css` | `tests/test_part_d.py` (`test_reader_endings_and_print`), `tests/reader.test.js` |
| 7 | Cover | The series cover (design C) | Listed in `data/covers.json` | `tools/covers.py` | `tests/test_covers.py` |
| 8 | Reading actions | One Read button, then "More ways to read" (Listen, Download, Find in a library, Buy in print) | The work page carries the panel and a link that reads this edition (a work with two hosted editions has one panel) | `reading_actions()` in `tools/build_static.py`, `work()` in `scripts/library.js` | `tests/design-budgets.test.js` |
| 9 | Rights badge | The basis for hosting, with evidence and the date checked | The edition resolves to a hostable badge, never "Link only" | `data/library.json`, `scripts/rights.js` | `tests/rights.test.js`, `tools/rights_rule.py`, `tests/test_rights_rule.py` |
| 10 | Read gate | Text read from a scan is at least 99.5% known words | `readRate` in `data/sources/<edition>.json` is 0.995 or higher. Proofread e-texts (Project Gutenberg, Standard Ebooks) do not need it to be hosted, but only an edition read from a scan that passes it is credited "transcribed from" its printing ([PROJECT-RULES](PROJECT-RULES.md) rule 16) | `tools/transcribe_scan.py` | `tests/test_transcribed_scans.py`, `tests/test_imported_texts.py`, `tests/test_import_pdf_print.py` |

## Limits of the proofs

- The read gate measures known words, not correctness. A wrong but real word passes it. It is a floor, not proofreading, and no edition is called "proofread" without the owner's approval.
- Print (item 6) is checked from the source files only. No test renders a printed page.
- The five Summa Theologiae volumes show as missing items 1 to 6. They have their own question and article pages at `/summa/` (`tools/build_summa.py`), which this checklist does not count yet.
- A chapter map that passes the builder can still be wrong (a missed or false heading). A person reads each draft against the book before it is pasted.
- Item 4 wording is ours: no em-dashes or en-dashes, and nothing the source record does not say.

## Order of work for one book

1. Items 9 and 10 first: no polish on a text without a recorded basis and, for scans, a passing read.
2. Chapter map (2), reviewed.
3. Structure (1), then chapter pages, About note, EPUB, and print (3 to 6) from one `npm run build`.
4. Run `python3 tools/publication/publication_status.py` and open the work page on a phone and a desktop.

A book whose source prints no headings cannot pass items 2, 3, and 6 as written. It stays reader-only until the owner decides how such books are handled.
