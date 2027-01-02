# Second reader notes: Catechism of the Council of Trent (Donovan), thecatechismofth00donouoft

## Publication blocker: printed pages 336 and 337 are not in the scan
Leaf 341 is printed p. 335 and ends "...the great work of redemption". Leaf 342 is p. 338 and begins "selves servants and co-operators". Leaves 342-345 read 338, 339, 338, 339; leaf 346 is 340. Seen on the page images. No other leaf examined holds 336 or 337.
The text therefore runs "the great work of redemption selves servants and co-operators of the Holy Ghost", in the paragraph beginning "The creation and government of the world". About two pages (my estimate, roughly 1,000 words) are missing. They cannot be restored from this scan. Nothing was marked in the text. The header does not mention the gap.

## Leaves 344-345
Duplicates of 342-343 (same printed numbers, same text, 4-gram overlap 583/598 and 532/575). Excluding them is correct. No other duplicate pair found.

## Ledger
ledger-second.csv: 37 rows. Punctuation 12, word-swap 7, false-paragraph-break 5, paragraph-break 4, corrected-on-page 3, modernised-spelling 2, ligature-restored 1, heading-restored 1, small-capitals 1, spacing-or-capitals 1.
Header above START and the END section are unchanged from before-second-reader.txt.

## Task 1: full read of 20 pages (seed 18291)
Leaves 43, 214, 271, 280, 328: one difference each.
- 43: missing "]" after a quoted heading phrase (punctuation)
- 214: period in the text that the page does not print (punctuation)
- 271: "Can. Apost. e. 67" for "c. 67" (note text)
- 280-281: "do study the life" for "to study the life" (word)
- 328: missing opening quote (punctuation)
Leaves 38, 58, 83, 120, 126, 131, 140, 169, 197, 212, 251, 300, 351, 382, 384: none noticed.
5 in about 9,800 words, about 0.5 per 1,000. The per-leaf record for the first leaves read is less explicit than for the later ones.

## (a) Lost or doubled text
No lost passage found on scanned pages; 0 words restored. possibly-lost-lines-2.txt was reviewed by listing, not by viewing every row's image. 14 leaves differed from Tesseract's word count by more than 4% (7, 8, 56, 64, 76, 104, 118, 128, 137, 159, 223, 240, 250, 260); the differences were put down to garbage, margin words, running heads and small-capital lines Tesseract dropped. Images were viewed for 76, 159, 250 and 260 only. Alignment gaps of 5+ words were running heads, footnotes or noise.

## (b) Short word differences
592 differences listed (294 where Tesseract has a dictionary word), all viewed on 575 line strips. realwords.py: 110 rows, 87 already in that list, the other 23 viewed. Fixed: word swaps 7 (leaves 111, 137, 177, 281, 296, 297, 348), modernised spellings 2 (28, 37), ligature 1 (81).
Not fully viewed: 487 other non-dictionary mismatches and 437 spacing or count differences; selected ones were checked, the rest judged from the list to be Tesseract noise.

## (c) Side-notes
57 candidate hits, 53 line strips viewed: no woven side-note found, 0 removed. mg2.txt was not separately viewed.

## (d) Paragraph breaks
1,070 paragraphs. Flagged: 53 possibly false, 37 possibly missing, 23 unlocated (title lines, headings, small capitals). Joined 5 false breaks (178, 194, 262, 41, 353). Added 4 breaks (12, 13, 218, 388) and put one heading on its own line (363). Page tops 223, 295, 331 and 335 are not indented and were left.

## (e) Footnotes
373 note paragraphs, 2,096 calls. 40 random footnote pages (seed 18293), every numeral and call viewed: 1 wrong numeral (195, Ps. xxii. 5 for xxxi. 5), fixed. Three or fewer, so no full recheck. No formula marks remain.
Notes without a matching call: leaves 23, 64, 142, 149, 264, 335; leaf 265 shows an extra call spilling over. Calls not changed. 23 and 142 were already listed by the first reader; 64, 149 and 335 were partly checked on the image; 264 was not confirmed.
The roman-numeral script flagged 109 pages, apparently mostly OCR noise; NOT viewed.
Greek: two places (leaf 222 note 3; leaf 394 note 1), viewed enlarged; no accents are printed that I can see, and the letters match.

