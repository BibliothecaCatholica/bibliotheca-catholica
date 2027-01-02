# St Athanasius, On the Incarnation: second reader's check

Text corrected in place: corrected-text.txt (copy of the input: before-second-reader.txt). Changes: ledger-second.csv (26 rows). Header, START and END lines unchanged.

## 1. Full read of 20 leaves (random.seed(318), two per tenth of leaves 33-131)
Errors the first reader left (before fixing):

| leaf | errors | what |
|---|---|---|
| 40 | 1 | 'says:"The' (space) |
| 56 | 1 | "papel" for "panel" (a pencil stroke crosses the n) |
| 68 | 3 | three line-start quotes attached to the preceding word |
| 75 | 2 | stray quote after "and"; space inside 'disobedience ")' |
| 84 | 1 | stray quote before "2." |
| 119 | 1 | "plausibility" modernised; the page prints "plausiblity" |
| 33, 48, 51, 54, 71, 77, 88, 92, 93, 107, 108, 121, 122, 129 | 0 | |

9 errors in about 6,130 words: 1.5 per 1,000 (2 words, 7 quote marks or spacing).

## 2. Footnotes
82 note paragraphs compared with the foot of their page; calls checked on the page. No note missing or out of order; no call found misplaced. Repeated call numbers are as printed.
Fixed: leaf 35 σώμα -> σῶμα (second occurrence; the first, σώματος, is right); leaf 52 closing mark of "as their due.’ (printed single); leaf 73 ἐνδόξον -> ἔνδοξον; leaf 123 "daemoniorum" -> "dæmoniorum" with four dots.
Greek not fully confirmed: breathing on ἕνος (leaf 35) and ἑαυτοῦ (leaf 73); diaeresis and accent in ὑπεραΰλως (leaf 90). Small Greek type is at the limit of the scan generally. Greek in the introduction's body text was not re-checked by me.
Call [2] on leaf 113 rests on a very faint mark after "nothing else"; note 2 exists, so it stays.

## 3. Opening and end
Title block matches leaf 7. Removed advertisement (leaf 8) confirmed as not part of the work; the other long passages absent from before-reader.txt are garbled synopsis, Greek and note fragments that are present in rebuilt form. Added the "A.D." column head of the chronological table (leaf 32). Chapters I-LVII are all present, in order, each on its own paragraph. Synopsis page numbers agree with the second engine. Contents and synopsis wording were checked by eye and alignment only, not strictly collated. End: the work closes at "Amen." (leaf 131); indexes omitted as the header says.

## 4. Script sweeps (final state)
Space inside quotes 0; quote glued to a word 0; missing space after comma or stop 0; mixed case in capitals 0; stray symbols 0; digits glued to words 1 ("67E", printed); repeated phrases 4 (all printed: "1 1 Cor." twice, "in it it", "there is is"). Fixed from the sweeps: quote spacing or stray quotes on leaves 41, 63, 79, 90, 94, 98, 101 (also "pro-\" phet" joined on 98). Paragraphs with an odd count of double quotes remain because the printing repeats a quote at each line of a quotation and those are kept where the first reader kept them. Apparent false breaks are synopsis entries and a displayed Greek line, as printed. Alignment with Tesseract: apart from "papel", the differences judged were engine misreadings.

## 5. Final sample (random.seed(3181), one body leaf per tenth, excluding the 20)
Counted before fixing. Dash spacing, quote shape, italics, small capitals not counted.

| leaf | words | word | punct | call | note | other | slips |
|---|---|---|---|---|---|---|---|
| 38 | 343 | 0 | 0 | 0 | 0 | 0 | none |
| 42 | 289 | 0 | 0 | 0 | 0 | 0 | none |
| 55 | 360 | 0 | 0 | 0 | 0 | 0 | none |
| 67 | 386 | 0 | 0 | 0 | 0 | 0 | none |
| 74 | 317 | 0 | 0 | 0 | 0 | 0 | none |
| 86 | 331 | 0 | 0 | 0 | 0 | 0 | none |
| 99 | 283 | 0 | 0 | 0 | 0 | 0 | none |
| 110 | 281 | 0 | 0 | 0 | 0 | 0 | none |
| 120 | 305 | 0 | 0 | 0 | 0 | 0 | none |
| 131 | 55 | 0 | 0 | 0 | 0 | 0 | none |
| total | 2950 | 0 | 0 | 0 | 0 | 0 | |

Rate observed: 0 per 1,000 words.

What limits it:
- This does not show the text is free of errors. With none seen in about 2,950 words, the 95% upper bound is about 1 per 1,000.
- Not blind: the same reader made this check's corrections, and had already seen several of these pages in the footnote audit.
- Pages were read whole at about 1260x2000 pixels; a faint comma or stop, or a Greek accent, could be missed. Word counts are engine counts including notes.
- The frame is leaves 33-131. The preface, introduction and synopsis (leaves 9-32) were not sampled or read word by word by me.

## Still wrong or unclear
- No known uncorrected errors.
- Leaf 129: two line-start quotes print as single marks (broken type?), kept as double; no stop after "outer darkness", as printed.
- Printed oddities listed by the first reader are kept.


## Greek word check for the new edition (January 2, 2027)
The 17 Greek forms the read gate did not know were each viewed on a line strip of the page image at full resolution (leaves 10, 21, 24, 27, 33, 35, 40, 48, 52, 65, 90, 103, 114, 121, 125, 128). Sixteen stand as read. One was wrong and is corrected in the new edition: leaf 48, note 1, "ἄντιψυχον" to "ἀντίψυχον" (the accent stands on the iota). The record lists the forms under foreignWords.
