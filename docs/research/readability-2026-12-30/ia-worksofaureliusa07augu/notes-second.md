# Second check: St Augustine, On the Trinity (tr. Haddan)

Files: corrected-text.txt (corrected in place), before-second-reader.txt (copy taken first), ledger-second.csv (33 rows). Header, START and END lines are unchanged. Scripts: ../scripts2/.

## Title page (leaves 7 and 9)
- Series: "The Works of Aurelius Augustine, Bishop of Hippo. A New Translation. Edited by the Rev. Marcus Dods, M.A. Vol. VII. On the Trinity."
- Translator: Rev. Arthur West Haddan, B.D., Hon. Canon of Worcester, and Rector of Barton-on-the-Heath, Warwickshire.
- Edinburgh: T. & T. Clark, 38, George Street. MDCCCLXXIII (1873).
- The printed index (pp. 441-448) is not in the text. The supplied images stop at leaf 460.

## (a) Lost and doubled text
- LOST, restored: leaf 189, 13 words, "they are not one, and that so far as they differ in sentiment," (copied from Tesseract, page viewed).
- LOST, restored: leaf 21, the heading "BOOK I." at the start of the work.
- DOUBLED: stray numeral after a call, 4 on leaf 159 ("[4]4" to "[7]7") and 1 on leaf 340 ("1[1]").
- Word counts per leaf differed by more than 4 percent only on leaves 7, 9, 16, 17, 19, 20 (title, contents and blank show-through pages; viewed).
- lost2.txt: settled by script, not row by row on the page. The unmatched words are running heads, hyphen splits, signature marks and Tesseract misreadings.
- inv2.txt and 9 near-repeated phrases: judged from the listing and alignment, no page view of each. No engine loop found.

## (b) Word swaps and modernised spellings
- 638 differences listed (528 one-for-one, 63 Tesseract only, 35 uneven, 12 text only); all 638 viewed on whole lines.
- realwords2.json: all 77 rows viewed.
- Fixed: leaf 11 Retractions to Retractations; 213 somewhat to somewhats; 402 distinguishing to distinguish; 57 (note) Transit to Transiit; 246 "ca fully" to "can be fully" (torn corner).
- Limit: the list takes one-for-one differences of up to 3 letters. A swap that both engines share is not in it.

## (c) Paragraph breaks
- Fixed: 1 (leaf 21, title word "THE" had joined the last contents entry).
- Script candidates: 41 possible false breaks and 35 possible missing ones. 16 viewed, all correct. The rest were judged from the listing (centred chapter headings, hanging lines of summaries).
- Chapters run in order in all 15 books. Section gaps match known printed oddities: Book I 23 printed inline; no "1." in the prefaces of Books II and VIII; Book II prints 26 twice and no 27.

## (d) Footnotes (task 2)
- All 303 note pages: foot of page viewed against the note paragraph (not only the 60).
- Wrong numerals: 11, on leaves 66, 74, 112, 219, 316, 322 (3), 361, 388, 451. In the random 60 (seed 60): 2 (leaves 66, 451).
- Also 1 word (57) and 1 punctuation mark (55); spacing before ";" (48, 94, 142).
- Call positions viewed on the random 60 pages: none wrong. Calls on other pages were checked by number order only, except where seen in other checks.
- By script: 994 calls, 303 note paragraphs, all in order and matched. Leaves 45 and 364 print call 4 twice (viewed, kept). Leaves 34, 315 and 434 are correct (viewed). No formula marks remain.

## (e) Punctuation
928 differences between text and Tesseract; a random 80 viewed; 0 wrong in the text. The other 848 were not viewed.

## (f) Headings, running heads, contents
No running head or page number left in the body. Both prefatory pieces and 15 books are present once, in order. Contents leaves 17-19 collated in strips: they match (2 spaced semicolons closed).

