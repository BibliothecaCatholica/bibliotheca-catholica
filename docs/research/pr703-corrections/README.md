# Corrections on top of PR 703 (January 2, 2027)

A page check of PR 703's 5,176 text repairs found 31 wrong rows in a random sample of 295 (11%), 34 rows that delete printed footnotes, and four places where a repair comment was written into the book text. This folder records what was changed on top of 703.

What was done
- Manning's Sin and Its Consequences, On Union with God, Ye Are Christ's, On the Priesthood: all 830 applied rows were read against the page images. Rows where the page prints the earlier wording were put back (24, including printer's errors, which the editions keep); rows where neither wording matched were set to what the page prints (14); deleted footnotes were restored as [Note: ...] blocks with the wording read on the page (13), and two deleted printed items (a section number, a speaker label) were put back; three repair comments were removed.
- Anselm: the arrow notation "_It -> It" removed; two deleted translator's notes restored from the earlier reading (seen printed on the page, wording not re-read letter by letter).
- Letters of Fenelon to women: a nested "[Note:" removed; its five deleted footnotes are NOT restored yet (held.csv), because the earlier reading of them is too garbled to restore without reading the foot of each page.
- Rows the first pass skipped: 71 applied where the place was identified and viewed on the page (40 of them keep a printed footnote as its own block); 23 held because the footnote wording was not seen on the page.
- Seven Words (Bellarmine), Athanasius On the Incarnation and The Spiritual Combat are put back to the text before 703 (6 of 40, 1 of 25 and 16 of 25 sampled rows were wrong, and 14 footnotes were deleted). This project already has texts of these three books read twice against every page (research folder readability-2026-12-30 on PR 654); those replace them in a separate PR.
- Chapter maps (tools/text_pages.py, 32 lines), structure files, Anselm's sentence alignment and one saint-quote position follow the corrected texts.

Not done here
- The EPUB files under downloads/ are not rebuilt: on this branch a local build gives different bytes for all 339 EPUBs, so the ten corrected editions' EPUBs and PDFs must be rebuilt by whoever prepares the merge.
- held.csv lists 32 open places.
- Rows outside the sample in Anselm (1,527), Dogmatic Canons (815) and the Letters (261) were not all read; their samples showed no wrong row (0 of 40, 0 of 40, 0 of 25).

Counts by kind: skipped-row-applied-note-kept 40, skipped-row-applied 31, reverted-to-previous-text 24, footnote-restored 15, corrected-from-page 14, editor-comment-removed 4, printed-words-restored 2, broken-markup-removed 1.

Files: ledger.csv (every change: edition, sheet row, kind, was, now, why), held.csv. The full check reports are in the project files under hosting/pr703-check/.
