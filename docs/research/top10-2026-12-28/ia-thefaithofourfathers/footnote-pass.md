# Footnote pass: The Faith of Our Fathers

Text edited in place: corrected-text.txt. Copy from before this pass: pre-footnote-pass.txt. Ledger: 202 rows appended.

## Ledger rows by kind (rows, not footnotes; one row may wrap several notes)

| kind | rows |
|---|---|
| footnote-word | 58 |
| footnote-wrapped | 48 |
| footnote-number | 40 |
| other | 31 |
| footnote-from-engine | 16 |
| note-unwrapped | 9 |

[Note:] blocks: 254 before, 306 after. 138 leaves changed:
19, 23, 26, 28, 29, 30, 32, 33, 39, 44, 46, 48, 50, 53, 54, 57, 58, 66, 67, 72, 74, 76, 78, 79, 81, 82, 83, 86, 87, 89, 91, 94, 95, 96, 107, 109, 110, 111, 116, 120, 122, 124, 127, 128, 136, 139, 143, 145, 147, 148, 151, 152, 154, 155, 158, 160, 161, 162, 163, 165, 167, 169, 172, 177, 181, 183, 184, 186, 193, 195, 198, 200, 203, 210, 213, 214, 217, 221, 223, 227, 230, 231, 240, 242, 243, 244, 246, 247, 248, 251, 255, 256, 257, 260, 261, 262, 263, 269, 270, 276, 278, 280, 281, 286, 287, 288, 290, 292, 298, 299, 301, 303, 305, 308, 310, 311, 318, 319, 326, 332, 333, 335, 337, 339, 340, 341, 342, 346, 349, 351, 352, 355, 359, 360, 361, 362, 365, 368

## Body changes beyond reference numerals

- Leaves 217-218: a body quotation ("The foundation of the colony ...") had been wrapped as a note, with its continuation glued to a later paragraph. Restored to print order; only the printed "Note" is in [Note:].
- Sentences split by inline notes or page-foot lines rejoined where the image shows no new paragraph: 96/97, 120/121, 161/162, 184/185 (stray "]" removed), 223/224, 247, 251, 311/312, 337/338.
- Leaf 368: index block unwrapped. Leaf 54: closing bracket added to note 11.
- Sample fixes (below).

Checks: header, START line and END part are identical to pre-footnote-pass.txt. A word diff with [Note:] blocks removed shows 30 numeral/mark-only hunks and 71 others; the others are bare footnote lines now inside notes, the 217-218 and 368 changes, stray marks and the sample fixes. This diff does not test paragraph breaks.

## Error-rate sample (seed 123017)

Leaves: 19, 50, 107, 145, 162, 223, 255, 292, 298, 368. Counted before fixing. Each image was read against the text, helped by a script diff against the second engine. Words are the engine's word count for the page. No sweep followed.

| leaf | words | word | punct | other | slips |
|---|---|---|---|---|---|
| 19 | 305 | 0 | 1 | 1 | 'Truth for "Truth; verse not set off from the paragraph |
| 50 | 369 | 0 | 2 | 0 | "St Irenaeus" for "St. Irenaeus"; "Rom. x. 18." for "Rom. x 18." |
| 107 | 385 | 0 | 1 | 0 | "over My, Church" |
| 145 | 327 | 0 | 0 | 1 | missing paragraph break before "Let the Popes leave Rome forever" |
| 162 | 405 | 0 | 1 | 0 | "begotten of, the Father" |
| 223 | 352 | 0 | 1 | 0 | "idol of the people He" (period missing) |
| 255 | 277 | 0 | 2 | 0 | "baptized in, the name"; "and. when Paul" (ink spots read as marks) |
| 292 | 205 | 0 | 0 | 0 | none |
| 298 | 365 | 1 | 0 | 0 | "Consequently" for "consequently" |
| 368 | 416 | 1 | 0 | 15 | "San-, 63" for "Sanhedrim, 63"; missing "INDEX", "A", "B"; 7 extra paragraph breaks (inside entries); 5 missing breaks (between entries) |
| total | 3406 | 2 | 8 | 17 | 27 differences |

Rate: **7.9 per 1,000 words** (word 0.6, punctuation 2.3, other 5.0). Earlier samples: 7.0 and 6.3.
Without the index leaf: 11 in 2990 words, 3.7 per 1,000.
Leaf 145 prints "those ot" (damaged or wrong letter). The text keeps it and it is not counted; counting it gives 8.2.

## Unclear print

- Leaves 198, 255, 261: footnote numeral broken or absent; set from the clear body reference. Leaf 248: set to 20 by sequence.
- Leaf 227: note prints "II. Tim. ii. o."; kept.
- Leaf 249: note prints 17, body reference is 21; both kept.
- Leaf 145: "those ot". Leaf 50: "Rom. x 18" has a gap and no period; "world-/wide" breaks at a line end. Leaf 138: damaged margin ("f France").

## Still open (seen, not changed: outside this pass)

- Leaf 297 body is garbled: "Such, also, is the praaio^h^the Jewish synagogues". Other "^" debris: "admissible^", "Constantinople^", "single life^", "$$^$(6 Church".
- Stray "*" in body text where the print has other punctuation or none, e.g. leaf 92 "abide*", leaf 193 "Decalogue*", "conscience* sake", "con* tained". The file holds 36 asterisks; not all were checked.
- Index: only leaf 368 was repaired. No letter headings after "B", so the other index leaves very likely have the same defects.
- Some existing note blocks sit a paragraph or more after their reference.
