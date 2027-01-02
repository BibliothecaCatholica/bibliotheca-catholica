# Second check: Bellarmine, The Seven Words (1877), scan sevenwordsspoken00bell

Corrected text: corrected-text.txt (original kept as before-second-reader.txt). Changes: ledger-second.csv (29 rows).
Header, START and END lines unchanged. 145 note paragraphs, 391 calls, 391 note symbols.

## Note on how images were read
During the session many image reads returned a "media removed" placeholder instead of the picture, and some
verdicts were first written after such reads. Those checks were redone; what follows rests on rendered images.

## Task 1: 20 whole pages (seed 18771)
Leaves 12,26,42,48,57,64,71,76,90,101,109,111,127,138,140,146,158,169,181,183; about 7,079 words with notes.
- 64: 1 word ("proximity" for printed "proxmity", modernised).
- 12, 42, 109: 1 each, a space left before the footnote symbol.
- The other 16: no difference found.
Rate the first reader left: 4 slips, 0.57 per 1,000 (words only: 0.14 per 1,000). All fixed.

## Whole-text fixes (from all tasks)
- Words (8): proxmity, Angustine, adverting (the first reader had changed it to "advertising"), engulphed,
  unforseen, femine, uuless, shonlders. uuless and shonlders are turned letters, found late and partly by chance.
- Punctuation (9): angels:, labour:, from Me;, Myself;, will;, Paradise;, "hearts of" (stray hyphen),
  "Gospel" (stray period), "ground," on leaf 177 (the printed mark is comma-shaped though the sense wants a period).
- Spaces before footnote symbols (7), missing paragraph breaks (2, leaves 24 and 135), the 2 note moves that follow
  from them, and 1 line-end hyphen (incorruption).

## Task 2: footnotes
All 145 note paragraphs compared with the printed feet: all present, in order, symbols and numerals as printed.
No change. Printed oddities kept: "St. Mark xv. 40" without period (64); "St. Matt. xx." (95); first note on leaf 131
has no asterisk; "Acts. xiii. 48" (24). Calls: 391 match the notes in sequence; the 20 positions where the second
engine disagreed were viewed. Greek: one word (leaf 63), confirmed with its accent.

## Task 3: opening and end
Title block, contents (leaves 15-17) and the 36 chapter headings match the print. The contents really has
"Chapter V." and "Chapter XX." without a dash, and "CHAPTER IX" (leaf 118) has no period. A script comparison with
before-reader.txt found only garbled footnote debris missing, no passage of the work.

## Task 4
Script sweep: quote spacing 0; "close quote no space" 4 (all GOD's); straight apostrophes 8; missing space after
punctuation 0; mixed case 0; other junk only the "||" footnote symbol; repeated words 6 ("that that", all printed);
note placement 391/391. 10 paragraphs with unequal quotes: viewed, left as printed. Paragraph ends flagged by script
were titles, contents, headings and verse.
Word rows (332): 137 where Tesseract supports the old word or neither were viewed; 1 wrong (#19, leaf 55).
Random 60 punctuation/quotation rows: 0 of the changed marks wrong, so the rest were not all viewed. One of the 60
lines (leaf 43) held the word error "shoulders".
Tesseract alignment: differences were sampled or viewed by class (capitals, u/n, punctuation that differs). Most
were italic or small-capital misreadings and paper specks. Not viewed one by one: places where the text has a period
and Tesseract reads none, and most near-match word differences.

## Task 5: final sample (seed 18772), counted before fixing
| leaf | words | word | punct | call | note | other |
|---|---|---|---|---|---|---|
| 13 | 281 | 0 | 0 | 0 | 0 | 0 |
| 36 | 380 | 0 | 0 | 0 | 0 | 0 |
| 53 | 351 | 0 | 0 | 0 | 0 | 0 |
| 68 | 334 | 0 | 0 | 0 | 0 | 0 |
| 93 | 332 | 1 | 0 | 0 | 0 | 0 |
| 107 | 313 | 0 | 0 | 0 | 0 | 0 |
| 137 | 346 | 0 | 0 | 0 | 0 | 0 |
| 151 | 326 | 0 | 0 | 0 | 0 | 0 |
| 165 | 390 | 0 | 0 | 0 | 0 | 0 |
| 185 | 364 | 0 | 0 | 0 | 0 | 0 |
Total 3,417 words, 1 difference: leaf 93 "in-corruption" (line-end hyphen kept). 0.29 per 1,000. Fixed afterwards.

Limits:
- The sample was taken BEFORE several later checks, which then changed text elsewhere (7 symbol spacings,
  uuless, shonlders, the leaf 177 comma). No sample leaf was touched by those.
- One event in 3,417 words: the 95% upper bound is about 1.6 per 1,000.
- Same agent that made the earlier fixes; pages viewed somewhat downscaled; faint commas and specks are hard.
- Turned letters that both engines read as the normal word show only on a full page read, and only 30 of the 174
  body leaves had one (tasks 1 and 5).
- No search for other kept line-end hyphens was made after the sample, as instructed.

## Unclear or possibly still wrong
- Leaf 57 note "Eccles. ii. 11, 17": a faint dot over the comma; kept as comma.
- Leaf 63 "Virgin," and "Gospel": faint dots beside them taken as specks.
- Leaf 177 "ground,": comma on the page; a damaged or wrong sort is possible.
