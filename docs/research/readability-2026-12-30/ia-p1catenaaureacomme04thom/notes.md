# Catena Aurea, Vol. IV (St. John, Part I) - reader clean-up notes

Files: corrected-text.txt (result), ledger-reader.csv (1,438 rows), before-reader.txt (untouched).

## Printing, as the title page gives it
CATENA AUREA. COMMENTARY ON THE FOUR GOSPELS, COLLECTED OUT OF THE WORKS OF THE FATHERS BY S. THOMAS AQUINAS. VOL. IV. PART 1. ST. JOHN. OXFORD, JOHN HENRY PARKER; J. G. F. AND J. RIVINGTON, LONDON. MDCCCXLV.

The header above START (not touched) says "John Henry and James Parker", which disagrees with the title page. Its counts of hand corrections and unread words also describe an earlier text.

## Corrections by kind (ledger-reader.csv)
margin-note-removed 686; other-correction-kind-not-recorded 240 (changes made by scripts or one-off edits that did not log their method; do not treat as page-checked); author-name-capitals 132; formula-mark-removed-by-script 97; footnote-text-from-engine-with-single-corrections 49; footnote-call 43; paragraph-join-by-script 36; margin-call-removed-by-script 31; word-correction 29; author-name-restored 24; engine-repeat-removed 16; page-checked-final-sample 12; engine-word-swap 8; ocr-correction 6; ligature 6; ocr-correction-leaf220 6; word-rejoined 5; paragraph-break 3; text-from-engine-dropped-line 2; footnote-note-rebuilt 2; title-page-line-restored 1; front-matter-removed 1; invented-text-removed 1; running-head-removed 1; word-rejoined-after-final-sample 1.

Kinds were matched to ledger rows by script from a before/after diff, so one row can cover several changes (19 or more dropped lines were restored, though only 2 rows carry that kind). Counts by kind are approximate.

Words: 152,355 before, 149,487 after (split on whitespace).

## Opening and end
Removed: library stamp on leaf 8. Restored: the date line "Oxford, May 6, 1841.", the heading of the work, and title-page lines. The text opens with a "Catena Aurea." line, the title page, and the Advertisement; there is no separate Preface in this scan. The end of the text was checked and is clean.

## Footnotes
75 "[Note: ...]" paragraphs holding 89 lettered notes, plus 1 unlettered continuation (leaf 158, continuing note a of 157). 89 calls in the body. Every call has a note after it by letter; the only note without a call is the unlettered continuation. This was a letter-matching check by script, not a page-by-page check of placement. 16 places have a stray space between a call and the following punctuation ("[b] ,"), not tidied.

## Dropped body lines (important)
The rebuild script's margin removal had deleted whole body lines, often the first line beside a margin reference. Restored and checked on the page: leaves 22, 46, 130, 134, 150, 158 (2), 188, 226, 230, 268, 312, 322 (3), 354, 356, 369, 370. A second detection pass (losses of 2 or more words) found no more. Shorter losses can remain: the final sample found a lost author name on leaf 300.

## Final sample (random.seed(1845), one leaf per tenth of the body; whole pages read)
Counted before fixing. No footnote calls or footnotes fall on these pages.

| Leaf | Words | Word | Punct | Call | Note | Other | Slips |
|---|---|---|---|---|---|---|---|
| 14 | 417 | 0 | 0 | 0 | 0 | 0 | |
| 81 | 408 | 0 | 0 | 0 | 0 | 0 | |
| 107 | 418 | 0 | 1 | 0 | 0 | 1 | "January ." ; "Aug." for AUG. |
| 142 | 298 | 0 | 0 | 0 | 0 | 1 | "GLoss." for GLOSS. |
| 167 | 409 | 0 | 0 | 0 | 0 | 0 | |
| 203 | 371 | 0 | 1 | 0 | 0 | 0 | "HILARY. For: the person" |
| 232 | 448 | 1 | 0 | 0 | 0 | 0 | "con-venticles" |
| 300 | 419 | 2 | 0 | 0 | 0 | 0 | "ORIGEN." missing; "When even" for "Whenever" |
| 322 | 457 | 0 | 0 | 0 | 0 | 1 | false paragraph break before "ORIGEN." |
| 341 | 426 | 0 | 1 | 0 | 0 | 4 | "above,." ; false breaks before "Whosoever", "CHRYS.", "They say", "What sayest" |
| Total | 4,071 | 3 | 3 | 0 | 0 | 7 | 13 differences |

Rate: 3.2 differences per 1,000 words (word errors 0.7, punctuation 0.7, other 1.7). All 13 were then fixed. No sweep followed, so the same faults remain elsewhere. One further fix after the sample: "Only-Be gotten" on leaf 42.

## Printed oddities kept
"movers of seditions" (leaf 361). Unbalanced double quotes in a few footnotes, left as read.

## Unclear places and Greek
Greek in the footnotes on leaves 17, 21, 26, 27, 41, 52, 60, 110, 173, 227, 258, 291, 298 and 314 was taken from the engine reading with corrections from page crops. It is not confirmed letter by letter; treat all Greek as unconfirmed. Some footnote letters rest on earlier image views and were not re-checked.

Margin notes are left out, including a few substantive ones with their own number calls (leaf 142: "The nearest passage is one of S. Cyril. (Nic.)").

## Still wrong or not done
- 28 places read "Aug." followed by a capital where the page very probably prints AUG., and 1 "GLoss" remains.
- False paragraph breaks probably remain (5 in the sample's 10 pages, on leaves 322 and 341). About 50 indented-line candidates for missing breaks were listed; only a few viewed.
- Real-word differences: about 800 raw pairs were listed by script. 110 judged plausible and 33 others were viewed; most of the rest looked like Tesseract garbage and were NOT viewed. 197 short inserted/deleted places were viewed. 126 near-misses against non-dictionary Tesseract words were mostly not viewed. The brief asked for every real-word pair; that is not met.
- work2/review.csv (199 rows): handled mostly by script; not re-verified row by row.
- Task (e) (leaves with fewer than 30 Tesseract words or very different lengths): not specifically done.
- 16 "[x] ," spacing faults.
