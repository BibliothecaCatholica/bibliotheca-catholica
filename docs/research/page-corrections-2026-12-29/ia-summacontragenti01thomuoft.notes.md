# Page-check notes: Summa Contra Gentiles, First Book (summacontragenti01thomuoft)

Files here: corrected-text.txt, ledger.csv (765 rows), rt-after.json.
Header lines and START/END lines are byte-identical to the source.

## Needs a decision
1. The title page (leaf 9) reads 1924. The file header says "First published 1929" and names a 1929 printing. The header was not altered.
2. All footnote blocks were re-typed by me from the page images (about 200 one-line blocks, including two Greek words on leaf 174) and replaced the OCR's garbled and duplicated blocks. This goes beyond single corrections. The blocks were not independently re-proofed, apart from those on the sampled leaves.
3. The contents list (101 entries) was rebuilt by script from the OCR titles, with page numbers and titles corrected from the images.

## Title page and verso
Leaf 9: THE SUMMA CONTRA GENTILES / OF / SAINT THOMAS AQUINAS / LITERALLY TRANSLATED BY THE ENGLISH / DOMINICAN FATHERS / FROM THE LATEST LEONINE EDITION / FIRST BOOK / LONDON / BURNS OATES & WASHBOURNE LTD. / 28 ORCHARD STREET W. 1  8-10 PATERNOSTER ROW E.C.4 / AND . AT . MANCHESTER . BIRMINGHAM . AND . GLASGOW / 1924

Leaf 10: NIHIL OBSTAT: R.P.F. Vincentius McNabb, O.P., S.T.M.; R.P.F. Lucas Walker, O.P., S.T.L.
IMPRIMATUR: R.P.F. Beda Jarrett, O.P., S.T.L., M.A., Prior Provincialis Angliae. Die 13 Novembris, 1923. Festo S. Thomae Aquinatis, Patroni Scholarum.
NIHIL OBSTAT: G. H. Joyce, S.J., Censor Deputatus. IMPRIMATUR: Edm. Can. Surmont, Vicarius Generalis. Westmonasterii, Die 15 Februarii, 1923.
Made and Printed in Great Britain.
No copyright statement was seen on the title page or its back.

## Tallies
486 places: 267 changed, 219 unchanged, 0 recorded as unclear. This count is mechanical (does the flagged span differ from the source text), not a judgement logged record by record.
Ledger by kind: footnote 425, front-matter 103, word 93, stamp-removed 51, heading 37, punctuation 27, other 16, running-head 8, split-word 4, missing-line 1. "other" is mostly paragraph breaks.
Page-edge report: footnote lines or noise only.

## Contents and headings
Contents I-CII complete (LI and LII combined, as printed). Body has all 101 headings CHAPTER I to CHAPTERS LI and LII to CII, in order, with title lines. CHAPTER XX was missing and was added.

## Step G samples
Sample 1 (random.seed(1924), before the last sweeps):
leaf / words / word / punct / other
26/355/0/0/5  48/372/0/0/0  61/365/0/0/0  98/339/1/0/0  114/332/0/0/0
130/296/1/0/1  162/306/0/0/0  166/329/0/0/0  193/378/0/0/0  212/322/0/0/0
Total 3394 words: 2 word, 0 punctuation, 6 other = 8 differences, 23.6 per 10,000.
Slips: leaf 26 four false or missing paragraph breaks around "And this", "Again it", "For some", "Accordingly", plus one missing before "Yet another" (5); leaf 98 "Which is God" for "which"; leaf 130 "Where we find" for "where", and a false break before "Therefore in order".
These led to book-wide sweeps of paragraph breaks and stray capitals, so 10 fresh leaves were drawn.

Sample 2 (same generator, excluding sample 1; no sweep afterwards):
32/328/0/0/0  53/298/0/0/1  73/373/0/0/0  84/310/0/0/0  112/350/0/0/0
128/313/0/0/0  157/361/0/0/0  187/333/0/0/0  208/369/0/0/0  223/321/0/0/0
Total 3356 words: 0 word, 0 punctuation, 1 other = 3.0 per 10,000.
Slip: leaf 53, missing paragraph break before "Again. That which of itself" (fixed).

Limits: the collation was by eye against the whole page image, aided by a comparison with Tesseract, and done by the same checker who made the edits. It is not independent. Italics and dash or ellipsis spacing were not counted. Word counts are Tesseract's and include footnotes.

## read_trust.py
Disagreements per 10,000 words: 129.6 after (146.6 before). Word against word: 18.9.

## Left uncertain or as printed
- leaf 117 and leaf 174: Greek typed from the image; accents should be checked.
- leaf 221: first footnote is printed "4 Ethic. i. 20; 9, vii. 3." with no note number.
- leaf 72: "I am who am" and "He who is" are printed in small capitals; left in ordinary letters.
- Paragraph breaks outside the sampled pages may still be wrong here and there, especially at page tops.

## Missing / fitness
No missing passage found that could not be supplied. The copy has heavy pencil and ink marking, which caused stray marks in the OCR. Nothing seen makes the printing itself unfit; the 1924/1929 mismatch should be settled before publishing.
