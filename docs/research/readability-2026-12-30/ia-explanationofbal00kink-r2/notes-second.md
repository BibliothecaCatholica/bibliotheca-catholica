# Kinkead, Explanation of the Baltimore Catechism: independent second check

Text: corrected-text.txt (changed in place). Copy before this pass: before-second-reader.txt. Changes: ledger-second.csv (12 rows). Header, START and END lines untouched. No OCR runs, no network.

## Result
- Final measure (10 fresh whole pages): 0 differences in 3,413 words, 0 per 1,000.
- Task 1 (20 whole pages): 1 slip in 7,128 words, 0.14 per 1,000.
- Page sampling did not find the worst error: a lost passage on leaf 321, found by the engine alignment.

## All changes (12)
| leaf | change |
|---|---|
| 16 | contents, Lesson Thirty-fourth: page 320 -> 326 (damaged digit; the lesson starts on printed page 326). Entered by the first reader from an engine reading |
| 33 | "souls in souls in purgatory" -> "souls in purgatory" |
| 34 | Pen-nance -> Pennance |
| 62 | quote spacing at "Heaven," where |
| 209 | '"A lie to the Holy Ghost. "God' -> '"A lie to the Holy Ghost." God' |
| 219 | bound-aries -> boundaries |
| 221 | "*LESSON TWENTIETH": printed asterisk restored |
| 232 | question 245: asterisk removed (not printed) |
| 249 | stray opening quote before "The first benefit" removed |
| 321 | "cursing, and L the same as cursing": passage of about 25 words was missing ("profane words." / paragraph / "Rash" ... "Blasphemy" is not). Copied from the second engine, checked on the whole page. Already broken in before-reader.txt |
| 348 | stray full stop before "Some seem" |
| 360 | pres-ence -> presence |

## Task 1: 20 whole pages (random.seed(19211))
| leaf | words | slips |
|---|---|---|
| 20 | 407 | 0 |
| 47 | 414 | 0 |
| 58 | 286 | 0 |
| 65 | 400 | 0 |
| 116 | 415 | 0 |
| 124 | 250 | 0 |
| 128 | 341 | 0 |
| 130 | 414 | 0 |
| 170 | 347 | 0 |
| 201 | 366 | 0 |
| 209 | 378 | 1 punctuation: '"A lie to the Holy Ghost. "God' |
| 216 | 332 | 0 |
| 265 | 369 | 0 |
| 274 | 310 | 0 |
| 279 | 382 | 0 |
| 312 | 274 | 0 |
| 323 | 393 | 0 |
| 336 | 407 | 0 |
| 356 | 374 | 0 |
| 368 | 269 | 0 |

