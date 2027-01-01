# friendshipofchri00bens: second (independent) check

Text corrected in place: corrected-text.txt. Copy before this check: before-second-reader.txt. Changes: ledger-second.csv. Header, START line and END line unchanged.

## 1. Twenty whole pages (random.seed(1914), two per tenth of 162 body leaves)
Body leaves are 15-183 less 16-18, 59, 60, 125, 126. About 4,900 words (Tesseract token count).

| leaf | errors left by first reader |
|---|---|
| 15, 21, 42, 44, 57, 61, 75, 76, 84, 100, 101, 105 | 0 |
| 121, 143, 145, 156, 158, 170, 172 | 0 |
| 129 | 1: "Caesar." for printed "Cæsar." (ligature) |

Rate: 1 in about 4,900 words, 0.2 per 1,000.

## Errors found outside those pages (all fixed)
- leaves 154-155: the first reader set a call [1] after "I lose all." (p. 138, where none is printed), put the note "II Kings xxiii: 15" there, and left out the call after 'Bethlehem!"' (p. 139). Call removed and set, note moved. This is the serious one.
- leaf 131: "Caesar" to "Cæsar".
- leaf 92: "Matt, v: 14." to "Matt. v: 14."
- leaf 147: 'your son !"' to 'your son!"'.
- leaf 10: copyright and printing-history page restored after the title block, with the Plimpton Press lines printed on the same leaf (copied by script from the second engine's reading, checked on the page; library stamp omitted).

## 2. Footnote audit
- Every printed foot note on 71 pages compared with its note paragraph by eye (foot-of-page crops): all present, in order, numerals and references as printed.
- 123 calls viewed on their printed lines after alignment: 122 right, 1 wrong (above). After the fix, call numbers match note numbers page by page; p. 70 prints 1 twice and p. 97 prints 2 twice.
- Greek: one word, προεγράφη (leaf 121, p. 105); letters and acute agree with the page. Nothing unconfirmed.

## 3. Opening and end
- Title block agrees with the title page. Nihil obstat and Imprimatur are printed before the title page; the text has them after it (left as is).
- Passages removed by the first reader (diff against before-reader.txt): library stamps and shelfmarks, Benson book list (leaf 6), half-title, repeated title page, copyright page (now restored), Longmans lists (leaves 185-188), and foot-note debris that the note paragraphs replace. Nothing of the work found missing.
- Contents agrees with leaves 13-14 (dot leaders shortened or dropped). Chapter openings viewed (leaves 19, 30, 38, 49, 61, 71, 82, 92, 109, 117, 127, 171): headings on their own paragraphs, in order.

## 4. Script sweeps (hits)
- space inside quotes 0; no space outside quotes 0; missing space after punctuation 0; mixed case 0; paragraphs with odd double quotes 0; repeated phrase 0
- space before punctuation 3: one error (leaf 147), two printed rows of dots
- leftover symbols 1 ("&" in the publisher's address); digits glued to letters 1 ("30TH"): both printed
- "that that" 4: one seen on the page (leaf 46); for the other three the Tesseract reading agrees
- ",..." and similar 3: printed ellipses
- paragraphs without end punctuation: title, contents, headings, and "Prerogatives," (leaf 87, comma confirmed on the page)
- Tesseract alignment: word differences were engine noise (superscripts, line-end hyphens, specks) apart from the Cæsar ligature; punctuation differences checked were specks or ellipsis splitting.

## 5. Final sample (random.seed(19141), one per tenth, excluding the task 1 leaves), counted before any fix
| leaf | page | words | word | punct | call | note | other | slips |
|---|---|---|---|---|---|---|---|---|
| 22 | 6 | 269 | 0 | 0 | 0 | 0 | 0 | none |
| 46 | 30 | 297 | 0 | 0 | 0 | 0 | 0 | none |
| 67 | 51 | 278 | 0 | 0 | 0 | 0 | 0 | none |
| 77 | 61 | 266 | 0 | 0 | 0 | 0 | 0 | none |
| 98 | 82 | 265 | 0 | 0 | 0 | 0 | 0 | none |
| 106 | 90 | 274 | 0 | 0 | 0 | 0 | 0 | none |
| 117 | 101 | 194 | 0 | 0 | 0 | 0 | 0 | none |
| 135 | 119 | 277 | 0 | 0 | 0 | 0 | 0 | none |
| 162 | 146 | 275 | 0 | 0 | 0 | 0 | 0 | none |
| 179 | 163 | 256 | 0 | 0 | 0 | 0 | 0 | none |

Rate: 0 differences in about 2,650 words, 0.0 per 1,000. No edit or sweep after the sample.

Limits:
- Zero on ten pages gives a 95 percent upper bound of about 1.1 per 1,000 words (some 45 in the whole book). The pooled 30 pages had 1 error in about 7,500 words.
- One reading by eye, at page-image scale; a doubtful dot or a single letter could slip past.
- The sample was drawn after the sweeps and audits of this check, so it measures the text as it now stands, not the first reader's.
- Pages outside the 30 were not read in full; the misplaced call shows that errors of placement can sit there.
- Not counted: dash spacing, quote style, italics, small capitals (headings such as PSALM, chapter openings).

## Still open or unclear
- No unclear print that affects a reading.
- Words hyphenated at line ends (ground-plan, far-reaching, self-centredness and the like) are judgement calls.
- Printed oddities kept: "Prerogatives," ending a paragraph; "that that"; "Psalm l: 4" (roman l); 'occupied.". . .'.
