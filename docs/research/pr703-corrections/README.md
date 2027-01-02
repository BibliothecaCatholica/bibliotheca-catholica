# Corrections on top of PR 703 (January 2, 2027)

A page check of PR 703's 5,176 text repairs found 31 wrong rows in a random sample of 295 (11%), 34 rows that delete printed footnotes, and four places where a repair comment was written into the book text. This folder records what was changed on top of 703.

New editions, not overwritten texts (added January 2)
The project rule on corrected editions (docs/PROJECT-RULES.md, rule 1) says a hosted text is never overwritten. So every book whose text PR 703 or this PR changes is now a new edition made with tools/make_corrected_edition.py, and the earlier text, record and checksum are back exactly as they were, marked retired with a pointer to the new edition: On the Priesthood (-ocr2-r4), Manning's Sin (-r2), On Union with God (-r2), Ye Are Christ's (-r2), Dogmatic Canons (-r3), Anselm (-r3), Fenelon's Letters (-nb-r3), Faber's Foot of the Cross (-r2), Confessions of a Convert (-nb-r3), Newman's Discourses (-nb-r4), and the Gutenberg-derived George Bernard Shaw, Napoleon of Notting Hill, Wine Water and Song, City of God, Uses of Diversity and Fancies Versus Fads (-r3 each). Older retired editions of these works point at the newest one.
Three verbatim Project Gutenberg files (pg-19094 Magic, pg-69581 Sacred and Legendary Art, pg-71159 Carlyle) are left exactly as they were: they are unmodified Gutenberg copies with their licence text, and the chapter map already kept the advertisements out of the reading pages. The Friendship of Christ is also back to its earlier text; its twice-read text becomes its one new edition in the cleaned-books PR.
The reader now carries a saved reading place over from the edition a corrected edition replaces (scripts/library.js). The tool gained a --how option, so that the header, the edition note and the record say truthfully how the changes were decided, and it accepts the Gutenberg-derived start marker.

What was done
- Manning's Sin and Its Consequences, On Union with God, Ye Are Christ's, On the Priesthood: all 830 applied rows were read against the page images. Rows where the page prints the earlier wording were put back (24, including printer's errors, which the editions keep); rows where neither wording matched were set to what the page prints (14); deleted footnotes were restored as [Note: ...] blocks with the wording read on the page (13), and two deleted printed items (a section number, a speaker label) were put back; three repair comments were removed.
- Anselm: the arrow notation "_It -> It" removed; two deleted translator's notes restored from the earlier reading (seen printed on the page, wording not re-read letter by letter).
- Letters of Fenelon to women: a nested "[Note:" removed; its five deleted footnotes are restored from the foot of each page image (one reference reads "1 Cor. iv. 3" on the page, where the earlier reading had "iv. 1"), and four paragraphs that were left cut in two at those page turns are joined again.
- Rows the first pass skipped: 71 applied where the place was identified and viewed on the page (40 of them keep a printed footnote as its own block); 23 held because the footnote wording was not seen on the page.
- Seven Words (Bellarmine), Athanasius On the Incarnation and The Spiritual Combat are put back to the text before 703 (6 of 40, 1 of 25 and 16 of 25 sampled rows were wrong, and 14 footnotes were deleted). This project already has texts of these three books read twice against every page (research folder readability-2026-12-30 on PR 654); those replace them in a separate PR.
- Chapter maps (tools/text_pages.py, 32 lines), structure files, Anselm's sentence alignment and one saint-quote position follow the corrected texts.
- Advert cuts: four printer's colophons that the cuts removed are put back (Faber's Foot of the Cross, Wine Water and Song, The Uses of Diversity, Fancies Versus Fads), each kept outside the last chapter by the chapter map as before; three stray advert lines are removed (Napoleon of Notting Hill, City of God, Newman's Discourses, with a library stamp there).
- data/library.json is back in the two-space layout used on main, so 703 plus 706 shows only real changes in it. The three Gutenberg texts that lost their CRLF line endings (pg-19094, pg-69581, pg-71159) have them again; their advert cuts stay.

Not done here
- The EPUB files under downloads/ are not rebuilt. On this branch a build changes all 339 EPUBs, because PR 703's attribution change adds publisher, edition and source tags (bc:publisher and the like) to every chapter file. That is intended, so one EPUB and PDF rebuild belongs at the very end of the big merge.
- held.csv lists 27 open places.
- Rows outside the sample in Anselm (1,527), Dogmatic Canons (815) and the Letters (261) were not all read; their samples showed no wrong row (0 of 40, 0 of 40, 0 of 25).

Counts by kind: skipped-row-applied-note-kept 40, skipped-row-applied 31, reverted-to-previous-text 24, footnote-restored 15, corrected-from-page 14, editor-comment-removed 4, printed-words-restored 2, broken-markup-removed 1.

Files: ledger.csv (every change: edition, sheet row, kind, was, now, why), held.csv. The full check reports are in the project files under hosting/pr703-check/.
