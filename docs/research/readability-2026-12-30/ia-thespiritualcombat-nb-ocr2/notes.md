# The Spiritual Combat: readability clean-up (scan TheSpiritualCombat)

## Printing (title page, leaf 7)
Library of Spiritual Works for English Catholics. THE Spiritual Combat, TOGETHER WITH THE SUPPLEMENT AND THE PATH OF PARADISE. BY Laurence Scupoli. A New Translation. RIVINGTONS, London, Oxford, and Cambridge. MDCCCLXXV. (A library stamp covers part of the title page.)

## Corrections by kind (ledger-reader.csv, 1540 rows, this pass only)
| kind | rows |
|---|---|
| junk-removed | 898 |
| punctuation | 210 |
| paragraph (false breaks joined, lost breaks restored) | 166 (incl. 1 from the sample) |
| drop-cap-join | 112 |
| word | 102 |
| running-head-removed | 18 |
| duplicate-heading-removed | 15 |
| numeral | 5 |
| heading | 3 |
| hyphen | 3 |
| front-matter-removed | 3 |
| text-from-engine | 3 |
| mark-removed | 1 |
| repeat-removed | 1 (a line given twice, leaf 224) |

Leaf numbers missing from the edit logs were filled in by matching the words against the Tesseract readings, so a few may be off.

## Opening and end
Removed: Google notice, shelf mark and library stamp, half-title, publisher's address page; at the end the printer's imprint, the advertisements and the Thomas a Kempis specimen page (leaves 326-330). Title block rebuilt from leaf 7. CONTENTS rebuilt by script from the engine readings of leaves 9-16, page numbers checked against the images. Part dividers for the Supplement (leaf 231) and Of Interior Peace (leaf 287) restored.

## Footnotes
The book has none. Scripture references are inline. The five "[Note: Digitized by le]" paragraphs were Google watermarks and were removed. 0 calls, 0 notes.

## Sample (random.seed(1875), one leaf from each tenth of 304 body leaves, 17-326)
Counted before fixing. Word counts are from the second engine, running heads excluded.

| leaf | words | word | punct | call | note | other |
|---|---|---|---|---|---|---|
| 24 | 168 | 0 | 0 | 0 | 0 | 0 |
| 56 | 225 | 0 | 0 | 0 | 0 | 0 |
| 86 | 203 | 0 | 0 | 0 | 0 | 1 |
| 119 | 241 | 0 | 0 | 0 | 0 | 0 |
| 159 | 189 | 0 | 0 | 0 | 0 | 0 |
| 193 | 179 | 0 | 0 | 0 | 0 | 0 |
| 227 | 202 | 0 | 0 | 0 | 0 | 0 |
| 240 | 193 | 0 | 0 | 0 | 0 | 0 |
| 292 | 191 | 0 | 0 | 0 | 0 | 0 |
| 299 | 253 | 0 | 0 | 0 | 0 | 0 |
| total | 2044 | 0 | 0 | 0 | 0 | 1 |

Slip: leaf 86, false paragraph break "necessity. / And if, through want of watchfulness" (printed run-on). Fixed.
Rate: 0.49 differences per 1000 words. Ten pages is a small sample; it does not show the whole book is that clean.

## Printed oddities kept
- Two chapters numbered XXXVIII (the second at leaf 283).
- "after many many years of victory" (leaf 245).
- Opening quotation marks with no closing mark (leaves 67-68, 128).
- Contents wording differs in places from the chapter headings (e.g. XXV "Help"/"Support", XLVII "mode"/"Way").

## Unclear or unconfirmed
- Leaf 127: the foot of the page is blotted in the scan. The text there is the hosted reading and could not be confirmed.
- No Greek in the book.

## Anything still wrong or unchecked
- The 898 junk removals were made by rule with the engine alignment, not each viewed on the page. The rule was found to have eaten a few real items (the "1" of "1 Sam.", drop capitals, "war."); those found were restored, and others may remain.
- Paragraph breaks were restored from line indentation in the Tesseract boxes. Lines it could not locate were only partly checked, and only some restored breaks were viewed on the page, so some breaks may still be missing or false.
- The file header above the START line was left as it was (its account of the cleaning, and "By Lorenzo Scupoli", are unchanged).
