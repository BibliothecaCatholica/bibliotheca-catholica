# The Crown of Sorrow (thecrownofsorrow00gooduoft): page-check notes

## Title page and verso, as printed (leaves 9, 10)
- THE / CROWN OF SORROW / QUADRAGESIMA
- MEDITATIONS ON THE PASSION OF OUR LORD, TOGETHER WITH A HARMONY OF THE PASSION
- BY THE / MOST REV. ALBAN GOODIER, S.J. / ARCHBISHOP OF HIERAPOLIS / AUTHOR OF "THE PRINCE OF PEACE," "THE MEANING OF LIFE," ETC
- LONDON / BURNS OATES & WASHBOURNE LTD / PUBLISHERS TO THE HOLY SEE. No year on the title page.
- First Published 1918; Second Impression 1921; Third Impression 1927; Fourth Impression 1932; Fifth Impression 1936 (last listed).
- Nihil Obstat. FRANCISCUS M. CANONICUS WYNDHAM, CENSOR DEPUTATUS.
- Imprimatur. EDM. CAN. SURMONT, VICARIUS GENERALIS. WESTMONASTERII, Die 16 Maii, 1918.
- MADE AND PRINTED IN GREAT BRITAIN FOR BURNS OATES AND WASHBOURNE LTD
- Last page printer line: The Mayflower Press, Plymouth. William Brendon & Son, Ltd.
- The file header (left unaltered) says 1918; this copy is the 1936 Fifth Impression.

## Tallies
- Judge places: 382, all viewed on sheets s-0 to s-31. Against the input text: changed 98; changed for structure only (the "[Note: ]" wrapper and the like) 113; no change 170; unclear 1. Verdicts per index in judge-tally.csv were derived by comparing the input with the final text.
- Ledger: 671 rows (split-word 253, other 246, word 67, punctuation 63, heading 34, stamp-removed 3, front-matter 3, line-restored 1, running-head 1). Rows for global replacements take the leaf from automatic location and may be a leaf out.
- "[Note: ...]" wrappers removed throughout; none was a footnote. The printed "[NOTE.—...]" on leaves 70-71 is kept.
- Ligatures restored (Cæsar, Judæa, Galilæan) and "MATT," corrected to "MATT.", checked on line crops.

## Dropped lines and headings (KNOWN PROBLEM leaves)
No real body line or heading found missing on leaves 19, 29, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 56, 58, 60, 62, 64, 66, 68, 70, 72, 73, 74, 76, 78, 80, 82, 84, 86, 88, 90, 91, 92, 94, 96, 104, 108, 110, 112, 114 (first and last four Tesseract lines of each compared with the text; the only two misses, leaves 40 and 72, are headings present in the text that Tesseract misread). VII, XVIII, XXI and XLVIII are present. Nothing was restored for this item. One sentence on leaf 109 had dropped words ("with Our Lord;", "but neither would"), taken from the uocr reading and checked on the image.

## Contents and headings
Contents on leaves 11-12. All 52 headings (I-LII) are in the body, in order, each on its own line. Several had been run into the preceding paragraph. Contents page numbers repaired singly; "CONTENTS" added; running head "viii Contents PACK" removed. Printed without a period: III heading; XVIII and XLVIII in the contents.

## Error rate sample (step G), random.seed(1918)
Collation was by reading each page image against the page's text; word counts approximate (page spans).

Sample 1 (after A-F)
| leaf | words | word | punct | other |
|---|---|---|---|---|
|14|292|0|0|0|
|36|305|0|0|0|
|44|289|0|0|0|
|63|317|0|0|0|
|73|309|0|0|0|
|86|299|0|0|0|
|102|322|0|0|0|
|113|298|0|0|0|
|130|303|0|0|0|
|151|283|0|0|0|
Total about 3,017 words, 0 errors.

After sample 1 a sweep joined paragraphs wrongly broken at page turns (9 places, none on a sample 1 leaf), so 10 fresh leaves were sampled.

Sample 2
| leaf | words | word | punct | other |
|---|---|---|---|---|
|19|309|0|0|0|
|31|297|0|0|0|
|45|313|0|0|0|
|60|286|0|0|0|
|76|270|0|0|0|
|88|368|0|0|0|
|109|289|0|0|0|
|116|297|0|0|0|
|132|310|0|0|0|
|146|314|0|0|0|
Total about 3,053 words, 0 errors. Leaf 146 was one of the joined places (checked as fixed).

Caveat: zero in about 6,000 words does not mean the book is error-free. Both samples came after whole-book comparisons against two OCR engines, and the collation was one visual pass by the same reader who corrected. Errors were still found outside the samples late on (the page-turn breaks; one numeral on leaf 97 that I had wrongly altered and then restored).

## Unclear or damaged print
- Leaf 97: "JOHN xviii. 59, 40." First digit of 59 looks like 5 (the sense suggests 39); left as 59.
- Leaf 64: "One may say": the m is broken; read as may.
- Leaf 116: "John." has a broken n; read as John.
- Leaf 118: the colon in "which saith:" is broken.
- Leaf 137: period after "sons of men" is faint.
- Leaf 54: "them a sign. saying" has a period as printed.

## Missing / unfit
Nothing found that could not be supplied. Leaf 157 has no image (not part of the text as far as the OCR shows: after the last page only library and scan matter). Paragraph breaks outside the sampled pages were checked by heuristics only. Small caps in headings are rendered as capitals. Nothing found unfit.

## read_trust after
231 places (before 537): words-differ 79, word-against-word 109, extra-in-text 20, missing-from-text 13, unread-second-reads 6, split-word 4. Not all 231 were reviewed individually after correction.