## Replace-row audit
- 2,103 replace rows; 1,495 change a letter or digit.
- Tesseract supports the old text or does not support the new: 185. Viewed as line images (rows the script could not place were viewed by their page line): 0 wrong.
- Random 80 of the other 1,310 (random.seed(80)): 0 wrong. 78 confirmed on the page; 2 could not be placed as strips and were checked by script only (#1422 removal of a duplicate "such", word count unchanged; #1558 removal of a junk running head).
- Under the brief's threshold (more than 4 of 80), so the rest were not all viewed.

## Footnotes
One note in the book: "Questions marked with an asterisk (*) are not in No. 1 Catechism." (leaf 46 page viewed; text matches, placed after the paragraph). Its calls are the asterisks on question numbers. No numbered notes, no Greek.

## Structure
- Catechism questions 1 to 421 in order, none missing or doubled, each on its own paragraph; answers on separate "A." paragraphs. Script objections to answer endings are list answers or as printed.
- Asterisks: 215 asterisked questions. The first reader counted 216; question 245 has none. Question starts checked against line images.
- Lessons FIRST to THIRTY-SEVENTH in order, in the body and in the appendix. Contents has 37 lesson entries, each on its own paragraph.
- The appendix numbering (1 to 810) was not separately script-checked in this pass.

## Opening and end
- Title page, imprimatur page, approbations, preface and contents (leaves 3 to 16) viewed; they match apart from the contents page number above.
- Removed passages compared with before-reader.txt: library stamp and shelf marks, running heads, page-rule junk, and the footnote moved to its own paragraph. Nothing of the work found missing.
- Leaf 364 closing "NOTE." is body text, correct. Text ends at question 810 on leaf 387, matching the page; there are no later leaf images (general index left out, as the header says).

## Script sweeps (before the final measure)
| check | hits | real |
|---|---|---|
| leftover junk characters | 0 | 0 |
| digits glued to words | 0 | 0 |
| mixed case in capitals | 0 | 0 |
| space inside / none outside quotes (script patterns) | 0 | 0 (two found by other means: leaves 62, 209) |
| space before punctuation | 0 | 0 |
| no space after punctuation | 188 | 0 |
| doubled punctuation | 49 | 0 (D.D., i. e., viz.) |
| repeated words or phrases | 8 | 1 (leaf 33) |
| stray single letter | 4 | 1 (leaf 321) |
| odd number of double quotes | 3 | 1 (leaf 249); leaves 351 and 358 print no closing quote |
| odd parentheses | 0 | 0 |
| false paragraph breaks | title page, headings, contents only | 0 |
Alignment with both engines: one real loss (leaf 321); other disagreements checked were engine errors, small capitals or printed oddities.

## Task 5: final measure (random.seed(19212), after all changes, no sweep or change afterwards)
| leaf | words | word | punct | call | note | other |
|---|---|---|---|---|---|---|
| 49 | 388 | 0 | 0 | 0 | 0 | 0 |
| 76 | 407 | 0 | 0 | 0 | 0 | 0 |
| 118 | 422 | 0 | 0 | 0 | 0 | 0 |
| 131 | 304 | 0 | 0 | 0 | 0 | 0 |
| 181 | 294 | 0 | 0 | 0 | 0 | 0 |
| 221 | 287 | 0 | 0 | 0 | 0 | 0 |
| 271 | 347 | 0 | 0 | 0 | 0 | 0 |
| 283 | 301 | 0 | 0 | 0 | 0 | 0 |
| 334 | 300 | 0 | 0 | 0 | 0 | 0 |
| 372 | 363 | 0 | 0 | 0 | 0 | 0 |
| total | 3,413 | 0 | 0 | 0 | 0 | 0 |
No slips to quote. Word counts are tokens containing a letter or digit, so approximate by a few at page edges.

### What limits this number
- Leaf 221 was changed by this pass before it was sampled (asterisk on LESSON TWENTIETH). Counting it as received gives 1 difference (other/heading), 0.29 per 1,000.
- 0 in about 3,400 words still allows roughly 0.9 per 1,000 (95% upper bound, treating words as independent).
- One reading of each page at about 1,100 px wide, by a model reader like the first one. A faint comma against a full stop, or a familiar word read for a printed one, could slip past both.
- A sample cannot rule out rare large losses like leaf 321. Alignment found no other, but it depends on at least one engine having read the lost words.
- Italics, small capitals, dash spacing and quote style were not counted.

## Unclear print (left as read)
- Leaf 365, appendix question 10, "in heaven.": the closing mark prints as two dots, perhaps a broken question mark.
- Leaf 297, "account of it,": faint comma; the sentence needs one.
- Leaf 16, "326": the last digit is damaged.
- Leaf 368, appendix 133: damaged digit.

## Printed oddities kept
"Gcd" (leaf 58), "Jospeh's" (116), "seven dolars" (283), and those in the first reader's notes.

## Still open
- The header above START (not to be edited here) says "No missing words were supplied" and describes a narrower set of corrections. Words have since been copied from engine readings (leaf 321 and the first reader's three), so it should be revised before publication.
- Some line-end compounds kept hyphenated (e.g. mind-readers, plain-mannered) were not each checked on the page.
- Sheet images that first came back as placeholders were read again in small batches; only reads that displayed are relied on.
