# Hosted editions: how we prepare and present the books

Read this before any task that touches a hosted book: its text, reader, chapter pages, EPUB, cover, or work page. It describes the process proved on Orthodoxy (PR #24, November 2026) and the presentation the owner wants for every hosted edition. The editorial assessment of the 64 hosted editions, and the procedure for substantive corrections, are in [HOSTED-TEXT-QUALITY.md](HOSTED-TEXT-QUALITY.md). Visual rules are in [DESIGN.md](DESIGN.md). Hosting and rights rules are in [PROJECT-RULES.md](PROJECT-RULES.md). Status and approvals are in `CENTRAL.md` (private `bibliotheca-ops` repository, `site-notes/`).

## The goal

Each hosted book should read as a designed edition, not a text file in a web page: a calm title page, real chapters, a comfortable measure, verse and emphasis where the source marks them, and an EPUB of the same quality. Presentation improves; **the words never change**. Orthodoxy is the reference: compare any new work with it. The checklist for a finished edition is [PUBLICATION-STANDARD](PUBLICATION-STANDARD.md).

## Non-negotiables

1. **The TXT is the text.** Every character a reader sees, prints, or downloads comes from `data/texts/<file>.txt`, whose SHA-256 is pinned in `data/library.json`. Never edit those files. Do not change their wording, spelling, punctuation, or block order.
2. **Structure, not text, is added.** Structure lives in separate files keyed to the TXT's block numbers (blank-line blocks, the same as `splitText()` in `scripts/library.js`). Those files hold no body text.
3. **Never infer, with one approved exception.** Verse, notes, and headings come only from what a source marks: the edition's own HTML, or a page of a named printing that was checked visually. Do not guess them from capitals, indentation, line length, or importance. If the source does not mark something, leave it plain. On Orthodoxy's title page, "by" stays an ordinary paragraph because the HTML marks it as one. **The exception is automatic, display-only layout** (below): wrapped prose may reflow on screen and paired `_underscores_` may show as italics, under fixed safeguards.
4. **Anchors and reader data survive.** Every block keeps its `<p id="reading-p-N">` element and its exact text, so saved notes, highlights, reading positions, and links keep working. Add classes; do not re-split, merge, or re-wrap blocks.
5. **Notices stay.** The Project Gutenberg (or other source) notice, rights line, and source credit stay reachable from every edition, and EPUBs carry the full original license verbatim. On screen the notice is the licence's own 1.E.1 sentence, verbatim, once at the end of the text (also in the EPUB); quality labels sit only in the edition details ([PROJECT-RULES](PROJECT-RULES.md) rule 2, owner rule change of November 14, 2026).
6. **Every claim is checked.** A gate compares the structure with the TXT word for word, and tests compare the Python (static) and browser renderers character for character. "Builds" does not mean "proofread."
7. **Owner decisions come first.** The choice of markup source, any typographic equivalence the gate accepts, and every new hosted work need the owner's decision before merge. Approvals are kept outside the repository; do not quote them in files.

## The pipeline (as run for Orthodoxy)

| Step | What happens | Where |
|---|---|---|
| 1. Survey | Fetch the source's own HTML, pin the original bytes (gzip, deterministic) with a record: URL, retrieval time, SHA-256, and counts of headings, italics, verse, notes, and line breaks. Compare its words with the TXT. Note any other edition's file only as reference evidence. **Stop and report**; the owner chooses the markup source. | `data/sources/gutenberg-html/*.html.gz` and `*.json` |
| 2. Convert | Parse the chosen HTML's book body into roles (title, byline, heading, contents, chapter, paragraph), aligned to TXT block numbers. Write the intermediate file with structure only. | `tools/structure_text.py` → `data/structured/<work>-<edition>.json` |
| 3. Gate | Check that both checksums match. Check that every TXT body block is matched, in order, with the same words. Check that the chapter map equals the existing chapter pages, and that any scan-verified formatting is carried over unchanged. List each accepted typographic difference by name and count it. Orthodoxy has one: the HTML's em dash for the TXT's "--", 103 times. The gate runs at the start of `npm run build`. | `tools/structure_text.py --check`, `tests/test_structured_text.py` |
| 4. Render | Roles travel in `data/text-pages.js` (`s.r`) and are applied only when the structure was built from this exact TXT. The reader and static pages add a `reading-<role>` class; the text is unchanged. `data/library.json` and `data/library.js` stay identical (an existing test requires this). | `tools/build_text_pages.py`, `renderReadingBlock()` in `scripts/library.js`, `tools/reader_formatting.py`, `styles/library.css` |
| 5. EPUB | Build an EPUB 3 from the TXT and the structure with the same block renderer: front matter, chapters, the full source notice and license, and a colophon. It re-checks its own text against the TXT and is deterministic (same inputs, same SHA-256). CI runs EPUBCheck 5.1.0 (pinned by SHA-256) and fails on any error (step 2c). Published: `tools/build_epub.py --publish` in `npm run build` writes `downloads/epub/<work>-<edition>.<sha256[:12]>.epub` with `data/epubs.json` (path, sha256, size), linked as "EPUB (this edition)" in the work page's Download row; CI runs EPUBCheck on it and on a review copy. | `tools/build_epub.py`, `.github/workflows/epub-pilot.yml` |
| 6. Review | Screenshots (reader title page, a chapter, phone and desktop), gate and test counts, drift check, and CENTRAL.md entry. Presentation-only work (structure roles, layout, covers, print) may merge on green CI under the standing approval (November 14, 2026); a new hosted text, any wording change, or a rights statement still needs the owner's review. | the PR |

**Presentation overrides (step 2b).** Per-edition overrides live in the edition's `presentation` entry in `tools/structure_text.py` and are written to the structure file: a role change for a named block (checked against its exact text) and blocks moved into the collapsed front matter (reader) and the notice appendix (EPUB). No characters change. Orthodoxy: "by" (block 11) is a byline, and the proofreader's credit (block 9) is in the front matter.

Scan-verified features (verse lines and exact emphasis spans checked on a named printing's page) are a separate layer: `readerFormatting` in `data/library.json`, bound to the TXT checksum and validated by `tools/reader_formatting.py`. Orthodoxy Chapter IV is the only one so far (page 99 of the 1909 John Lane printing). The structure pipeline carries this layer over unchanged and never invents more.

## The credit mark (December 2026)

Every edition with an `editionCredit` carries a quiet credit, written in one place, `tools/edition_credit.py` (wording approved in the mockup of December 2026; `docs/PROJECT-RULES.md` rule 16 still decides what it may claim). It is never put inside the book's sentences: no hidden characters, nothing in `data/texts/`. An edition with no `editionCredit` has no credit text and says nothing about a printing.

- **Three versions.** "Ours": "Text read from a scan of the <year> printing (<printing>), then checked and corrected" only when `editionCredit` begins "transcribed from"; "checked against", "edited from", and "prepared from" (not Gutenberg) say only what `editionCredit` says. Gutenberg: "Prepared by Bibliotheca Catholica from Project Gutenberg eBook #N (transcribed by <the 'Credits:' name>)", with the license and notices staying with the text. Translation: the existing label, `editionCredit`, and the CC BY 4.0 request, with the actual source language; no license changes.
- **Where it appears.** The full block (with a "Cite as" line) on a front page right after the cover and in the colophon of each EPUB, and so in the PDF; one short line under each EPUB chapter (class `edition-line`, a `div`, never a `<p>` the text check counts); the PDF page footer, after the page number; one quiet sentence in the reading page's end-of-book colophon (`creditReuse()` in `scripts/library.js`, `colophon()` in `tools/credits_page.py`); `creditText`, `publisher`, and where recorded `isBasedOn` and `translator` in the work page's Book JSON-LD.
- **Plain text.** `data/texts/<id>.txt` is never edited (SHA-256 unchanged). `tools/assemble_dist.py` writes a second copy to `downloads/credited/<id>.txt` in `dist/` only, with the credit at the top and bottom and the stored text between them byte for byte; "Download TXT" and "Plain text" link to it. The `bibliotheca-texts` export keeps the original bytes and adds a `credit` field to `manifest.json` and to each credited edition's provenance record.
- **A request, not a license term** ([LICENSING](../LICENSING.md), section 4). If someone strips the credit, we do nothing about it. Tests: `tests/test_edition_credit.py`.

## Automatic display-only layout (all hosted editions)

`tools/auto_layout.py` runs in `npm run build` and writes `data/auto-layout/<edition>.json` (bound to the TXT checksum) and `data/auto-layout/report.json`. The reader fetches the edition's file with its text; the static chapter pages use the same data. Rules:

- **Reflow** only when every line break in a block is a wrap: the line, as it stands in the file (first-line indent included), plus one space plus the next line's first word reaches the file's wrap width (98th percentile of its line lengths) minus 14.
- **Leave the block exactly as it is** if any non-first line is indented, any line is all capitals, or it has a run of three or more spaces between words. Single-line blocks are untouched.
- **Hanging prose (December 22, 2026, The City of God):** two blocks with a hanging indent also reflow when every break is a wrap: a numbered heading wholly in italics, and the all-capitals summary that follows a block reading "ARGUMENT." (kind `argument`, shown in small capitals). Screen only: the published EPUB and PDF keep the file's lines (`without_screen_only()` in `tools/build_epub.py`).
- **Pinned HTML wins:** where the edition has a pinned Gutenberg HTML, only blocks the HTML marks as ordinary paragraphs reflow.
- **Set-in prose (December 20, 2026):** a block whose later lines all share one indent (a quotation, a note's later lines) also reflows when it has three lines or more, every break is a wrap, and its later lines do not all open with a capital. Indented verse stays as the file has it.
- **Book typography (December 20, 2026):** the tool also names a display-only kind for a body block from the file's own marks, and the reader and chapter pages add a class (`reading-<kind>`) where no structure role or verse layer names the block. `break`: a row of asterisks, shown as a quiet centred break. `caps`: a short block wholly in capitals without aligned columns, shown as centred small capitals (the capitals stay in the text). `note`: a block the file marks as a note (`[Note: ...]` or `[Footnote ...]` up to 1,500 characters, `[12] ...`, or one short line led by an asterisk or dagger), shown small beside a hairline. `quote`: a reflowed block whose every line is set in two spaces or more, shown set in (dropped for a file that sets every paragraph in). `para`: a one-line paragraph of 160 characters or more that opens with a letter, so our own transcriptions (one paragraph to a line) get book paragraphs, and the first such paragraph near the top of a chapter page takes the drop cap. No character changes; "Original line breaks" still shows the file's breaks. The EPUB and PDF take the same layer when the EPUB builder runs with `BC_EPUB_DISPLAY=1` (`DISPLAY` in `tools/build_epub.py`): the kinds as classes with their own EPUB and PDF styles, underscore italics, and the curled marks and dashes written straight into the text (the build's text check folds them back to the file's straight marks and `--`, so every other character must still match). It is off by default because it changes every EPUB; the one batched rebuild turns it on, then re-runs the publish routine and adds `_redirects` lines for the new file names.
- **Quotation marks and dashes (December 20, 2026):** where automatic layout is on, a straight quotation mark or apostrophe whose direction is certain from its neighbours shows curled, and a double hyphen standing for a dash shows as an em dash (`typo_marks()` in `tools/reader_formatting.py`, mirrored by `typoMarks()` in `scripts/library.js`). A doubtful mark (a space on both sides, a scan's stray marks, a number range, a rule of hyphens) stays as the file has it. The glyph is drawn by the stylesheet before the file's own character, which stays in the page at zero size (`.tq`, `.tqs`): the page text, offsets, copying, notes, and highlights are the file's, and "Original line breaks" shows the file's characters. A block that opens with such a mark takes no drop cap. The TXT, the download, the EPUB, and the PDF are unchanged.
- **Paragraph numbers and note calls (December 20, 2026):** the same marks set a numbered paragraph's own number ("2. We are to keep in mind", 80 characters or more) in the rubric colour, and raise a note call in running text (`[12]` after the start of a block, or an asterisk or dagger closing a word). The characters stay in the text as they are; only a `<span class="pn">` or `<sup class="nc">` is added.
- **Italics:** paired `_underscores_` inside one block show as italics. The underscores stay in the TXT, the download, and the page text (hidden on screen), so anchors and notes are unaffected. A block whose underscores do not pair cleanly gets no italics.
- **Scan-verified formatting wins** (Orthodoxy Chapter IV keeps its own note). Automatic layout is labelled only in the edition details ("Source, rights, and downloads" in the reader, and under the text on chapter pages), never above the text.
- **Original line breaks:** a switch in the reader's Aa menu (`bc:reader-breaks`) shows every reflowed block as the file breaks it.
- **Off:** five verse works by name (Divine Comedy, The Ballad of the White Horse, Hopkins's Poems, The Dream of Gerontius, The Legends of Saint Patrick). Every other edition is on; the report lists each edition's coverage. The 50% cut-off was dropped on November 14.
- **Known misses** (the rule cannot tell verse with long lines from prose): Orthodoxy block 123 and The Man Who Was Thursday block 22 are now kept with their own line breaks (`KEEP` in the tool). Orthodoxy block 227 stays as the file has it: the TXT itself runs its verse lines together. Fix other misses the same way, by adding a block to `KEEP`, by a scan-verified `readerFormatting` entry, or by an exclusion; never by editing the TXT.

## How the books should look

These follow [DESIGN.md](DESIGN.md). The first group is built for Orthodoxy. The second is the owner's approved direction for the "Beautiful editions" brief (Part D), which proceeds under the standing approval for presentation (November 14, 2026).

**Now (Orthodoxy):**
- Reading measure of 60 to 70 characters (the reader's text column is `26em`), serif text, and generous leading.
- Title centred; byline and section headings in small caps; each chapter heading set apart with a hairline above.
- Chapter IV's two italic words and two-line Yeats quotation, from the scan-verified layer.
- One quiet toolbar (Contents, Aa, Notes, Find, Print, Listen); the licence's 1.E.1 sentence at the end of the text, with the full source details in "Source, rights, and downloads".
- Chapter pages (`/work/<id>/ch/<slug>/`) and a work page with one filled "Read here".

**Next (Part D, pilot on Orthodoxy, then all 64 editions where noted):**
- **Covers (done, design C, chosen November 15):** a typographic cover for every hosted edition (title, author, the site's cross mark, in burgundy, cream, and gold), one series design with a small variation by category. It is used on the work page, the shelves, author pages, the EPUB, and as a PNG social image. No photographs or third-party art, except a painted cover the owner supplies: list the edition in `data/owner-cover-art.json` with its credit (owner decision, December 10, 2026).
- **Work page as a title page:** cover beside the title; a facts line computed from the TXT (year, word count, reading time); one "Read" button with a "More ways to read" panel (Listen, Download, Find in a library, Buy in print; see DESIGN.md "Editions"); and a short "About this edition" block. Full source and rights details stay behind the existing toggle.
- **Chapter openers and endings** for editions with chapter structure: a large numeral, a small-caps "Chapter" label, the title, a drop cap, one ornament or rule, then a centred ornament, "End of Chapter N", and a link to the next chapter. Reading position is still saved.
- **Text:** one paragraph style (first-line indents or spaced paragraphs, recorded in DESIGN.md), with verse, block quotations, and notes styled distinctly **only where the structure marks them**.
- **Print and save-as-PDF** with the same design, the cover as the first page.

## Status of the hosted editions

| Edition | Structure | Notes |
|---|---|---|
| All hosted editions | Automatic display-only layout where the rule allows (step 2a): see the report for each edition | 59 on, 5 verse works excluded by name; coverage listed per edition |
| Orthodoxy (pg-130) | **Full pipeline**: structure from #130 HTML, gate, rendering, review EPUB; **Part D pilot**: title-page work page, chapter openers and endings, book paragraphs, print (covers: design C on all 64 editions) | Chapter IV scan-verified verse and emphasis. #16769 (1934 reprint) is reference evidence only. |
| Father Brown: Innocence (pg-204), Wisdom (pg-223), Secret (pg-70175), Incredulity (se-incredulity-father-brown) | Story maps in `tools/text_pages.py` | Would need steps 1 to 5 for roles and EPUBs. Incredulity comes from Standard Ebooks (CC0), not Gutenberg HTML. |
| Summa Theologiae (four parts and the Supplement) | Question and article map (`tools/build_summa.py`) | Its own renderer, `summa_para()`; the Supplement has OCR flags to adjudicate first. |
| Story of a Soul (pg-16772) | **Structure built** from its own HTML (#16772) | Gate with accent- and ligature-insensitive matching : 1,744 blocks matched, one HTML paragraph that the TXT splits in two, and two line breaks next to "--" (counted; comparison only). 11 chapters (labels from the TXT), headings and title roles; 144 of the HTML's 145 italics are already underscored in the TXT, the other one is added. Verse keeps the source's line breaks; notes stay plain text. Roles reach the reader through `data/auto-layout/pg-16772.json`. No chapter pages or EPUB yet. |
| The other 56 hosted editions | None | Survey first (step 1); do not build without a decision. |

## Per-edition status

<!-- edition-status:start -->
361 hosted editions: 350 with a structure file, 343 with chapter openers, 361 with a cover, 339 with a published EPUB. Automatic layout shows the share of multi-line blocks reflowed. Generated by `tools/edition_status.py`; do not edit by hand.

| Edition | Work | Automatic layout | Structure file | Chapter openers | Cover | EPUB |
|---|---|---|---|---|---|---|
| pg-45811 | A Chesterton Calendar | 83% | map | yes | yes | yes |
| pg-22112-r2 | A Child's Book of Saints | 97% | map | yes | yes | yes |
| ia-manualofcatholic01scheiala | A Manual of Catholic Theology, Volume I | 0% | map | yes | yes | yes |
| ia-manualofcatholic02scheiala | A Manual of Catholic Theology, Volume II | 0% | map | yes | yes | yes |
| pg-2015-r2 | A Miscellany of Men | 94% | map | yes | yes | yes |
| ia-shilling191600chesuoft-c1 | A Shilling for My Thoughts | 0% | map | yes | yes | yes |
| pg-20897-r2 | A Short History of England | 97% | map | yes | yes | yes |
| ia-spiritualaeneid00knoxuoft | A Spiritual Aeneid | 0% | map | yes | yes | yes |
| ia-atreatiseonthetruedevotion-ne | A Treatise on the True Devotion to the Blessed Virgin | 0% | map | yes | yes | yes |
| ia-daniel-cartesius-1692-ne | A Voyage to the World of Cartesius | 0% | map | yes | yes | yes |
| pg-52057-r2 | Abandonment; or, Absolute Surrender to Divine Providence | 81% | map | yes | yes | yes |
| ia-cathencyc-1907-advent | Advent (The Catholic Encyclopedia, 1907) | 0% | map | yes | yes | yes |
| ia-fivebooksofsiren42iren | Against Heresies | 0% | map | yes | yes | yes |
| pg-9656-r2 | Alarms and Discursions | 96% | map | yes | yes | yes |
| pg-11505-r2 | All Things Considered | 98% | map | yes | yes | yes |
| pg-34022-r2 | An Essay in Aid of a Grammar of Assent | 98% | map | yes | yes | yes |
| pg-35110 | An Essay on the Development of Christian Doctrine | 94% | map | yes | yes | yes |
| ia-explanationofbal00kink-r4 | An Explanation of the Baltimore Catechism of Christian Doctrine | 0% | map | yes | yes | yes |
| pg-19690-r2 | Apologia pro vita sua | 99% | map | yes | yes | yes |
| pg-22362-r2 | Appreciations and Criticisms of the Works of Charles Dickens | 92% | map | yes | yes | yes |
| pg-76888 | Before the Most Holy (Coram Sanctissimo) | 75% | map | yes | yes | yes |
| ia-blessededmundcam00guin | Blessed Edmund Campion | 0% | map | yes | yes | yes |
| pga-0500731 | C | 96% | map | yes | yes | yes |
| pg-30664-r2 | Callista: A Tale of the Third Century | 96% | map | yes | yes | yes |
| ia-catechismofsumma00pegu-ne | Catechism of the Summa Theologica | 0% | map | yes | yes | yes |
| ia-catechismonmoder00lemiuoft | Catechism on Modernism According to the Encyclical Pascendi Dominici Gregis | 0% | map | yes | yes | yes |
| ia-p1catenaaureacomme04thom-r2 | Catena Aurea: Commentary on the Four Gospels (St. John, Part I) | 0% | map | yes | yes | yes |
| ia-p2catenaaureacomme04thom | Catena Aurea: Commentary on the Four Gospels (St. John, Part II) | 0% | map | yes | yes | yes |
| ia-a6788682p103thomuoft-r2 | Catena Aurea: Commentary on the Four Gospels (St. Luke, Part I) | 0% | map | yes | yes | yes |
| ia-catenaaureacomm02thom | Catena Aurea: Commentary on the Four Gospels (St. Mark) | 0% | map | yes | yes | yes |
| pg-61760 | Charles Dickens (Bookman Booklets) | 75% | map | yes | yes | yes |
| pg-68682-r2 | Charles Dickens: A Critical Study | 98% | map | yes | yes | yes |
| pg-15992-r2 | Come Rack! Come Rope! | 100% | map | yes | yes | yes |
| cc-pl24-1845-isaiah-prologue | Commentary on Isaiah, Prologue | excluded (verse) | · | · | yes | · |
| cc-pl24-1845-isaiah-prologue-en-r2 | Commentary on Isaiah, Prologue | excluded (verse) | · | · | yes | · |
| pg-3296 | Confessions | 99% | map | yes | yes | yes |
| up-ryan-dante-and-aquinas | Dante and Aquinas: A Study of Nature and Grace in the Comedy | 0% | map | yes | yes | yes |
| hab-413-theol-2f-de-pace-fidei-ne | De pace fidei | 0% | map | yes | yes | yes |
| hab-413-theol-2f-de-pace-fidei-ne-en | De pace fidei | 0% | · | · | yes | · |
| ia-disciplinadeglis00cava-ne | Disciplina degli spirituali | 0% | map | yes | yes | yes |
| ia-disciplinadeglis00cava-ne-en | Disciplina degli spirituali | 0% | · | · | yes | · |
| ia-disciplinarycouncils | Disciplinary Decrees of the General Councils | 0% | map | yes | yes | yes |
| ia-disciplinarycouncils-full | Disciplinary Decrees of the General Councils, with History and Commentary | 0% | map | yes | yes | yes |
| ia-discoursesaddres00newm-nb-r4 | Discourses Addressed to Mixed Congregations | 0% | map | yes | yes | yes |
| pg-1004-r2 | Divine Comedy | excluded (verse) | map | yes | yes | yes |
| pg-62467-r2 | Divorce versus Democracy | 76% | map | yes | yes | yes |
| ia-doweagree0000gkch | Do We Agree? A Debate between G. K. Chesterton and Bernard Shaw | 0% | map | yes | yes | yes |
| ia-dogmaticcanonsan00unknuoft-r3 | Dogmatic Canons and Decrees | 0% | map | yes | yes | yes |
| ebible-dra-ecclesiastes | Ecclesiastes (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-38326-r2 | Ecclesiastical History of the English People | 68% | map | yes | yes | yes |
| ebible-dra-ecclesiasticus-r2 | Ecclesiasticus (Douay-Rheims) | 0% | map | yes | yes | yes |
| mdz-bsb11207929-ne | Ens rationis Luthero-Calvinicum | 0% | map | yes | yes | yes |
| mdz-bsb11207929-ne-en-r2 | Ens rationis Luthero-Calvinicum | 0% | · | · | yes | · |
| ia-dli-ernet-476361-essays-r2 | Essays and Addresses on the Philosophy of Religion (First Series) | 0% | map | yes | yes | yes |
| pg-25308-r2 | Eugenics and Other Evils | 82% | map | yes | yes | yes |
| pg-8442-r2 | Europe and the Faith | 98% | map | yes | yes | yes |
| pg-62254-r2 | Fabiola; or, The Church of the Catacombs | 96% | map | yes | yes | yes |
| pg-60164-r3 | Fancies Versus Fads | 96% | map | yes | yes | yes |
| ia-cu31924013588847 | Faustula | 0% | map | yes | yes | yes |
| ia-30081003676057-c1 | Five Types | 0% | map | yes | yes | yes |
| ia-flowersofthepassionthoughts | Flowers of the Passion | 0% | map | yes | yes | yes |
| pga-0300781 | Four Faultless Felons | 100% | map | yes | yes | yes |
| ia-a615268500wiseuoft | Four Lectures on the Offices and Ceremonies of Holy Week | 0% | map | yes | yes | yes |
| pg-64074-r2 | G. F. Watts | 98% | map | yes | yes | yes |
| ia-gkcasmcbeingcoll0000gkch | G.K.C. as M.C. | 0% | map | yes | yes | yes |
| ia-generallyspeakin00ches-r2-ocr2-r2 | Generally Speaking | 0% | map | yes | yes | yes |
| pg-19535-r3 | George Bernard Shaw | 97% | map | yes | yes | yes |
| pg-14706-r2 | Greybeards at Play | 0% | map | yes | yes | yes |
| pg-470-r2 | Heretics | 97% | map | yes | yes | yes |
| ia-highpointsofmedi00wals-r2 | High Points of Medieval Culture | 0% | map | yes | yes | yes |
| ia-howreformationha0000bell | How the Reformation Happened | 0% | map | yes | yes | yes |
| ia-introductiontodefran-ocr2-r4 | Introduction to the Devout Life | 0% | map | yes | yes | yes |
| pg-61758-r2 | Irish Impressions | 92% | map | yes | yes | yes |
| ia-jameslaynezjesui00fich | James Laynez, Jesuit | 0% | map | yes | yes | yes |
| ia-johnenglandameri00gran | John England, American Christopher | 0% | map | yes | yes | yes |
| ia-lavieintellectue00sert-ne-r4 | La vie intellectuelle | 0% | map | yes | yes | yes |
| ia-lavieintellectue00sert-ne-r4-en | La vie intellectuelle | 0% | · | · | yes | · |
| ia-lebienheureuxray00corm-ne | Le bienheureux Raymond de Capoue | 0% | map | yes | yes | yes |
| ia-lebienheureuxray00corm-ne-en | Le bienheureux Raymond de Capoue | 0% | · | · | yes | · |
| pg-12047-r2 | Legends of the Madonna | 91% | map | yes | yes | yes |
| pg-62045 | Leo Tolstoy (Bookman Booklets) | 76% | map | yes | yes | yes |
| ia-bub_gb_Y29JAAAAMAAJ-ne | Lettere del beato Don Giovanni dalle Celle | 0% | map | yes | yes | yes |
| ia-bub_gb_Y29JAAAAMAAJ-ne-en | Lettere del beato Don Giovanni dalle Celle | 0% | · | · | yes | · |
| ia-letterstoascepti00balmuoft-ne | Letters to a Sceptic on Religious Matters | 0% | map | yes | yes | yes |
| pg-18787 | Life of St. Francis of Assisi | 89% | map | yes | yes | yes |
| ia-littlebookofeter00seusiala-nb2 | Little Book of Eternal Wisdom | 0% | map | yes | yes | yes |
| pg-62048-r2 | London | 55% | map | yes | yes | yes |
| pg-25795-r2 | Lord Kitchener | 96% | map | yes | yes | yes |
| pg-14021-r2 | Lord of the World | 99% | map | yes | yes | yes |
| pg-24574-r2 | Loss and Gain: The Story of a Convert | 98% | map | yes | yes | yes |
| pg-19094 | Magic: A Fantastic Comedy | 88% | map | yes | yes | yes |
| pg-1718-r2 | Manalive | 97% | map | yes | yes | yes |
| ia-manualforinterio00grouiala | Manual for Interior Souls | 0% | map | yes | yes | yes |
| ia-marymotherofjes00meynuoft | Mary, the Mother of Jesus: An Essay | 0% | map | yes | yes | yes |
| pg-15877 | Meditations | 84% | map | yes | yes | yes |
| ia-theworksofcardinalnewmanmeditations-nb2-r2 | Meditations and Devotions of the Late Cardinal Newman | 0% | map | yes | yes | yes |
| ia-moldersofmedieva00cass-r2 | Molders of the Medieval Mind | 0% | map | yes | yes | yes |
| pg-8103 | Moral Philosophy: Ethics, Deontology and Natural Law | 89% | map | yes | yes | yes |
| pg-2792 | My Ten Years' Imprisonment | 99% | map | yes | yes | yes |
| ia-cathencyc-1911-o-antiphons | O Antiphons (The Catholic Encyclopedia, 1911) | 0% | map | yes | yes | yes |
| ia-oftheloveofgod-nb-ocr2-r3 | Of the Love of God | 0% | map | yes | yes | yes |
| ia-onchristiandoctr00augu-cd-ne | On Christian Doctrine | 0% | map | yes | yes | yes |
| ia-onholyvirginity00ambr-nb3-r4 | On Holy Virginity | 0% | map | yes | yes | yes |
| pg-22295-r2 | On Prayer and the Contemplative Life | 83% | map | yes | yes | yes |
| ia-stathanasiusonth00athauoft-r4 | On the Incarnation of the Word | 0% | map | yes | yes | yes |
| ia-stcyprianonlords00cypruoft | On the Lord's Prayer | 0% | map | yes | yes | yes |
| ia-saintbernardlove00bernuoft-r2 | On the Love of God | 0% | map | yes | yes | yes |
| ia-onnatureofsoulbe0003plot | On the Nature of the Soul (the Fourth Ennead) | 0% | map | yes | yes | yes |
| ia-OnThePriesthood-ocr2-r4 | On the Priesthood | 0% | map | yes | yes | yes |
| ia-worksofaureliusa07augu-r2 | On the Trinity | 0% | map | yes | yes | yes |
| ia-onunionwithgod00albeuoft-r2 | On Union with God | 0% | map | yes | yes | yes |
| pg-130-r2 | Orthodoxy | 85% | HTML | yes | yes | yes |
| ia-oxfordconference00mcna | Oxford Conferences on Prayer | 0% | map | yes | yes | yes |
| pg-16309-r2 | Paradoxes of Catholicism | 99% | map | yes | yes | yes |
| ia-parochialplainse07newm | Parochial and Plain Sermons, Volume VII | 0% | map | yes | yes | yes |
| pg-31184-r2 | Poems | 1% | map | yes | yes | yes |
| pg-22403-r2 | Poems of Gerard Manley Hopkins | excluded (verse) | map | yes | yes | yes |
| ia-prayer00moor-ocr2 | Prayer | 0% | map | yes | yes | yes |
| ia-prayerintelligen0000mari | Prayer and Intelligence | 0% | map | yes | yes | yes |
| ia-stanselmeproslog00anseuoft-r3 | Proslogium, Monologium, In Behalf of the Fool, and Cur Deus Homo | 0% | map | yes | yes | yes |
| pg-2853 | Quo Vadis: A Narrative of the Time of Nero | 98% | map | yes | yes | yes |
| ia-regoledellavitam00cheruoft-ne | Regole della vita matrimoniale | 0% | map | yes | yes | yes |
| ia-regoledellavitam00cheruoft-ne-en-r2 | Regole della vita matrimoniale | 0% | · | · | yes | · |
| pg-52958 | Revelations of Divine Love | 85% | map | yes | yes | yes |
| ia-rightswrongsinin00haas-ocr2 | Rights and Wrongs in Industry | 0% | map | yes | yes | yes |
| pg-13342-r2 | Robert Browning | 80% | map | yes | yes | yes |
| pga-0900631 | Robert Louis Stevenson | 96% | map | yes | yes | yes |
| ia-robertlouisstev00nicogoog | Robert Louis Stevenson (Bookman Booklet) | 0% | map | yes | yes | yes |
| pg-69581 | Sacred and Legendary Art | 87% | map | yes | yes | yes |
| pg-7403-r2 | Saint Catherine of Siena as Seen in Her Letters | 89% | map | yes | yes | yes |
| pg-63084-r2 | Saint Francis of Assisi | 85% | map | yes | yes | yes |
| ia-samueljohnson00chesuoft | Samuel Johnson | 0% | map | yes | yes | yes |
| ia-selectancientiri00meye | Selections from Ancient Irish Poetry | 0% | map | yes | yes | yes |
| ia-simplicitytolsto00chesuoft | Simplicity and Tolstoy | 0% | map | yes | yes | yes |
| ia-a591995600mannuoft-r2 | Sin and Its Consequences | 0% | map | yes | yes | yes |
| pg-70790-r2 | Spiritual Exercises: adapted retreat edition | 91% | map | yes | yes | yes |
| ia-spiritualletters00fn-nb-r3 | Spiritual Letters of Archbishop Fénelon: Letters to Women | 0% | map | yes | yes | yes |
| ia-thackeray-1890-eulalia | St. Eulalia (Peristephanon III) | excluded (verse) | map | yes | yes | yes |
| pg-16772 | Story of a Soul | 92% | HTML | yes | yes | yes |
| ia-summacontragenti01thomuoft | Summa Contra Gentiles, Book I | 0% | map | yes | yes | yes |
| pg-17611-r2 | Summa Theologiae | 93% | index | · | yes | yes |
| pg-17897-r2 | Summa Theologiae | 94% | index | · | yes | yes |
| pg-18755-r2 | Summa Theologiae | 94% | index | · | yes | yes |
| pg-19950-r2 | Summa Theologiae | 94% | index | · | yes | yes |
| ia-summa-supplement | Summa Theologiae | 0% | index | · | yes | yes |
| pg-69185 | Tales of the Long Bow | 98% | map | yes | yes | yes |
| pg-61764 | Tennyson (Bookman Booklets) | 83% | map | yes | yes | yes |
| pg-62086 | Thackeray (Bookman Booklets) | 86% | map | yes | yes | yes |
| ebible-dra-acts-r2 | The Acts of the Apostles (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-apocalypse-r2 | The Apocalypse of St. John (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-11605-r2 | The Appetite of Tyranny | 96% | map | yes | yes | yes |
| ia-theartofdyingwel00belluoft | The Art of Dying Well | 0% | map | yes | yes | yes |
| ia-theartofthinking00balmuoft-r2 | The Art of Thinking Well | 0% | map | yes | yes | yes |
| ia-ascentofmountcar00johnuoft-ne | The Ascent of Mount Carmel | 0% | map | yes | yes | yes |
| schaff-creeds2-athanasian-la | The Athanasian Creed | 0% | · | · | yes | · |
| schaff-creeds2-athanasian-en | The Athanasian Creed | 0% | · | · | yes | · |
| ia-stignatiusautobi00ignauoft-r2 | The Autobiography of St. Ignatius | 0% | map | yes | yes | yes |
| pg-5265-r2 | The Ball and the Cross | 98% | map | yes | yes | yes |
| pg-32167-r2 | The Ballad of St. Barbara and Other Verses | 0% | map | yes | yes | yes |
| pg-1719-r2 | The Ballad of the White Horse | excluded (verse) | map | yes | yes | yes |
| pg-11560-r2 | The Barbarism of Berlin | 100% | map | yes | yes | yes |
| ia-beliefofcatholic0000knox-r3 | The Belief of Catholics | 0% | map | yes | yes | yes |
| pg-35155-r2 | The Betrothed | 100% | map | yes | yes | yes |
| ebible-dra-deuteronomy-r2 | The Book of Deuteronomy (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-esther-r2 | The Book of Esther (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-exodus-r2 | The Book of Exodus (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-genesis | The Book of Genesis (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-job-r2 | The Book of Job (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-josue-r2 | The Book of Josue (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-judges-r2 | The Book of Judges (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-judith-r2 | The Book of Judith (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-leviticus-r2 | The Book of Leviticus (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-nehemias-r2 | The Book of Nehemias (Second Esdras) (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-numbers-r2 | The Book of Numbers (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-proverbs-r2 | The Book of Proverbs (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-psalms-r3 | The Book of Psalms (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-ruth | The Book of Ruth (Douay-Rheims) | 0% | map | yes | yes | yes |
| ia-bookofloverbelov00lluluoft-nb3 | The Book of the Lover and the Beloved | 0% | map | yes | yes | yes |
| ebible-dra-tobias | The Book of Tobias (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-wisdom | The Book of Wisdom (Douay-Rheims) | 0% | map | yes | yes | yes |
| peo-trent-1848-r2 | The Canons and Decrees of the Council of Trent | 0% | map | yes | yes | yes |
| ebible-dra-canticle | The Canticle of Canticles (Douay-Rheims) | 0% | map | yes | yes | yes |
| ia-thecatechismofth00donouoft-r3 | The Catechism of the Council of Trent | 0% | map | yes | yes | yes |
| pg-15067 | The Cathedral | 100% | map | yes | yes | yes |
| pg-76305-r2 | The Catholic Church and Conversion | 84% | map | yes | yes | yes |
| pg-78085-r2 | The Catholic Church and History | 96% | map | yes | yes | yes |
| ia-libraryofstfranc03fran_0-r2 | The Catholic Controversy | 0% | map | yes | yes | yes |
| ebible-dra-james | The Catholic Epistle of St. James (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-jude | The Catholic Epistle of St. Jude (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-45304-45305-r3 | The City of God | 82% | map | yes | yes | yes |
| pg-1696 | The Club of Queer Trades | 99% | map | yes | yes | yes |
| ia-collectedpoemsof00meyniala-nb2 | The Collected Poems of Alice Meynell | 38% | map | yes | yes | yes |
| ia-collectedpoemsof0000ches-c1 | The Collected Poems of G. K. Chesterton | 0% | map | yes | yes | yes |
| ia-confessionsofaco00bensuoft-nb-r3 | The Confessions of a Convert | 0% | map | yes | yes | yes |
| pg-14328-r2 | The Consolation of Philosophy | 65% | map | yes | yes | yes |
| ia-coward00bens-0 | The Coward | 0% | map | yes | yes | yes |
| pg-11554-r2 | The Crimes of England | 88% | map | yes | yes | yes |
| ia-thecrownofsorrow00gooduoft | The Crown of Sorrow | 0% | map | yes | yes | yes |
| ia-darknightofsoul00sain-ne | The Dark Night of the Soul | 0% | map | yes | yes | yes |
| ia-thedecreesofthe00unknuoft-r2 | The Decrees of the Vatican Council | 0% | map | yes | yes | yes |
| pg-12245-r2 | The Defendant | 95% | map | yes | yes | yes |
| ia-dialogueofseraph00cath | The Dialogue of St. Catherine of Siena | 0% | map | yes | yes | yes |
| pg-76464 | The Dialogues of Plato, Volume II: Meno, Euthyphro, Apology, Crito, Phaedo, Gorgias | 55% | map | yes | yes | yes |
| ia-dialoguesofsaint00greg-ocr2-r4 | The Dialogues of Saint Gregory | 0% | map | yes | yes | yes |
| ia-divineeuchariste00eyma-r3 | The Divine Eucharist: The Eucharist and Christian Perfection | 0% | map | yes | yes | yes |
| ia-thedivinemotherh00voniuoft-nb3 | The Divine Motherhood | 0% | map | yes | yes | yes |
| ia-cu31924029359332-vatican-i-english | The Dogmatic Constitutions of the First Vatican Council | 0% | map | yes | yes | yes |
| ia-thedolorouspassion | The Dolorous Passion of Our Lord Jesus Christ | 0% | map | yes | yes | yes |
| pg-48927-r2 | The Dream of Gerontius | excluded (verse) | map | yes | yes | yes |
| ia-ecclesiasticalhi00euse-r3 | The Ecclesiastical History of Eusebius Pamphilus | 0% | map | yes | yes | yes |
| ia-onchristiandoctr00augu-r3 | The Enchiridion | 0% | map | yes | yes | yes |
| ebible-dra-philemon | The Epistle of St. Paul to Philemon (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-colossians | The Epistle of St. Paul to the Colossians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-ephesians | The Epistle of St. Paul to the Ephesians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-galatians | The Epistle of St. Paul to the Galatians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-hebrews-r2 | The Epistle of St. Paul to the Hebrews (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-philippians | The Epistle of St. Paul to the Philippians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-romans | The Epistle of St. Paul to the Romans (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-titus | The Epistle of St. Paul to Titus (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-65688-r2 | The Everlasting Man | 98% | map | yes | yes | yes |
| ia-theexcellenceoft00frinuoft | The Excellence of the Rosary | 0% | map | yes | yes | yes |
| ia-thefaithofourfathers | The Faith of Our Fathers | 0% | map | yes | yes | yes |
| ebible-dra-esdras-1-r2 | The First Book of Esdras (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-kings-1-r2 | The First Book of Kings (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-machabees-1 | The First Book of Machabees (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-paralipomenon-1-r2 | The First Book of Paralipomenon (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-john-1 | The First Epistle of St. John (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-corinthians-1 | The First Epistle of St. Paul to the Corinthians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-thessalonians-1 | The First Epistle of St. Paul to the Thessalonians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-timothy-1 | The First Epistle of St. Paul to Timothy (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-peter-1 | The First Epistle of St. Peter (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-59239 | The Flying Inn | 93% | map | yes | yes | yes |
| ia-a580635100fabeuoft-r2 | The Foot of the Cross; or, The Sorrows of Mary | 0% | map | yes | yes | yes |
| fp-20090501 | The Footsteps at the Lock | 99% | map | yes | yes | yes |
| ia-a591664700mannuoft | The Four Great Evils of the Day | 0% | map | yes | yes | yes |
| ebible-dra-kings-4-r2 | The Fourth Book of Kings (Douay-Rheims) | 0% | map | yes | yes | yes |
| ia-frenchrevolution00bellrich | The French Revolution | 0% | map | yes | yes | yes |
| ia-friendshipofchri00bens-nb-r3 | The Friendship of Christ | 0% | map | yes | yes | yes |
| ia-gloriesdivinegra00scheuoft | The Glories of Divine Grace | 0% | map | yes | yes | yes |
| pg-72411-r2 | The Glories of Mary | 97% | map | yes | yes | yes |
| ebible-dra-john | The Gospel According to St. John (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-luke-r2 | The Gospel According to St. Luke (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-mark-r2 | The Gospel According to St. Mark (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-matthew-r2 | The Gospel According to St. Matthew (Douay-Rheims) | 0% | map | yes | yes | yes |
| ia-thegreatcommenta05lapiuoft-r2 | The Great Commentary of Cornelius a Lapide: S. John's Gospel, Chapters I to XI | 0% | map | yes | yes | yes |
| ia-thegreatcommenta04lapiuoft-r2 | The Great Commentary of Cornelius a Lapide: S. Luke's Gospel | 0% | map | yes | yes | yes |
| ia-thegreatcomment02lapiuoft-r2 | The Great Commentary of Cornelius a Lapide: S. Matthew's Gospel, Chapters X to XXI | 0% | map | yes | yes | yes |
| ia-greatencyclicall00cath | The Great Encyclical Letters of Pope Leo XIII | 0% | map | yes | yes | yes |
| pg-24526-r2 | The Idea of a University | 93% | map | yes | yes | yes |
| pg-1653-r2 | The Imitation of Christ | 98% | map | yes | yes | yes |
| se-incredulity-father-brown | The Incredulity of Father Brown | 0% | map | yes | yes | yes |
| pg-204-r2 | The Innocence of Father Brown | 98% | map | yes | yes | yes |
| ia-interiorcastleor00tere | The Interior Castle; or, The Mansions | 0% | map | yes | yes | yes |
| ia-jesuitmartyrsofc0000devi | The Jesuit Martyrs of Canada | 0% | map | yes | yes | yes |
| pg-69443 | The Kiss to the Leper | 97% | map | yes | yes | yes |
| ia-theknightsofthecross | The Knights of the Cross | 0% | map | yes | yes | yes |
| ebible-dra-lamentations | The Lamentations of Jeremias (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-7165-r2 | The Legends of Saint Patrick | excluded (verse) | map | yes | yes | yes |
| pg-6367-r2 | The Life and Legends of Saint Francis of Assisi | 100% | map | yes | yes | yes |
| ia-lifeofalllivingp0000fult-r2 | The Life of All Living | 0% | map | yes | yes | yes |
| ia-lifesaintfranci02bonagoog-r2 | The Life of Saint Francis | 0% | map | yes | yes | yes |
| pg-8120-r2 | The Life of Saint Teresa of Jesus | 99% | map | yes | yes | yes |
| ia-lifeofsirthomasm00ropeuoft | The Life of Sir Thomas More | 0% | map | yes | yes | yes |
| ia-lifeofstcolumban0207jona | The Life of St. Columban | 0% | map | yes | yes | yes |
| ia-butler-1842-eulalia | The Life of St. Eulalia of Merida | 0% | map | yes | yes | yes |
| ia-lifeofstjohnofcr00lewi | The Life of St. John of the Cross | 0% | map | yes | yes | yes |
| pg-45604-r2 | The Lives of the Saints: February | 85% | map | yes | yes | yes |
| pg-46947-r2 | The Lives of the Saints: January | 86% | map | yes | yes | yes |
| pg-20450 | The Lives of the Saints: January, February, and March | 77% | map | yes | yes | yes |
| pg-49604 | The Lives of the Saints: July | 83% | map | yes | yes | yes |
| pg-48395-r2 | The Lives of the Saints: March | 89% | map | yes | yes | yes |
| pg-1720-r2 | The Man Who Knew Too Much | 100% | map | yes | yes | yes |
| pg-1695-r2 | The Man Who Was Thursday | 98% | map | yes | yes | yes |
| ia-minorworksofstte00tere-nb-r4 | The Minor Works of St. Teresa | 0% | map | yes | yes | yes |
| ia-themirrorofperfection-nb-r3 | The Mirror of Perfection | 0% | map | yes | yes | yes |
| pg-18482-r2 | The Most Ancient Lives of Saint Patrick | 84% | map | yes | yes | yes |
| ia-mysteryofiniquit00furf | The Mystery of Iniquity | 0% | map | yes | yes | yes |
| ia-mysticalknowledg00loui | The Mystical Knowledge of God | 0% | map | yes | yes | yes |
| pg-20058-r3 | The Napoleon of Notting Hill | 97% | map | yes | yes | yes |
| pg-13468 | The New Jerusalem | 68% | map | yes | yes | yes |
| ia-newlifelavitanuo00dantrich | The New Life (La Vita Nuova) | 0% | map | yes | yes | yes |
| schaff-creeds2-nicene-la | The Nicene Creed in Latin (325 and 381) | 0% | · | · | yes | · |
| ia-outlineofsanity0000ches | The Outline of Sanity | 0% | map | yes | yes | yes |
| ia-pathtorome00bell | The Path to Rome | 0% | map | yes | yes | yes |
| pg-59770 | The Plays of Roswitha | 99% | map | yes | yes | yes |
| pga-0900711 | The Poet and the Lunatics | 100% | map | yes | yes | yes |
| ebible-dra-abdias | The Prophecy of Abdias (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-aggeus | The Prophecy of Aggeus (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-amos | The Prophecy of Amos (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-baruch | The Prophecy of Baruch (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-daniel-r2 | The Prophecy of Daniel (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-ezechiel-r2 | The Prophecy of Ezechiel (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-habacuc | The Prophecy of Habacuc (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-isaias-r2 | The Prophecy of Isaias (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-jeremias-r2 | The Prophecy of Jeremias (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-joel | The Prophecy of Joel (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-jonas | The Prophecy of Jonas (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-malachias | The Prophecy of Malachias (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-micheas | The Prophecy of Micheas (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-nahum | The Prophecy of Nahum (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-osee-r2 | The Prophecy of Osee (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-sophonias | The Prophecy of Sophonias (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-zacharias-r2 | The Prophecy of Zacharias (Douay-Rheims) | 0% | map | yes | yes | yes |
| ia-queenofsevenswor0000ches | The Queen of Seven Swords | 0% | map | yes | yes | yes |
| ia-resurrectionofro0000gilb-r2-ocr2 | The Resurrection of Rome | 0% | map | yes | yes | yes |
| pga-0900401 | The Return of Don Quixote | 100% | map | yes | yes | yes |
| ia-rhythmoflifeando00meynuoft | The Rhythm of Life and Other Essays | 0% | map | yes | yes | yes |
| ia-sacramentoffrien00schuuoft | The Sacrament of Friendship | 0% | map | yes | yes | yes |
| ia-scaleorladderofp00hilt-r3 | The Scale of Perfection | 0% | map | yes | yes | yes |
| ebible-dra-kings-2-r2 | The Second Book of Kings (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-machabees-2-r2 | The Second Book of Machabees (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-paralipomenon-2-r2 | The Second Book of Paralipomenon (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-john-2 | The Second Epistle of St. John (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-corinthians-2-r2 | The Second Epistle of St. Paul to the Corinthians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-thessalonians-2 | The Second Epistle of St. Paul to the Thessalonians (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-timothy-2 | The Second Epistle of St. Paul to Timothy (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-peter-2 | The Second Epistle of St. Peter (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-70175-r2 | The Secret of Father Brown | 99% | map | yes | yes | yes |
| ia-the_secret_of_mary_1926-louis_marie_grignon_de_montfort | The Secret of Mary | 0% | map | yes | yes | yes |
| pg-64882-r2 | The Servile State | 96% | map | yes | yes | yes |
| ia-sevenecumenicalc00perc | The Seven Ecumenical Councils | 0% | map | yes | yes | yes |
| ia-sevenwordsspoken00bell-r3 | The Seven Words Spoken by Christ on the Cross | 0% | map | yes | yes | yes |
| ia-shepherdhermas01taylgoog | The Shepherd of Hermas | 0% | map | yes | yes | yes |
| ia-sinnersguide00luis | The Sinner's Guide | 0% | map | yes | yes | yes |
| ia-thespiritualcombat-nb-ocr2-r2 | The Spiritual Combat | 0% | map | yes | yes | yes |
| pg-62680-r2 | The Superstition of Divorce | 92% | map | yes | yes | yes |
| ia-superstitionsofs0000unse-q9f6 | The Superstitions of the Sceptic | 0% | map | yes | yes | yes |
| pga-0900731 | The Sword of Wood | 86% | map | yes | yes | yes |
| ia-thingwhyiamcatho00ches-0-r2-ocr2 | The Thing | 0% | map | yes | yes | yes |
| ebible-dra-kings-3-r2 | The Third Book of Kings (Douay-Rheims) | 0% | map | yes | yes | yes |
| ebible-dra-john-3 | The Third Epistle of St. John (Douay-Rheims) | 0% | map | yes | yes | yes |
| pg-1721 | The Trees of Pride | 98% | map | yes | yes | yes |
| pg-70690-r2 | The Trial of John Jasper for the Murder of Edwin Drood | 97% | map | yes | yes | yes |
| ia-a581640200fessuoft | The True and the False Infallibility of the Popes | 0% | map | yes | yes | yes |
| ia-a592027600mannuoft | The True Story of the Vatican Council | 0% | map | yes | yes | yes |
| pg-60057-r3 | The Uses of Diversity | 94% | map | yes | yes | yes |
| pg-18639-r2 | The Victorian Age in Literature | 82% | map | yes | yes | yes |
| ia-thewayofperfecti00tereuoft-ocr2-r3 | The Way of Perfection | 0% | map | yes | yes | yes |
| pg-12037-r2 | The Wild Knight and Other Poems | 12% | map | yes | yes | yes |
| pg-223-r2 | The Wisdom of Father Brown | 98% | map | yes | yes | yes |
| ia-wisdomofdesert00birmrich | The Wisdom of the Desert | 0% | map | yes | yes | yes |
| ia-witwisdomofgkche00ches-c1 | The Wit and Wisdom of G. K. Chesterton | 0% | map | yes | yes | yes |
| pga-1100451 | The World's Debt to the Catholic Church | 94% | map | yes | yes | yes |
| pg-77576 | The Writings of the Apostolic Fathers | 64% | map | yes | yes | yes |
| pg-71159 | Thomas Carlyle (Bookman Booklets) | 93% | map | yes | yes | yes |
| ia-thetreatiseonpurgatory | Treatise on Purgatory | 0% | map | yes | yes | yes |
| pg-8092-r2 | Tremendous Trifles | 95% | map | yes | yes | yes |
| pg-12491-r2 | Twelve Types | 91% | map | yes | yes | yes |
| pg-2134-r2 | Utopia of Usurers and Other Essays | 85% | map | yes | yes | yes |
| pg-14203-r2 | Varied Types | 91% | map | yes | yes | yes |
| pl-mbuinga-vatican-ii | Vatican II: Questionnement et valorisation du Concile pour une Église synodale | 0% | map | yes | yes | yes |
| ia-viedesaintraymon0000cons-ne | Vie de saint Raymond de Pennafort | 0% | map | yes | yes | yes |
| ia-viedesaintraymon0000cons-ne-en | Vie de saint Raymond de Pennafort | 0% | · | · | yes | · |
| pg-53841-r2 | Virgin Saints and Martyrs | 97% | map | yes | yes | yes |
| ia-visitstothemosth00liguuoft | Visits to the Most Holy Sacrament | 0% | map | yes | yes | yes |
| pg-27250-r2 | What I Saw in America | 97% | map | yes | yes | yes |
| pg-1717-r2 | What's Wrong with the World | 92% | map | yes | yes | yes |
| pg-67639 | William Blake | 72% | map | yes | yes | yes |
| pga-0900441 | William Cobbett | 97% | map | yes | yes | yes |
| pg-35115-r3 | Wine, Water, and Song | 4% | map | yes | yes | yes |
| ia-yearechrists00rickuoft-r2 | Ye Are Christ's: Eighty-four Considerations for Boys | 0% | map | yes | yes | yes |
<!-- edition-status:end -->

## When you are tasked with a hosted book

1. Read this file, then the edition's rows in [HOSTED-TEXT-INVENTORY.md](HOSTED-TEXT-INVENTORY.md) and [HOSTED-TEXT-QUALITY.md](HOSTED-TEXT-QUALITY.md), and its provenance record in `data/sources/`.
2. Check CENTRAL.md and the open PRs for decisions already made about that book.
3. Start at the earliest step not yet done, and stop where the table says to stop. For a chapter map, start from `python3 tools/auto_map.py <work-id>` (December 20, 2026): it sorts the file's heading blocks into families, picks the family that divides the book, names the books above a numbering that restarts, and prints the draft with CHECK lines and a confidence; `--write "About line."` then puts an accepted draft into the four map files. The older `python3 tools/draft_text_map.py <work-id>` still works for a single fixed heading pattern: it drafts the `WORKS` entry from the headings the file prints and runs the builder's own checks; read it, fix it, then paste it. Exit 2 means no headings were found. For a new Gutenberg text, `tools/fetch_gutenberg_edition.py` exits 3 with one line when gutenberg.org is down; move on to another source, never a mirror. After adding a book, run `python3 tools/hosted_counts.py --write`.
4. Prove fidelity: run `python3 tools/structure_text.py --check`, confirm `sha256sum data/texts/<file>.txt` against `data/library.json`, and run the full validation in [OPERATIONS.md](OPERATIONS.md#validation).
5. Compare the result with Orthodoxy on desktop and phone, in both themes. Include screenshots in the PR.
6. EPUBs are published for every edition with a structure file (owner decision, November 15, 2026). Never mark a text "proofread" without the owner's approval.
7. Transcribing from a scan (`tools/transcribe_scan.py`): its second OCR (`secondOcr`) needs Tesseract with the Latin, Italian, French, and German packs. Cloud containers do not keep it between sessions, so run `bash tools/setup-ocr.sh` first (it installs them with apt and checks each pack), or have it in the environment's setup script.

## Language of a hosted text

An edition's `language` in `data/library.json` (English when absent) maps to a BCP-47 code in `tools/lang_codes.py` (the reader keeps the same map in `scripts/library.js`). A non-English original gets `lang` on its text (reader and chapter pages), `dc:language` and `lang` in its EPUB, `lang` in its PDF, and its own Pagefind language index in the Study search (`pagefind/lang-<code>/`, merged by `assets/study/study.js`). In a translation's reader the English column stays `en` and the original's column takes the original's code. Add a language to both maps before hosting an edition in it; `tests/test_edition_lang.py` fails otherwise.
