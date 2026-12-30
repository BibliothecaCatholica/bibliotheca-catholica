# Catena Aurea, Vol. III Part I (St. Luke): correction notes

## Printing
Catena Aurea. Commentary on the Four Gospels, collected out of the Works of the Fathers by S. Thomas Aquinas. Vol. III. Part I. St. Luke. Oxford, John Henry Parker; J. G. F. and J. Rivington, London. MDCCCXLIII.

## Corrections by kind (ledger-reader.csv, 777 rows; a row is one edit, not one word)
- margin-note-removed: 510
- words-fixed: 104
- restored-from-page: 33
- footnote-call: 29
- false-break-joined: 22
- paragraph-break: 15
- running-head-removed: 13
- text-from-engine: 12
- duplicate-removed: 8
- note-moved: 7
- punct-from-page: 6
- note-reordered: 5
- engines-agree: 5
- script-hyphen-join-not-page-checked: 5
- greek-fixed: 3

Kind labels are approximate for early batches: some margin-note-removed and restored-from-page rows record surrounding context, and rows labelled words-fixed or punct-from-page were judged on page crops. Five hyphen joins are engines-agree (Tesseract shows the line-end hyphen); five are script-hyphen-join-not-page-checked.

## First tasks
- (a) 102 possible-margin-word passages in review.csv: 99 changed (margin words removed), 3 kept as body text. 2 engine-only leaves (8 printer's imprint, 10 invented text on a blank page): neither restored.
- (b) 60 sampled margin-word removals (random.seed(60)): 0 wrong. In 4 of the crops the margin word itself was out of frame; the body lines were complete. Alignment with Tesseract separately found wrongly removed author names and words, restored (restored-from-page).
- (c) 11 Tesseract leaves: 10 corrected; leaf 24 is blank show-through. Not all collated mark by mark.
- (d) Margin words removed leaf by leaf from alignment and reference-shape searches. The reference-shape script last found only "&c."; later word comparison still turned up glued margin fragments (Meta-, Anti-, septi-, De As-), since fixed.
- (e) Leaf lengths compared. Passages the second engine dropped were restored (leaves 22, 53, 153, 172, 176, 238, 315, 327, 383); duplicated passages removed (54, 90, 135, 143, 158, 259, 334, 398).

## Opening and end
No stamps, advertisements or bookplates were found in the text. Printer's imprint (leaf 8) left out. Errata leaf kept. Nothing removed at the end. Advertisement and Preface (leaves 8-24) were NOT collated page by page.

## Footnotes
20 note paragraphs, 22 notes, 20 calls. Without a visible call: note h (leaf 124) and the diplois note (leaf 311). Two-column notes had been interleaved on leaves 121, 177 and 256 and are now in order. Leaf 32 carries note b; no note a before it was found (unresolved). Numbered Latin/Greek glosses printed in the margin (e.g. leaves 38, 360) are left out and their calls removed.

## Final measure (random.seed(1843), one body leaf from each tenth of leaves 25-402)
Collated by eye on the page, then token-compared with Tesseract.

| leaf | words | word | punct | call | note | other |
|---|---|---|---|---|---|---|
| 50 | 419 | 0 | 0 | 0 | 0 | 1 (false paragraph break before "CHRYS. But since") |
| 76 | 357 | 0 | 0 | 0 | 0 | 0 |
| 112 | 390 | 0 | 0 | 0 | 0 | 0 |
| 172 | 397 | 0 | 0 | 0 | 0 | 0 |
| 193 | 440 | 0 | 0 | 0 | 0 | 0 |
| 232 | 362 | 0 | 0 | 0 | 0 | 0 |
| 257 | 364 | 0 | 0 | 0 | 0 | 0 |
| 307 | 319 | 0 | 0 | 0 | 0 | 0 |
| 329 | 428 | 0 | 0 | 0 | 0 | 0 |
| 382 | 413 | 0 | 0 | 0 | 0 | 0 |

1 slip in 3,889 words = 0.26 per 1,000. While collating leaf 257, the note carried there from leaf 256 was seen to be garbled (columns interleaved). Counting it gives 0.51 per 1,000. No sampled page prints a footnote, so note and call accuracy is not measured by this sample.

After the measure (no script sweep): fixed the slip and the leaf 256 note; checked note paragraphs against pages and fixed leaves 121, 177 and 32 (Hebrew and Greek the engine had romanised).

## Printed oddities kept
"the the", "prophetic and and", "heavens and and", "that that", "another another", "from the the N. T. versions", "AMRROSE;" (leaf 330).

## Unconfirmed Greek
Preface Greek (leaves 8-24), and other Greek in the body not named here: only ψιλὸς ἄνθρωπος, ἀμπελῶνα, δουλεία, διπλοῖς, στολὴ ἱερατικὴ, ἀναβάσεις were checked on the page.

## Still wrong or at risk
- The second engine swaps in plausible words (highly for rightly, charged for amazed, man for Adam, seem for deem, behaved for behoved). Those found by comparison with Tesseract were fixed; the comparison was filtered (short equal-length or word-level differences), so some surely remain. Punctuation differences between engines were not judged book-wide.
- False paragraph breaks and missed paragraph breaks probably remain.
- Margin references still woven in: none in the sample. Estimate 10-30 across the book; this is a judgement, and 10 clean pages only bound it loosely.
