# St Athanasius, On the Incarnation (scan stathanasiusonth00athauoft): readability clean-up

## Printing, as the title page (leaf 7) gives it
St. Athanasius on the Incarnation. Translated by Archibald Robertson, late Fellow of Trinity College, Oxford; Principal of Bishop Hatfield's Hall, Durham. Second edition, revised and enlarged. London: D. Nutt, 270-271 Strand. 1891.

## Files
- corrected-text.txt (header above START, START and END lines unchanged)
- ledger-reader.csv (1,069 rows; some are intermediate steps on the same spot, so rows are not a count of distinct errors; 7 rows have no leaf)
- before-reader.txt (copy of the input)

## Corrections by kind (ledger rows)
footnote-call 179; quote-spacing 162; note-fragment-removed 117; word 102; joined 88; text-from-engine 83; paragraph-break 68; mark 62; synopsis-correction 43; numeral 39; note-correction 38; doubled-piece 32; punctuation 30; greek 10; note-to-body 7; layout 4; stray-mark 3; front-matter-removed 2.

## Removed or rebuilt
- Opening: the advertisement "Uniform with the present work" (leaf 8) and the half-title "Athanasius De Incarnatione" were removed. Title block repaired from leaf 7. Contents split into entries, synopsis rebuilt one entry per paragraph, chronological table split per entry.
- End: nothing to remove; the text had no advertisements (indexes were already omitted, as the header says).
- Chapter arguments wrongly wrapped as notes were turned back into body text (leaves 54, 71, 82, 90, 112, 114, 123).

## Footnotes
The old fragments were removed and the notes rebuilt from the second engine, then corrected from the page. 173 calls, 82 "[Note: ...]" paragraphs (one per printed page with notes), each placed after the body paragraph holding that page's last call. Every note page has calls and every call has a note on its page. Repeated call numbers are kept as printed on leaves 44, 60, 67 and 90.

## Final sample (random.seed(1891), one body leaf from each tenth of leaves 33-131)
Counted before fixing. Dash spacing, quote shape and italics not counted. Words are second-engine page words, including notes.

| leaf | words | word | punct | call | note | other | slips |
|---|---|---|---|---|---|---|---|
| 33 | 214 | 1 | 0 | 0 | 0 | 0 | "WHEREAs" for "WHEREAS" |
| 42 | 278 | 0 | 1 | 0 | 0 | 0 | 'men,"leaving' for 'men, "leaving' |
| 61 | 297 | 0 | 0 | 0 | 0 | 0 | none |
| 64 | 318 | 0 | 0 | 0 | 0 | 0 | none |
| 80 | 356 | 0 | 1 | 0 | 0 | 0 | "teaching,and" for "teaching, and" |
| 89 | 290 | 0 | 0 | 0 | 0 | 0 | none |
| 96 | 284 | 0 | 1 | 0 | 0 | 0 | 'strong[2]" ye' for 'strong[2] "ye' |
| 111 | 323 | 0 | 0 | 0 | 0 | 0 | none |
| 121 | 283 | 0 | 0 | 0 | 1 | 0 | Greek accent/breathing: "Ἑλλὰς" for "Ἕλλας" |
| 128 | 291 | 0 | 0 | 0 | 0 | 0 | none |
| total | 2934 | 1 | 3 | 0 | 1 | 0 | 5 differences |

Rate: 1.7 differences per 1,000 words. All five were then fixed. No sweep was made afterwards. The collation was done by the same worker that made the corrections, from the page images, so it is not an independent check.

## Still wrong (seen by a read-only check after the sample; left unfixed)
- About 12 more quotation marks of the same class as the slips on leaves 42 and 96: a line-start quote attached to the preceding word, or with no space before the next word. Leaves 41, 63, 68 (three), 75 (two), 90, 94 (two), 98 (two). Worth a follow-up fix.
- The sample suggests other small spacing, punctuation and Greek-accent faults remain at about the rate above.

## Printed oddities kept
"Compare Orat. iii] 31."; "κατὰ τῆς εἰδώλων" and "κατὰ τοῦ πύρος" (leaf 27); unmatched closing quote in "as their due.'" (leaf 52); "ab inito" (leaf 125); "1 Cor. ii. 8." where the 1 also serves as the note number; "Word" (leaves 108/109); "take", "illumined", "deprecation", "biassed". Repeated line-start quotation marks inside long quotations are kept as printed.

## Unclear print and unconfirmed Greek
- Call [2] on leaf 113, placed after "nothing else" on a very faint mark.
- Breathings uncertain: "ἕνος" (leaf 35), "παρ' ἑαυτοῦ" (leaf 73).
- Partly broken type: "John iii. 3"; "Mc. xiii. 35".
- Greek in the body of the introduction was checked on the page. Greek in the footnotes was compared on note-region images but not zoomed word by word, so its accents and breathings are not fully confirmed (the leaf 121 slip shows this).
