# The Faith of Our Fathers: page-check notes

Corrected text: work/corrected-text.txt (about 124,800 words). Ledger: work/ledger.csv (634+4 rows). Header, START and END lines are byte-identical to the input.

## Title page and verso (catalogue is wrong)
- "THE / FAITH OF OUR FATHERS"; "Being a Plain Exposition and Vindication of the Church Founded by Our Lord Jesus Christ"; "BY / JAMES CARDINAL GIBBONS / Archbishop of Baltimore".
- "One Hundred and Tenth Carefully Revised and Enlarged Edition"; "Two Million Copies Distributed".
- Publisher: NEW YORK, P. J. KENEDY & SONS, PRINTERS TO THE HOLY SEE (device dated 1826). NOT John Murphy, Baltimore.
- No year of printing on the title page; printing year unknown (after 1917).
- Copyright lines: 1917 and 1904 By JOHN MURPHY COMPANY; 1895, 1879, 1876 By JOHN MURPHY & CO. "Printed in the United States of America".
- Prefaces: original (Richmond, November 21st, 1876), eleventh edition (1879), forty-seventh (1895), eighty-third revised (Baltimore, May 1st, 1917).

## Tallies (899 places)
changed 325; unchanged 521; unclear 4; left without per-item judgement (table pages) 49.

## Headings and contents
All 31 chapter headings present and in order (CHAPTER I, II, XX, XXX restored; several section numerals restored, including "II" on leaf 327, found by the sample). Contents pages (leaves 16-17) checked. Chapter openings checked.

## Tables
- Leaves 59, 60, 61, 62: three-column comparison tables SCRAMBLED (columns interleaved, headings garbled). Re-read by OCR.
- Leaf 62 body prose below the table was reordered by hand from the image into its paragraphs (not table cells).
- Leaf 64: the whole denominations table (rotated on the page) is MISSING. Not supplied.
- Leaf 328: homicide list scrambled and the convictions/executions figures (9/5, 27/10, 3/0 on the page) are missing. Re-read.
- Leaf 329: percentage table in sensible order (label, then value); four single words or marks fixed.

## Step G error sample (random.seed(1917); counted before fixing)
| leaf | words | word | punct | other | slips (text -> page) |
|---|---|---|---|---|---|
| 40 | 368 | 0 | 2 | 2 | "to, virtue" extra comma; "Matt xvi" lacks period; footnote numbers bullet->8, *->9 |
| 70 | 358 | 1 | 0 | 1 | "Christendom" -> "christendom"; footnote number '->5 |
| 108 | 373 | 0 | 3 | 1 | "things*" ; "him*" ; "sheep,." ; footnote number bullet->6 |
| 142 | 439 | 2 | 1 | 2 | "despised" -> "depised" (printed so); "*U," -> "5 II." (word and comma); footnote numbers 5, 6 |
| 166 | 390 | 3 | 0 | 2 | footnote "28 Cor. xv. 45." missing; footnote numbers 26, 27 |
| 208 | 393 | 1 | 1 | 1 | stray "Digitized"; extra quote before "the pure"; footnote number 16 |
| 239 | 362 | 0 | 0 | 0 | |
| 271 | 360 | 0 | 0 | 0 | |
| 327 | 327 | 0 | 0 | 1 | section numeral "II" missing |
| 366 | 353 | 1 | 1 | 0 | "arc" -> "are"; "-that" |
| total | 3723 | 8 | 8 | 10 | 26 differences = 7.0 per 1,000 words (words 2.1, punct 2.1, other 2.7) |

Word counts are from the Tesseract boxes (approximate). The ligature in "Caesars"/"Missae" spelled out was not counted. All slips were then fixed.
While counting leaf 208, a few Google stamp fragments elsewhere were noticed and removed (leaves 81, 187, 193, 295), after leaf 208 was counted and before any sample fix. No other book-wide change followed the sample. The 4 removals touch no sampled leaf.

## read_trust.py
Disagreements per 10,000 compared words: 59.0 (before 72.5); word-against-word 14.5. Most of the rest are footnote numerals Tesseract cannot read.

## Unclear places left
- Leaf 137 (right margin damaged in the scan): "w*:", "w t buried", "Pepin . f France", "seat f empire", "differ <<", "strange \", "in t catacombs", "p sages", "temp; of worship", "bri; t dawn", "a=.aric", '"or Christianity'.

## Missing and not supplied
Leaf 64 table; leaf 328 figures.

## Fitness
- Not fit as it stands: table leaves 59-62, 64, 328.
- Footnote reference numbers inside [Note:] blocks are widely misread (bullets, asterisks, quotes, letters for raised numerals). This is the commonest error left, and many footnote blocks stand between paragraphs away from their page.
- Wrong catalogue imprint (see above).
- The scan is a Google Books copy with margin specks and a damaged margin on leaf 137.

## Dec 30: final state for hosting
- corrected-text.txt is the text to build from. The index is left out (leaves 368 to 377, 29,733 characters, one logged deletion).
- Suggested line for the edition note: "The printed index is left out for now; see the scan."
- Imprint for the header: New York, P. J. Kenedy & Sons, One Hundred and Tenth Carefully Revised and Enlarged Edition, no printing year; copyright 1917 John Murphy Company.
- Final sample: 2 differences in 3,303 words on 10 fresh random pages (final-pass.md).
- Leaf 138: "to rule [It]aly, who resided". The page has lost the first letters at the inner margin and shows "aly,", which Tesseract also reads; the other engine guessed "only". The bracket marks the letters we supplied.
- Still as read at the damaged margin of leaves 137 and 138: '"or Christianity', "w*:", "w t buried", "in t catacombs", "temp; of worship", "a=.aric", "merous hordes", "devas-ed". Worth a line in the edition note.

## Dec 30 evening: damaged margin repaired
Leaves 137 and 138 (printed pages 112 and 113): nine words supplied from the Project Gutenberg edition (ebook 27435) after checking each against the letters still visible on the page image: for, were, the, were, temples, Italy, numerous, devastated, Alaric. Nothing is left bracketed.