## (f) Punctuation where the engines differ
Two random samples of 80 viewed. In the filtered one (seed 18295, from 160) 1 was wrong (214), so no full review. An earlier unfiltered sample (seed 18294, from 1,154) was also viewed. The rest of the engine punctuation differences are unviewed. Dashes on leaves 255 and 266 are present in the text.

## (g) Repeated THE / CATECHISM, headings
They are the title page, preface and part half-titles; kept. PREFACE, Parts I-IV, Articles I-XII, sacraments, commandments, petitions and THE END are present once and in order. No running head found. Page 392 really prints "MEN." for the heading.

## (h) Leaf 250 and leaf 303
250: Tesseract's garbage lines correspond to clean printed lines; text continuous. 303: "hom. 16." kept; the broken letter can look like "nom.".

## (i) Title page (leaf 7)
THE / CATECHISM / OF / THE COUNCIL OF TRENT / PUBLISHED BY COMMAND / OF / POPE PIUS THE FIFTH. / TRANSLATED INTO ENGLISH / BY THE / REV. J. DONOVAN, / PROFESSOR, &C. ROYAL COLLEGE, MAYNOOTH. / [device] / BALTIMORE: / PUBLISHED BY LUCAS BROTHERS, / NO. 170 MARKET STREET.
No date is printed. "Printed by James Young, Baltimore" is on leaf 8. Leaf 7 also has a library stamp and handwriting including 1829. The header gives 1829 as the date; it was not edited.

## Task 3: opening and end
43 runs of 12+ words in before-reader.txt are not found as such in the text; all are footnote fragments regrouped into note paragraphs, none body prose.

## Task 4: script sweeps
Space inside quotes 0; letter after closing quote 0; no space after comma 0; after period 1 (fixed); mixed case 0; leftover symbols 0; digits glued 1 (a date, fine); repeated words 53 (printed oddities and note numbering); repeated phrases 0; double punctuation 5 (roman numerals, fine); about 30 odd-quote paragraphs checked; 5 false-break candidates, printed that way. Space before ; or : in 3 notes, not checked against the page. The straight-quote check did not run (script stopped first).

## Task 5: final measure (seed 18292, 10 leaves, all with footnotes)
Counted before fixing. Word / punctuation / call / note-text / other.
| leaf | words | w | p | c | n | o |
|---|---|---|---|---|---|---|
| 42 | 539 | 0 | 0 | 0 | 0 | 0 |
| 75 | 503 | 0 | 0 | 0 | 0 | 0 |
| 94 | 495 | 0 | 0 | 0 | 0 | 0 |
| 145 | 497 | 0 | 0 | 0 | 0 | 0 |
| 187 | 496 | 0 | 0 | 0 | 0 | 0 |
| 230 | 489 | 0 | 0 | 0 | 0 | 0 |
| 246 | 491 | 0 | 0 | 0 | 1 | 0 |
| 286 | 481 | 0 | 0 | 0 | 0 | 0 |
| 333 | 509 | 0 | 0 | 0 | 0 | 0 |
| 394 | 449 | 0 | 0 | 0 | 0 | 0 |
| total | 4,949 | 0 | 0 | 0 | 1 | 0 |
Slip: leaf 246, "Born. Serm." for "Bern. Serm." (damaged letter); fixed and logged. No sweep afterwards.
Rate: 0.2 per 1,000 body words.
What limits it: ten pages of about 390; one reader comparing by eye, who can read the expected word or miss a faint mark; word counts are body only. Task 1 (0.5 per 1,000) and the sample errors above suggest the true rate is higher than 0.2. It says nothing about the missing pages.

## Greek check for the new edition (January 2, 2027)

The two Greek phrases the read gate did not know were viewed on line strips of the page pictures: leaf 222 note 3 "κληρος" and leaf 394 note 1 "εν αυτω το ναι". Both stand as printed (the printing sets them without accents). No change to the text. The forms are listed in the record under `foreignWords.grc`.
