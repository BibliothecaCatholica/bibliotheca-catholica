# Enchiridion readability clean-up (onchristiandoctr00augu)

Files: corrected-text.txt (result), before-reader.txt (input), ledger-reader.csv (758 entries, includes sample fixes), presample.txt (text as measured).

## Corrections by kind (ledger)
footnote-call 191; footnote-call-from-engine 58; mark-removed 99; footnote-placement 88; text-from-engine (note paragraphs) 79; heading-case 72; word 49; quote-mark 40; punctuation 23; paragraph-break 14; heading-numeral 12; lines-joined 7; split-word 6; duplicate-removed 4; greek 2; case 2; numeral 1; note wrapper removed 1; quote-spacing (one aggregate entry); sample fixes 9 entries.
Call entries count insertions; some calls were already in the input and were removed and re-inserted (88 old [n] marks).

## Footnotes
The old note fragments (unmarked lines inside paragraphs and partial [Note:] paragraphs) were removed. Every printed page's notes are now one "[Note: ...]" paragraph, 79 in all, built by script from the second engine (uocr). Hand corrections from the page images: leaves 194, 204, 212, 213, 230, 236; leaf 216 added. Numbering restarts per page. A note paragraph follows the paragraph holding that page's last call, so two note paragraphs can be adjacent.
240 calls in the text. No note lacks a call and no call lacks a note; leaf 270 prints call 1 twice.

## Opening
Duplicate title block removed ("TKEATISE" copy), "TEEATISE" -> "TREATISE" (leaves 187 and 189 engines; leaf 189 image). ARGUMENT joined into one paragraph; "LIFE, THE" -> "LIFE. THE", "CXXH." -> "CXXII.", "LORD's" -> "LORD'S". Drop capital "I" restored before "CANNOT".
Headings: 122, I-CXXII continuous, each starts its own paragraph, small-caps prefix written "CHAP. N." One (LXXVII) still shares its paragraph with its body.

## Final sample (random.seed(1873), 8 of the 51 image leaves in 195-270)
Images exist only for leaves that had flagged places, so these pages were chosen from flagged pages. Counted before fixing; words are from the second engine, footnotes included.

| leaf | words | word | punct | call | other | slips |
|---|---|---|---|---|---|---|
| 195 | 380 | 0 | 0 | 0 | 0 | |
| 198 | 448 | 0 | 0 | 0 | 0 | |
| 255 | 432 | 0 | 1 | 0 | 0 | 'sackcloth and ashes,"[1]' for 'ashes."' |
| 258 | 416 | 0 | 1 | 0 | 0 | 'formed it. Why' for 'it, Why' |
| 261 | 403 | 0 | 0 | 1 | 3 | call 1 in the CIII heading, not after 'to be saved,"'; 'never evil. But however' (heading run into body); 'saved."[1] Accordingly' (heading run into body); 'kings, subjects; [Note] noble' (note splits sentence) |
| 263 | 446 | 0 | 0 | 0 | 2 | false paragraph breaks at 'willed the latter. / But' and 'will evil; / and yet' |
| 264 | 387 | 0 | 0 | 0 | 0 | |
| 270 | 406 | 0 | 1 | 0 | 0 | 'faith and hope,"[2]' (stray quote) |
| total | 3318 | 0 | 3 | 1 | 5 | 9 slips = 2.7 per 1,000 words; without layout slips 4 = 1.2 per 1,000 |

The 9 were then fixed. No sweep afterwards, so the same classes remain elsewhere.

## Known remaining
- False paragraph breaks mid-sentence, at least 6: after "free-will" (that man destroyed), "not regenerated;" (but they were), "susceptible of pain;", "He does it of mercy;", "God does wish;", "wicked men:". Others after a full stop or semicolon were not searched.
- Heading LXXVII run into its body.
- 25 non-note paragraphs have an odd number of straight quotes (dropped or extra quote marks, or quotations running over paragraphs); not checked one by one.
- Dash spacing and straight/curly quotes are mixed; not changed.

## Unchecked (no page image)
Leaves 192, 199-201, 209, 210, 216-222, 225, 226, 229, 238, 241, 244, 249, 251, 252, 254, 257, 265, 267, 272, 274. Their notes, footnote calls (58) and mark/word fixes rest on the engine readings and context (168 ledger entries carry these leaf numbers), not on the page. The sample rate does not measure them. A few fixes there (for example "may he differently" -> "may be", "there shall he two" -> "shall be two", "He liveth. He" -> "He liveth, He") are judgement from context.

## Printed oddities kept
"Rev. ii. 2" (note, leaf 253); "that formed it, Why"; "what the apostle has mostly truly said"; "stedfast", "unmistakeably"; 'saying"?[2]' (leaf 231).

## Unclear
"Ib." in the leaf 199 note (engines read "Ib." / "ID."); "En. ii. 20" in the leaf 221 note (probably the ligature "Æn.", no image).
