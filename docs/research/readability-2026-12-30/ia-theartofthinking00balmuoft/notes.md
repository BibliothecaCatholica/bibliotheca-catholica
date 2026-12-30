# theartofthinking00balmuoft: readability clean-up

## The printing (title page)
THE ART OF THINKING WELL. By Rev. James Balmes, author of "Letters to a Sceptic," etc. Translated from the Spanish by Rev. William M'Donald, D.D. Preceded by a Life of the Author. Dublin: M. H. Gill & Son, 50 Upper Sackville-St., 1882.

## Sample (task 6)
random.seed(1882), one random.choice from each tenth of body leaves 77-377 (the work proper, printed pp.75-375; Life, contents and Notes not included). Whole pages were read against the text, then punctuation and words were cross-checked by script against both engines before anything was fixed. The collation was done by the same worker who made the corrections, so it is not an independent check.

| Leaf | Page | Words | Word | Punct | Call | Note text | Other | Slips |
|---|---|---|---|---|---|---|---|---|
| 91 | 89 | 235 | 2 | 0 | 0 | 0 | 0 | "melaphysical" (print: metaphysical); "vice versa" (print: vicê versa) |
| 131 | 129 | 280 | 0 | 0 | 0 | 0 | 0 | |
| 166 | 164 | 256 | 0 | 0 | 0 | 0 | 0 | |
| 188 | 186 | 265 | 0 | 0 | 0 | 0 | 0 | |
| 221 | 219 | 217 | 0 | 0 | 0 | 0 | 0 | |
| 228 | 226 | 253 | 0 | 0 | 0 | 0 | 0 | |
| 277 | 275 | 244 | 0 | 0 | 0 | 0 | 0 | |
| 300 | 298 | 258 | 0 | 0 | 0 | 0 | 0 | |
| 320 | 318 | 276 | 0 | 0 | 0 | 0 | 0 | |
| 364 | 362 | 260 | 0 | 0 | 0 | 0 | 0 | |
| Total | | 2544 | 2 | 0 | 0 | 0 | 0 | |

Rate before fixing: 0.79 differences per 1,000 words. Both slips were then fixed. No sweep was run afterwards, so other places where the print has "vicê" were not checked.
The sample does not measure the Life (leaves 11-74) or the Notes (379-391).

## Ledgers
- ledger-reader.csv (leaf,old,new,kind): 1,144 rows. punct 802, word 163, text-from-engine 53, paragraph 53, numeral 46, delete 10, front-matter-removed 4, symbol 4, sample-fix 2, footnote 2, case 2, footnote-call 1, duplicate 1, stray-mark 1. (Rows are edits, not distinct errors. About 190 rows from bulk passes have no leaf.)
- ledger-diff.csv (leaf,old,new): every difference between before-reader.txt and the final text, with a leaf assigned by script (leaf is approximate at page boundaries).

## Removed
Opening: stamp "REDEEMER LIBRARY. WINDSOR"; printer's imprint "PRINTED BY M. H. GILL AND SON ..."; duplicate "Life of Rev. James Balmes" half-title; duplicate half-title before Chapter I. Translator's preface and contents kept and corrected against leaves 7-10. End: no advertisements in the text; the library slip on leaf 391 is not in the text.

## Added
- NOTES section (leaves 379-391, about 5,800 words), which was NOT in the hosted text. Copied by script from the second engine, then single corrections from the page. It breaks off at "originated by two motives:" because a library slip covers the rest of leaf 391.
- Three section headings missing from the body (leaves 90, 207, 260), by script from the engine.
- Letter signatures and other short items missing from the body (see ledger).

## Footnotes and calls
- One true footnote (*, leaf 55): 1 call, 1 note paragraph.
- Endnote calls are printed as "(n.)" in the text and are kept as printed, not converted to [n]. Calls 1-19 are present in order. Notes 1-15 exist. Calls 16-19 have no note: the scan ends at printed p.389, inside note 15. No note lacks a call.

## Printed oddities kept
Second "§ II.-Dangers of analysis" (should be III); duplicate "§ VIII"; "foregoin"; "for ever in their month?"; contents page number 208 for ch. XVI after 209 for ch. XV; no page number for ch. III in contents; "XII." and "XIV." without § in contents; "Unversitè"; "Rescuscitated" (leaf 386); "JAMES BALMES. without a closing quote (leaf 26); rouê (leaf 121) and rouè (leaf 315).

## Unclear places
- Leaf 391 (torn page): "predicate", "singular", "word", "does not express" (the "not"), "if it be" are partly lost and read from context and the engine. The word before "bodies are heavy" (probably "All") is lost and was not supplied.
- Leaf 390: "of the two ideas, Thus" left as read.
- Ristol: one print of the name is broken ("RISTOI"); read as Ristol.
- No Greek type seen.

## Still wrong or for the caller
- The header above START is unchanged, as instructed, but is now out of date ("No missing words were supplied", paragraph and hand-correction counts).
- Notes (16)-(19) and the end of note 15 are not available from this scan.
- "§ N.-" heading dash spacing is not uniform.
- Residual errors are to be expected outside the sampled pages.
