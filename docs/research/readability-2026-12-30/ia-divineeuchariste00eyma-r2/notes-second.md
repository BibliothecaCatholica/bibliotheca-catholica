# Second check: The Divine Eucharist, Fourth Series (divineeuchariste00eyma)

Text: work/corrected-text.txt. State handed over: work/before-second-reader.txt. State the final sample was measured on: work/pre-final-sample.txt (plus the one-word fix at leaf 124 already in it). Ledger: work/ledger-second.csv (259 rows).

## Task 1: 20 whole pages (random.seed(19122), two per tenth of 657 body leaves)

3,826 words, 15 differences left by the first reader: 3.9 per 1,000. Seven missing paragraph breaks, 3 wrong words, 4 wrong capitals, 1 punctuation mark. All fixed.

| leaf | differences |
|---|---|
| 83 | 1 paragraph break |
| 85 | "Itself" for "itself" |
| 107, 192, 235, 346, 365, 471, 484, 502, 628, 655 | 0 |
| 110 | "suffering's" for "sufferings" |
| 204 | 1 paragraph break; "dilexi" for "dilexit"; "ones" for "one's" |
| 283 | "Venial" for "venial" |
| 300 | 2 paragraph breaks |
| 408 | 1 paragraph break |
| 500 | "m duty" for "in duty" |
| 595 | 2 paragraph breaks |
| 681 | "Upon" for "upon"; "Very" for "very" |

## Task 2: footnotes

Leaf 411 (note runs on to 412) and leaf 483 (three notes) checked against the page. All 4 notes are present, in order, with numerals; the 4 calls stand where the page prints them; each note paragraph follows the body paragraph with its calls. No change. The pages carry no Scripture references in the notes and no Greek; no Greek was met elsewhere.

## Task 3: opening and end

- Title block agrees with the title page (leaf 19). The half-title on leaf 29 is kept as a heading.
- Comparison of before-reader.txt with the text: no passage longer than a line is gone. The only large differences are note wrappers turned back into body text, running heads and ornament garbage.
- The contents list in the foreword (the five days of the first Retreat) is in order, each entry on its own paragraph. The printed Contents at the back (leaves 698-700) is not transcribed.
- Headings are each on their own paragraph. Roman section numerals: a script check of both engines against paragraph starts found none missing.
- The header above the START line was not touched.

## Task 4: sweeps

- Paragraph breaks, every body leaf (indent in Tesseract boxes, and new blocks in the second engine): candidates judged on whole pages. Net +139 paragraphs (1,768 to 1,907), about 142 added and 3 pre-existing false breaks removed. Eight false breaks that my own insertion script made (put before the second word of a line) were found by the reverse check and reverted; the surviving insertions that could be located by script (138 of 142) sit at an indented line start, and the other 4 were judged on the page view.
- Capitals: about 27 "IS/US/SO/WHO/OUr" slips and several others set to the print's lower case.
- Split words (mostly line breaks without a visible hyphen) joined; stray hyphens and dots removed; a few real wrong words fixed (for example "FRESE" for "during" at leaf 685, "accusation" broken into two paragraphs at 565).
- Quote spacing 1; missing space after comma 1; space before punctuation 1.
- 19 paragraphs with an odd number of double quotes remain: the line ends viewed show that the print lacks the mark.
- Repeated-phrase, digit-glued and stray-symbol sweeps: nothing to fix beyond the above.
- Engine alignment: word differences and places where both engines differ from the text were viewed on lines; the Tesseract-only list was filtered by script and only the plausible entries viewed, so not every entry of it was judged by eye.

Ledger rows by kind (includes the sample fixes and the reverts):

| kind | rows |
|---|---|
| paragraph-break | 151 |
| word-case | 33 |
| word | 17 |
| split-word | 17 |
| stray-mark | 12 |
| false-break | 11 |
| punctuation | 10 |
| sample-fix word-case | 3 |
| sample-fix word | 2 |
| hyphen | 1 |
| quote-spacing | 1 |
| sample-fix split-word | 1 |

## Task 5: final sample (random.seed(19123), one leaf per tenth, task 1 leaves excluded), counted before fixing

| leaf | words | word | punct. | call | note | other | total |
|---|---|---|---|---|---|---|---|
| 53 | 189 | 0 | 1 | 0 | 0 | 0 | 1 |
| 96 | 197 | 2 | 0 | 0 | 0 | 0 | 2 |
| 185 | 202 | 0 | 0 | 0 | 0 | 0 | 0 |
| 280 | 189 | 0 | 0 | 0 | 0 | 0 | 0 |
| 319 | 167 | 0 | 0 | 0 | 0 | 0 | 0 |
| 406 | 193 | 0 | 0 | 0 | 0 | 0 | 0 |
| 472 | 181 | 1 | 0 | 0 | 0 | 0 | 1 |
| 513 | 195 | 0 | 0 | 0 | 0 | 0 | 0 |
| 565 | 170 | 1 | 0 | 0 | 0 | 0 | 1 |
| 692 | 188 | 2 | 0 | 0 | 0 | 0 | 2 |
| all | 1,871 | 6 | 1 | 0 | 0 | 0 | 7 |

Rate: 3.7 differences per 1,000 words (words 3.2, punctuation 0.5, paragraph breaks and headings 0 missed).

Slips (all then fixed):
- 53: "is,- then" for "is, then".
- 96: "return to Its first love" for "its"; "the heart, Is to reason" for "is".
- 472: "It you have not books" for "If".
- 565: "Otherwise they fill" for "otherwise" (the sentence runs on from leaf 564).
- 692: "your con confidence" for "confidence"; "power less" for "powerless".

What limits this number:
- One reader, the same who had just made the second-pass corrections; not blind. Leaf 565 had been viewed and edited earlier in this pass, and several sample pages had been seen in the paragraph sheets.
- 10 pages, 7 slips: the true rate could well be anywhere from about 1.5 to 7.5 per 1,000.
- Faint commas and periods look alike on this scan and were read as matching where the mark was ambiguous.
- Word counts come from the engine reading.
- The slips found are of kinds the sweeps did not fully catch (capitals on ordinary words such as "Its" and "Is", "It" for "If", split words), so more of each are certainly left. At 3.7 per 1,000, expect a few hundred slips in the 121,000 words.

## Unclear places and things still wrong

- Leaves 387, 388: italic Latin "et" prints with the bar of the e almost invisible (looks like "ct"); set as "et".
- Leaf 147: "poverty ir the goods of fortune" reads so on the page (broken n likely); left.
- Leaf 61 "deficree", leaf 619 "love af man", leaf 641 "recommense": as printed.
- Leaf 491: "respond" before the quotation may have a faint colon; left without.
- Leaves 281, 422, 620, 123: apostrophe in "God's" faint or missing in ink; restored.
- Faint or missing sentence periods at line ends are left as read.
- Straight and curly apostrophes are mixed in the text.
- Capitalised "It/Its" referring to the Sacrament or the Word is printed often; other wrong capitals of the same words may remain.
- Paragraph breaks at places where neither engine shows an indent or a new block (for example after a failed alignment) would not have been found.
