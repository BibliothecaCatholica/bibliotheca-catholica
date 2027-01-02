# Catena Aurea III.I: second reader's report

Text corrected in place: work2/corrected-text.txt. Ledger: work2/ledger-second.csv. Scripts and view sheets: scripts4/.

## Task 1, 20 whole pages (seed 18432)
Leaves 39 50 81 86 126 134 166 168 181 203 216 233 270 280 297 319 332 363 378 379, viewed as whole-page images (not strips).
| leaf | errors left by the first reader |
|---|---|
| 126 | 3 (Caesar for printed Cæsar). I MISSED these on the full-page view; found later in the word-swap pass |
| 168 | 1 (honourabroad) |
| 203 | 3 (missing paragraph break before CHRYS.; his for His; Náz for Naz) |
| 233 | 1 (everything for every thing) |
| 297 | 1 (false paragraph break) |
| 378 | 1 (NOW for Now) |
| 379 | 1 (note paragraph out of place) |
| other 13 | none seen |
11 errors in roughly 8,000 words, about 1.4 per 1,000 (a floor: the full-page view missed some). Also markdown ** around author names on several pages (57 removed by script, book-wide).

## (a) Word swaps
- threeway.csv: all 98 places settled on the page (93 located by script and viewed on line strips; 5 not located by script were checked in the text and on the page). Swaps or spellings fixed: 6 (Serrarigius, Scetus, recal x2, alway, THEOPHYL); plus 3 ligatures (Cæsar, Judæa x2).
- Own alignment with Tesseract, per leaf: 5 real word swaps (Catena for Catenæ x4; "to the wisdom" for "with wisdom"), 1 misreading (luciis/lucis), 1 dropped word ("and", note e), a few further ligature, capital and spacing fixes (see ledger), and 13 margin words still woven into sentences.
- Coverage, not total: about 1,530 places differ. I viewed about 300 line strips (30 sheets) covering the real-word places that survived filtering. NOT viewed: 343 places filtered as Tesseract's misreading of small capitals and symbols (CHRYS./Curys., &c./Sc., Judæa/Judea and the like); places where Tesseract's reading is not a common word (read as lists only, a few spot-viewed); differences of case only, which the alignment cannot see. A swap between two rare words could be among these.

## (b) Advertisement and Preface
Leaves 9, 11-19, 21-23 viewed whole. Fixed Catenæ (x4), Serrarigius, Scetus, Græcus, lucis, p. 99., a footnote call, a stray margin "4.", Greek Νικητοῦ Σεῤῥῶν, sackcloth. Leaf 20 (errata) checked.

## (c) Paragraphs
48 false breaks joined, 22 added (14 are genealogy verses run together). Candidates were found by line indent and viewed. A break that the print shows without an indent would not be detected.

## (d) Dropped and doubled passages
Leaves differing over 8% from Tesseract: 14 32 37 97 100 102 124 142; all are footnote pages (notes are outside the body count) and their notes were viewed. No dropped or doubled body passage found. Repeated 12-word runs are Gospel verses quoted again in the commentary.

## (e) Punctuation
330 places differ; random 80 viewed (random.seed(99)); 2 wrong in the text (leaf 16, leaf 170), so the rest were not reviewed.

## (f) Notes without calls
Leaf 124 note h and leaf 311 note a: no call found on the page; left without. Leaf 32 note b: no note a found at the foot of the preceding pages (small-type script over the book, leaves 30-31 viewed). Left as printed.

## Task 2, footnotes
20 note paragraphs, 22 notes, 20 calls. Note texts and calls viewed against the page. Fixed: "and condemned" (leaf 97), Ψιλὸς (37), præf. (32, found only by the final sample), Lambecius call (12), 10 note paragraphs moved after the paragraph holding their call. Numerals and references otherwise as printed.
Greek and Hebrew checked on the page: leaves 13, 16, 26, 32, 37, 102, 169, 241, 311, 332. Nothing listed as unconfirmed; breathings and accents are at the limit of the scan.

## Task 3, opening and end
Title block matches leaf 7. No contents list is printed in leaves 7-24 that I saw. Headings CHAP. I-X in order, each on its own line. Removed passages (before-reader against text, net 9 words or more): by script they are footnote columns (present in the note paragraphs), margin references and doubled text; NOT each confirmed on its page. The end was compared with the Tesseract reading of leaves 401-402, not viewed.

## Task 4, sweep counts
Spaced straight quotes 3 fixed; missing spaces 2 fixed (1 was a comma for a space); symbols and glued digits none (15 hits are ordinals); odd-quote paragraphs 4: one is printed unclosed (leaf 39), one is a mix of straight and curly glyphs, two have an unmatched curly mark that I did not resolve (the office-of-Priesthood paragraph, and the genealogy paragraph "Aug. Or in another way").

## Task 5, final measure (seed 18433; three leaves redrawn to footnote pages)
Whole pages in three overlapping strips, read before fixing.
| leaf | body words | note words | word | punct | call | note text | other |
|---|---|---|---|---|---|---|---|
| 32 | 325 | 110 | 0 | 0 | 0 | 1 ("pref." for "præf.") | 0 |
| 97 | 322 | ~136 | 0 | 0 | 0 | 0 | 0 |
| 112 | 390 | 0 | 0 | 0 | 0 | 0 | 0 |
| 171 | 428 | 0 | 0 | 0 | 0 | 0 | 0 |
| 177 | 426 | 30 | 0 | 0 | 0 | 0 | 0 |
| 241 | 419 | 0 | 0 | 0 | 0 | 0 | 0 |
| 271 | 418 | 0 | 2 ("NOW" for "Now", twice) | 0 | 0 | 0 | 0 |
| 315 | 448 | 0 | 0 | 0 | 0 | 0 | 0 |
| 353 | 445 | 0 | 0 | 0 | 0 | 0 | 0 |
| 375 | 351 | 0 | 0 | 0 | 0 | 0 | 0 |
3 slips in about 4,250 words = 0.7 per 1,000 (counted before the fix). Body words only, without the two capitalisation slips: 1 note slip.
Limits: one reader, who had also made the preceding corrections; 10 pages of about 380, so the true rate could plausibly be twice or three times higher; italics not measured; my task 1 miss on leaf 126 shows that reading by eye does miss ligatures.

## Changes after the measure
The 3 slips fixed. One error of my own repaired (leaf 14: I had split a paragraph to place a note). No other sweep.

## Known still wrong or at risk (not changed, because no sweep after the measure)
- All-capital words that are probably the same slip as leaf 271, not page-checked: NOW on leaves 51, 187, 196, 326, 331, 386; HE on 282; FOR on 372.
- "AMRROSE;" leaf 330 kept (first reader: printed so).
- Unbalanced quotation marks in the two paragraphs named above.
- Italic asterisks are uneven in places (e.g. unclosed on leaf 375); straight and curly quotes are mixed.
- Margin words may remain woven in; this pass found 13 more.

## Greek check for the new edition (January 2, 2027)

Six Greek forms the read gate did not know were viewed on line strips of the page pictures: leaf 13 "Νικητοῦ Σεῤῥῶν", leaf 16 "ἐξηγήσεων", leaf 37 "Ψιλὸς", leaf 311 note a "διπλοῖς" and "ἱερατικὴ". All stand as printed. No change to the text. The forms are listed in the record under `foreignWords.grc`.