## (g) Particular places
- Leaf 52: the page prints a closing quote after "everlasting life" with no opening one. Kept.
- Greek: 25 words compared at twice image size, breathings and accents; all match, leaf 175 included. No Hebrew found.
- Torn corners, leaves 245-246. "when it loves" was a guess ("it" is hidden and neither engine gives it): put back to "when loves". This was done after the final measure.
- Still completed from partly visible letters plus context, where NO engine gives the whole word (decide whether to keep): 245 "seeking" (s...king), "the mind alone" (t), "except" (t; second engine "ex-"), "when any" (...en); 246 "body" (b...y), "bodies" (bo...s), "into themselves" (i), "touch" (tou), "knowledge" (kn / ledge).
- Other completions there rest on letters that are mostly visible or an engine reading: "two", "the will", "looking", "of most", "can be".

## Task 1: full read of 20 leaves (seed 18731)
Leaves 29 64 87 96 112 139 174 183 232 236 245 254 295 300 332 361 384 415 419 438; 16 carry footnotes; about 8,900 words.
Errors the first reader had left: leaf 112 note numeral ("I Cor" for "1 Cor"); leaf 361 the same; leaf 139 space before ")". The other 17 leaves: none. Rate 0.34 per 1,000 words (0.22 without spacing). The two numerals were found in the footnote audit, before the read.

## Task 3: opening and end
Title block matches leaves 7-9. A script comparison with before-reader.txt shows removals are note reorderings, signature marks, engine noise and word fixes; no passage of the work is gone. This was not page-viewed passage by passage.

## Task 4: script sweeps
Spaced or glued quotes 0; missing space after punctuation 0; mixed capitals 0; digits glued to words 0; false breaks 0. "=" twice, both printed. 3 paragraphs with an odd count of double quotes (letter to Aurelius; the leaf 52 passage; a "Depart into everlasting fire" passage), kept. Doubled words (83) are "that that" and "1 1 Cor": judged from the listing. Fixed "--" dashes on leaves 242 and 446, and the colon on leaf 34.

## Task 5: final measure (seed 18732), whole pages, three strips each
| leaf | words | word | punct | call | note | other |
|---|---|---|---|---|---|---|
| 25 | 420 | 0 | 0 | 0 | 0 | 0 |
| 104 | 428 | 0 | 0 | 0 | 0 | 0 |
| 113 | 411 | 0 | 0 | 0 | 0 | 0 |
| 188 | 444 | 0 | 0 | 0 | 0 | 0 |
| 218 | 451 | 0 | 0 | 0 | 0 | 0 |
| 242 | 358 | 0 | 0 | 0 | 0 | 0 |
| 322 | 425 | 0 | 0 | 0 | 0 | 0 |
| 358 | 399 | 0 | 0 | 0 | 0 | 0 |
| 385 | 446 | 0 | 0 | 0 | 0 | 0 |
| 453 | 435 | 0 | 0 | 0 | 0 | 0 |
| total | 4217 | 0 | 0 | 0 | 0 | 0 |

No slips to quote. 8 of the 10 leaves carry footnotes. Rate 0.0 per 1,000 words in the sample.
Limits: zero in 4,217 words does not mean zero in the book (roughly, a rate up to 0.7 per 1,000 is still consistent with it, at 95 percent). The same agent made the corrections and measured them, by eye. Dash spacing, quote style, italics and small capitals were not counted. Torn leaves 245-246 are not in the sample. No sweep followed; the only later change is "when it loves" on leaf 246. A few places were re-viewed afterwards (some note numerals, Greek, torn corners, named footnote leaves, title page) with no other change.

## Torn corners, leaves 245 and 246 (January 2, 2027)

The corners of this leaf are folded over in the scan, so fourteen words had been completed from partly visible letters (rows "damaged-print-completed" in ledger-reader.csv). All fourteen were confirmed on the page pictures of an untorn copy of the same 1873 T. & T. Clark printing (Internet Archive worksofaureliu07augu, leaves 243 and 244, printed pages 225 and 226; same line breaks). One word the earlier pass had missed, "when it loves the body", was put in from that copy (ledger-second-copy.csv). The other copy was found by AG (Agent Board, "Torn pages").

## Greek check for the new edition (January 2, 2027)

Four Greek words the read gate did not know were viewed on line strips of the page pictures: leaf 131 "ἁρμονία" (the breathing is too small to tell rough from smooth on the picture; the reading is kept), leaf 143 "τελεταί", leaf 168 "ἀχώριστα", leaf 175 "ὑποστάσεις". No change to the text. The forms are listed in the record under `foreignWords.grc`.
