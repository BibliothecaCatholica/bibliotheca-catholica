# Final pass (2026-12-30): The Faith of Our Fathers

Text: work/corrected-text.txt. Copy from before this pass: work/pre-final.txt. Ledger rows appended to work/ledger.csv.
Text above the START line, and the END line, are unchanged.

## Index removed
Leaves 368-377 (printed pages 343-352), 29,733 characters. Leaf 367 (p. 342) is the last body page; leaves 378-381 are blank or library marks. No advertisement pages in the text. One ledger row (index-removed). The book page should say the index is left out.

## Debris
| type | changes | leaves |
|---|---|---|
| asterisk | 21 | 92 (3), 122, 147, 193, 207, 213, 216, 224 (2), 229, 234, 240, 242, 246, 256 (2), 312 (2), 344 |
| slash | 6 | 82, 135, 150, 219 (2), 353 |
| caret (one with "$$") | 5 | 110, 119, 297, 350, 353 |
| bullet | 3 | 160, 252, 275 |
| pound, guillemet, ">", "(R)" sign, stray "!" | 1 each | 114, 216, 315, 360, 138 |
| split words joined | 15 | 18, 47, 65, 112, 127, 138, 143, 144, 189, 198, 236, 243 (chapter title), 279, 326, 353 |

- Leaf 122 "*Ps.liL " and leaf 213 "*Vie de Fenelon, " were footnote lines repeated inside body sentences; both already stand in [Note:] blocks.
- Leaf 246: "*t$" is the Greek word printed there, set as τις.
- Left as printed: leaf 91 asterisk and its "*Note:"; "|" and ditto marks in the set tables. No glued-digit words found.
- Split words were searched with the book's and the engine readings' own vocabulary (no dictionary available), so it is not proof that none remain.

## Leaf 137/138 damaged margin
Set from the Unlimited-OCR reading, visible print agreeing (10 rows): passages, different, strangers., bright, triumphant, "the" (before catacombs), bowels, "of France", "of empire", condition.

Left (no complete engine word that agrees with the print):
- 137: '"or Christianity' (print probably lost a first letter); "w*:"; "w t buried"; "in t catacombs"; "temp; of worship".
- 138: "a=.aric"; "merous hordes"; "devas-ed Italy"; "to rule only, who resided" (the page shows "..aly", so "only" is a WRONG reading carried from an engine; the print is evidently not "only").

## Error sample (random.seed(311226); counted before fixing)
Each page image was read against the text, helped by a script diff against the Unlimited-OCR reading. Words are Tesseract counts without the running head (approximate), footnotes included.

| leaf | words | word | punct | other | slips |
|---|---|---|---|---|---|
| 48 | 215 | 0 | 0 | 0 | |
| 69 | 351 | 0 | 0 | 0 | |
| 85 | 388 | 0 | 0 | 0 | |
| 123 | 273 | 0 | 0 | 0 | |
| 187 | 267 | 0 | 0 | 0 | |
| 211 | 276 | 0 | 0 | 0 | |
| 234 | 350 | 0 | 0 | 0 | |
| 283 | 412 | 0 | 0 | 1 | missing paragraph break before "St. Paul says that Jesus was offered once" |
| 307 | 379 | 1 | 0 | 0 | "absolution" where the page prints "absolutioin" (printer's error the text had corrected) |
| 343 | 392 | 0 | 0 | 0 | |
| total | 3303 | 1 | 0 | 1 | 2 differences = 0.6 per 1,000 words (word 0.3, punctuation 0, other 0.3) |

Both slips were then fixed. No sweep followed.
Earlier samples gave 6.3 to 7.9 per 1,000. Ten pages with 2 differences is a small count: the true rate could well be 2 per 1,000. None of the sampled pages is a table page or a damaged page. Leaves 123 and 234 had one debris fix each nearby or on the page before counting (122 foot, 234 "Span* Spaniards").

## Unclear or odd places that remain
- The margin places on leaves 137 and 138 listed above.
- Footnote numerals: leaf 198 "Sess. xxv.", 248 "Apoc. xxi. 27.", 255 "Acts viii. 14-17." (no legible numeral on the page; see table-repair.md). Leaf 249 note number out of sequence as printed.
- Printed oddities kept: leaf 145 "those ot"; leaf 227 "II. Tim. ii. o."; leaf 50 "Rom. x 18"; leaf 353 "contintent"; leaf 307 "absolutioin"; leaf 60 "[confirmed".
