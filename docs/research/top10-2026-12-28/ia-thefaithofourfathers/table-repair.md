# Table repair and measure (2026-12-30)

Text: work/corrected-text.txt. Before this pass: work/pre-table-repair.txt. Ledger rows appended to work/ledger.csv.
Header, START and END lines are unchanged.

## Set in from the engines (all from Unlimited-OCR-2 readings in /tmp/fofrr/uocr, copied by script)
| leaf | what | single corrections after copying |
|---|---|---|
| 59 | rows 1-3, notes 9-14 | "Christians communions" -> "Christian communions"; note numeral Acts xv. 12 -> 13 |
| 60 | rows 4-6, notes 15-20; end of row 3 | "supererogatioa" -> "supererogation" (the print itself looks like "a": damaged letter); missing spaces at joined cell paragraphs; note Acts xiii. 20 -> 16 |
| 61 | rows 7-9, notes 21-25 | "committeh" -> "committeth" (2); spaces at joins; "re-marry" (line-end hyphen) -> "remarry"; notes John xx. 25 -> 22, Mark x. 26 -> 25, II. Cor. v. 28 -> 23 |
| 62 | row 10, notes 26-27; end of row 9 | "29" -> "26" after "his wife."; note 8 -> 26. Prose below the table kept |
| 64 | SET: 20 rows and a header line, between pages 63 and 65 | "Celerius" -> "Celarius"; "Gillet" -> "Gillett"; leader dots dropped. All years and names checked against the turned image: no shifted columns |
| 328 | homicide list and convictions table | ditto marks added after 31 and 4; all figures (19, 31, 4; 9/5, 27/10, 3/0) agree with the image |

Table layout: one "Apostolic Church:", "Catholic Church:", "Protestant Churches:" paragraph per printed row; a cell's own paragraphs are run together; a row that crosses a page stands on the page where it begins.

## Lines the first pass typed from images (leaves 166, 369, 370, 371, 373)
166 footnotes 26-28; 369/370 "inculcation of divine precepts ... sanctification, 16;"; 370 "Death does not dissever love among friends, 131."; 371 "Decrees in doctrinal matters irrevocable, 61."; 373 "Catholics — accusation answered, 297;". All replaced by script from the engine. All came out identical to what was there. Leaves 372 and 374 held only single-word fixes.

## Footnote numerals
Every [Note:] block outside the table leaves was compared with the foot of its page. 256 corrections (ledger kind footnote-number), nearly all reference numbers; about a dozen are roman, chapter or verse numerals inside a reference. Numerals only; wording was not touched, apart from junk that sat where a numeral belonged.

Left unclear (no legible numeral): 198 "Sess. xxv." (probably 1), 248 "Apoc. xxi. 27." (probably 20), 255 "Acts viii. 14-17." (probably 1).
Printed as read, though out of sequence: 249 "17 Rom. xi. 33, 34."

## Error sample (random.seed(20261230); counted before fixing)
| leaf | words | word | punct | other | slips (text -> page) |
|---|---|---|---|---|---|
| 26 | 274 | 0 | 0 | 3 | footnote numerals "*" "*" "*" -> 1, 2, 3 |
| 73 | 383 | 1 | 0 | 0 | "Minis-cers? ‘They" -> "Ministers? They" (word runs on to leaf 74) |
| 100 | 350 | 0 | 1 | 1 | "Gospel Thomas" -> "Gospel." + new paragraph |
| 130 | 380 | 0 | 0 | 0 | |
| 186 | 77 | 0 | 0 | 1 | "•*Rom." -> "64 Rom." |
| 203 | 362 | 0 | 0 | 2 | footnote '"Ibid.' -> "10 Ibid."; '"Confessions' -> "12 Confessions" |
| 233 | 378 | 1 | 0 | 0 | "Llorentc," -> "Llorente," |
| 277 | 373 | 0 | 1 | 2 | "battle* We" -> "battle. 6" + new paragraph |
| 319 | 388 | 0 | 1 | 3 | "secret," -> "secret."; footnotes '"Matt.' '"John' -> 28, 29; false paragraph break at head of page (footnote line in mid-sentence) |
| 362 | 360 | 1 | 0 | 3 | "■Mark" -> "5 Mark"; "n," -> "11,"; "*Lukcxvi." -> "6 Luke xvi." |
| total | 3325 | 3 | 3 | 15 | 21 differences = 6.3 per 1,000 words (words 0.9, punct 0.9, other 4.5) |

Words are Tesseract counts (approximate). All slips were then fixed. No sweep followed.
12 of the 21 are numerals on footnote lines that stand OUTSIDE [Note:] blocks, which task 5 did not cover.

## Verification
Word diff against pre-table-repair.txt, with the table areas and [Note:] blocks removed, shows only the leaf 328 tables and the sample fixes (including the footnote line moved on leaf 319).

## Still unfit or open
- Footnote lines outside [Note:] blocks: at least 25 such paragraphs, most with wrong numerals (bullets, quotes, asterisks). The largest error class left.
- Footnote entries seen on the page but absent from the text: John v. 39 (leaf 89), Luke xxii. 31, 32 (128), Gen. xxviii. (152), "Luke i." / "Ibid." 48-49 (177), Apoc. xxi. / III. Kings vi. (193), Rom. vi. 9 (270), Mal. i. 10, 11 (278; a fragment "[Note: 1. 10,]" stands for it), Gen. xiv. 18 (281). Not a complete search.
- Wording slips seen in notes, not changed: "Gad." for Gal. (29), "Acti" (50), "Hcb." (83), "Cone." (124), "Dc sac ordinal," (167), "Socrates*" (116), "Tobii!C8d§Ie" for "Tobias xii. 12." (151), "Golden Legend/*" (181), "j/att." for Matt. (200), "Sec" for See (240, 244), "Tbid" (95), stray " ^" (94).
- One block of the index (V entries) is wrongly wrapped as "[Note: VALIDITY OF THE POPE'S TITLE ...]".
- Unclear print: leaf 60 "[confirmed" (stray bracket-like mark, kept); "Henry VIII." in the leaf 64 table (first leader dot may or may not be the period).
- Leaf 137's damaged margin stays as it was.
- Catalogue imprint is wrong (see notes.md).
