# Molders of the Medieval Mind: second-reader check

Changes: 30 (ledger-second.csv): 25 dashes, 2 words rejoined, 1 numeral, 1 punctuation mark, 1 false paragraph break.
Header, START and END lines untouched; before-second-reader.txt holds the text as received.

## Task 1: 20 whole pages (random.seed(19441))
Leaves 21 22 35 41 55 65 70 73 88 100 108 119 135 138 139 140 158 164 177 182; 4,739 words.
| leaf | error left by first reader |
|---|---|
| 88 | "330-389" hyphen; page "330–389" |
| 140 | note 65 "IV, I, 451–56"; page "IV, 1, 451–56" |
| 164 | note 125 "1193-1220"; page "1193–1220" |
| 182 | note 18 "1934). pp."; page "1934), pp." |
| other 16 | none found |
4 errors, 0.84 per 1,000 words (0.42 without the two dashes he had already declared). No word errors.

## Footnotes
334 calls and 334 notes. Every note paragraph read against the foot of its page, including carried-over notes; every call checked at its printed position (line crops). Order matches, and each paragraph follows the paragraph holding its last call.
Found: the numeral on leaf 140, the comma on leaf 182, dash slips. No Greek in the text, and none seen in print.

## Opening, end, headings
Title page, rights/imprimatur page, introduction pages and both contents pages match. 46 headings match the print, in order, each on its own line.
Removed passages of before-reader.txt: the long ones are old garbled note paragraphs that reappear rebuilt; nothing of the work found missing.
Above START (not edited): the header says "Francis P. Cassidy"; the title page says "Frank P. Cassidy". The header's correction counts also predate this clean-up.

## Script sweeps (hits, then judgement)
- Spaces inside quotes, missing space outside quotes, straight quotes, missing space after punctuation, mixed case, leftover symbols, odd quote counts, unbalanced parentheses, false breaks by punctuation, repeated six-word runs: 0.
- Space before punctuation 1 (an ellipsis, correct). Doubled punctuation 237 hits (abbreviation plus comma and the like). Digits glued to letters 13 (ordinals). Repeated word 2 ("It it" is printed; other a false hit).
- Line-break leftovers 3: "be- queathed", "Apos- tolic" rejoined; "XLVII- LXIV" set with dash. Roman range "XXXII-XLVII" likewise.
- Numeric ranges: the 22 declared hyphens are all en dashes in print. Also "Henri–Irénée" is printed with a dash.
- Tesseract alignment: 103 body and 140 note disagreements listed; those with a plausible real-word reading were engine misreadings (two "missing" words are on the page).
- Page indentation: 4 breaks before flush lines. Three follow block quotations (kept). Leaf 143 continues the quotation from leaf 142: false break, removed (found by the sweep before the sample, fixed after it; no sampled page affected).

## Final measure (random.seed(19442), one leaf per tenth, Task 1 leaves excluded; counted before fixing)
| leaf | words | word | punct. | call | note text | other |
|---|---|---|---|---|---|---|
| 27 | 226 | 0 | 0 | 0 | 0 | 0 |
| 37 | 200 | 0 | 0 | 0 | 0 | 0 |
| 49 | 351 | 0 | 0 | 0 | 0 | 0 |
| 81 | 233 | 0 | 0 | 0 | 0 | 0 |
| 95 | 219 | 0 | 0 | 0 | 0 | 0 |
| 118 | 209 | 0 | 0 | 0 | 0 | 0 |
| 130 | 225 | 0 | 0 | 0 | 0 | 0 |
| 153 | 227 | 0 | 0 | 0 | 0 | 0 |
| 157 | 308 | 0 | 0 | 0 | 0 | 0 |
| 184 | 245 | 0 | 0 | 0 | 0 | 0 |
| total | 2443 | 0 | 0 | 0 | 0 | 0 |

Rate: 0 per 1,000 words.

Limits:
- 0 in 2,443 words only bounds the rate below about 1.2 per 1,000 (95%).
- It measures the text after my sweeps: leaf 95 had "XLVII- LXIV" until the sweep fixed it.
- One visual reader, page images at about two thirds of scan width, with the text beside the page; a comma/full stop or similar small mark could slip past.
- A script comparison with the second engine also showed no real differences on these leaves, but note text derives from that engine and dashes were normalised.
- Leaf 157: print sets the ellipsis as `earth.”. . .`, text has `earth.” . . .` (spacing only, not counted).

Method note: the image viewer dropped older images during the run, so several page sets were read again in small batches.

## Still wrong or unverified
- Outside the pages read whole, notes, calls and headings were checked but the body was not read. From Task 1, a few small slips are likely to remain (of the order of ten to twenty in the book).

## Unclear places (left as read)
- Leaf 56, note 2: mark after "note 1" looks like a damaged full stop or a comma; text has ".".
- Leaf 146, note 82: last letter of "Tertii" dips below the line; could be "Tertij". Text has "Tertii".

## Printed oddities kept
"p 106" (leaf 14); "It it" (leaf 67); "Hatchette" (introduction); "Leclerq"; "Cubberly"; "310–320—367" (leaf 125); "l'education" without accent (leaf 171).
