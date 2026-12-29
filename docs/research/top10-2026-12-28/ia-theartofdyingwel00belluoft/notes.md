# The Art of Dying Well (ia-theartofdyingwel00belluoft): OCR check against page images

## Read first
- This scan holds only the first Book (16 chapters). The contents list 16 chapters and the text ends on printed page 134 with "Laus Deo Semper." Chapter I says the art is divided into two parts; the second is not in this volume. The catalog entry should not present this as the complete work.
- No year is printed on the title page. The header block above the START line still says "First published 1847" and "1847"; it was kept unchanged as instructed. The year comes from the catalog, not the book.
- The text has not had a full proofread (see "Not checked").

## Title page as printed (leaf 7)
- Title: THE / ART OF DYING WELL.
- Author line: Translated from the Latin / OF THE / VENERABLE CARDINAL BELLARMINE.
- Translator line: BY / THE REV. JOHN DALTON.
- Place: London
- Publisher/printer: PRINTED BY RICHARDSON AND SON,
- Other imprint lines: 172, FLEET STREET; / 9, CAPEL STREET, DUBLIN, AND DERBY.
- Year: none printed. A pencilled "1847z" shelf mark is not part of the book. Leaf 8 (verso) is blank.
- Colophon (leaf 156): "RICHARDSON AND SON, PRINTERS, DERBY."
- No half title precedes the title page. "ART OF DYING WELL." heads Chapter I (leaf 23).
- The first line of the text, "CARDINAL BELLARMINE.", is the frontispiece portrait caption (leaf 6). It was kept and corrected. The task listed it among the debris, so remove it if captions are not wanted.

## A. The 290 disagreements
- 201 needed a change in our text.
- 89 were left as ours at that step (the other reading was wrong, or no change was warranted). A few of these spots were touched again by later passes (footnote marks and similar).
- No count was kept of how often the second reading was also wrong among the 201.

## E. Ten-leaf sample (counts found after A to D, before fixing)
| Leaf | Words | Word errors | Punctuation errors | Structure |
|---|---|---|---|---|
| 19 | 191 | 0 | 0 | 0 |
| 26 | 225 | 0 | 0 | 0 |
| 39 | 264 | 0 | 2 | 1 |
| 42 | 251 | 1 | 2 | 0 |
| 46 | 253 | 0 | 2 | 0 |
| 94 | 223 | 0 | 0 | 0 |
| 109 | 264 | 0 | 2 | 1 |
| 121 | 182 | 1 | 1 | 0 |
| 127 | 244 | 0 | 1 | 1 |
| 151 | 243 | 1 | 0 | 0 |
| Total | 2340 | 3 | 10 | 3 |

- Word errors: 1.28 per 1,000 words. Punctuation errors: 4.27 per 1,000. Combined: 5.6 per 1,000 (6.8 with structure).
- Leaf 19 had already had 3 punctuation errors and 1 paragraph break fixed by the front-matter pass. Counting those: punctuation 13, structure 4.
- Differences: 39 missing "......", stray "^", false paragraph break. 42 "Christians" for printed "christians", missing "......", spaced dash. 46 stray bullet, missing closing quote. 109 stray "^", "**" for an opening quote, false paragraph break. 121 "Christians" for "christians", stray period. 127 '""' for quote plus asterisk, footnote run into a sentence. 151 "Anti-phanes" for "Antiphanes".
- Later whole-book passes (footnotes, stray marks, split words, dashes) were made after the sample, so the current error rate is probably lower than these figures. It was not re-measured.

## Later passes (after the sample)
- Stray marks, misread quotation marks and lost or garbled words found by comparing with the Tesseract reading, verified on line crops.
- A final pass found words still split at line breaks ("negli gently", "posses sors" and similar) and spaced em dashes where the page sets them closed. The earlier comparison had ignored spacing differences and so had missed these. Split words were checked on line crops. Dashes were closed by rule after spot checks; "hands — that" (leaf 46) is printed spaced and was left so.
- The Greek word on leaf 124 was OCR garbage ("«Ayes") and now reads κληρός; check the accent placement if it matters.

## D. Headings
- Chapters I to XVI are all present, in order, in both the contents and the body, checked on heading crops and on the contents leaves. None unverified.
- Fixed: "CHAPTER XL" to "XI."; headings split over lines were joined (I, II, III, IV, V, VI, VII, X, XIV). "CHAPTER VII" has no period and the XVI title has no final period, as printed.
- Two contents lines were missing ("The tenth precept ... 73", "On Confirmation ... 81") and one was garbled; fixed.

## F. Footnotes
- Footnotes are now "[Note: ...]" paragraphs after the paragraph that cites them, with their printed marks.
- On the sampled leaves, one was run into the middle of a sentence (leaf 127). Others found elsewhere (preface, chapters IV, VII, IX, XII, XIII, XVI) were also moved.
- Missing footnotes added from the page images include "* London, 1720.", "* Apocalypse xiv. 13.", "* Homily xiii." (leaf 41) and "* De Custodiâ Virginitatis." (leaf 152).

## Removed as not part of the book
- St. Austin's library (Wakefield) lending slip, library stamps, the "COLL CHRISTI REGIS" stamp, stamp debris on leaf 157, and a printer's signature mark.

## Unclear, or printing faults kept
- Leaf 60 "honour to parents- fear": a raised dot or broken mark; left as is.
- Leaf 65 "secret; will": mark unclear; set to the semicolon that is visible.
- Damaged letters read as the intended letter: "&c" (leaf 9 footnote), "tho" read as "the" (leaves 78, 103), "of" (leaf 114, broken f), "satisfaction" (leaf 114, broken f).
- Kept as printed: "precpts" (leaf 35), "cur chamber" (46), "somes hopes" (38), "dececitful" (143), "nobe" (144), "Padagogus", the doubled "the “the loins girt”", and mismatched quote marks in the Confessions footnote.

## Not checked
- This is not a full proofread. Checked: the 290 disagreements, front matter, headings, ten full leaves, footnote placement, patterns of stray marks and split words, and differences from the Tesseract reading.
- Errors shared by both readings elsewhere may remain: missing "......", capitals ("Christian"/"christian": Tesseract reads lowercase on leaves 31, 32 and 36, not verified), paragraph breaks at page turns.
- Quotation marks are inconsistent (straight and curly, stray spaces inside them) and were not normalised.
- Italics are not represented.
- The provenance statements in the header block were not revised (it describes only the earlier automated cleaning).

Ledger: 715 rows (joined-word 304, word 184, punctuation 183, removed-not-book 3, structure 41), including the 219 rule-based joins.
