# theartofthinking00balmuoft: independent second check

Text: corrected-text.txt (about 105,000 words). State before this check: before-second-reader.txt.
Edits: ledger-second.csv (128 rows). The header above START and the START/END lines are unchanged.

## 1. Full read of 20 pages (measures the first reader)
Selection, random.seed(18821): Life 28, 35, 56, 60; body 92, 106, 140, 151, 154, 170, 198, 213, 236, 246, 280, 290, 314, 340, 350, 369.

| Leaf | Errors left by the first reader |
|---|---|
| 106 | 1 (false paragraph break inside the heading "§ V.-Real sensations ... Explanation of this phenomenon.") |
| 246 | 1 (paragraph break missing before "Thus far did Eugene arrive") |
| the other 18 | 0 (ellipsis spacing on 213 not counted; "(18 )" on 236 kept as (18)) |

2 errors in about 5,200 words, about 0.4 per 1,000. No word, punctuation, call or note error on these pages.
The whole-book passes below found more than this sample suggests, mostly paragraphing.

## 2. Footnotes and end notes
- All 19 calls (1.)-(19.) stand where printed: leaves 82, 86, 89, 99, 108, 119, 128, 139, 143, 149, 159, 171, 183, 201, 209, 221, 230, 236, 267.
- The one footnote (leaf 55, *) and its note paragraph are correct.
- NOTES, leaves 379-391, read on every page against the images. Fixed: "prescinding" (384), "has heen proved" as printed (386), "tota hæc Campania" ligature (390), punctuation on 387, and the torn end.
- Calls 16-19 have no notes: the scan ends inside note 15.
- No Greek.

### Leaf 391 (torn)
The text now ends at "1. its not being accompanied [...]". "because it does [...] express whether": the "not" is under the tear. "[...] bodies are heavy": the word (probably "All") is lost and not supplied.
Partly visible, and completed by the first reader from context or the engine: "predicate" (page shows "p...licate"), "singular" ("singu..."), "word" ("w..."), "if it be" ("if i.. b. in"), "some.", "negation,", "it is necessary".
After "accompanied", the upper halves of "by an universal or particular" and side fragments ("articular / and not / absolute ...") are visible but not included.

## 3. Opening and end
- Title block, translator's preface (leaf 5) and contents (leaves 7-10) match the print. Added the printed heading "CONTENTS.".
- Removed matter longer than a line: the printer's imprint only (leaf 4), besides the library stamp and duplicate half-titles. Nothing of the work found missing by that comparison. Library slip on 391 not in the text.
- Removed 3 DUPLICATED headings the first reader had appended to the preceding paragraph (leaves 90, 207, 260). Their notes call these "missing headings"; they were not missing.

## 4. Script sweeps over the whole text
After fixes: space inside quotes 0; no space outside quotes 0; missing space after stop 0; mixed capitals 0; digits glued to words 0; odd characters 1 ("= 5,040", printed); doubled words 3 and repeated phrases 2 (all printed); space before punctuation 13 (all printed ". . ." or "M--,"); paragraphs with an odd number of double quotes 28 (multi-paragraph quotations and letters; leaf 26 is printed unclosed); false breaks by this test 0; paragraphs without end punctuation 59 (title, headings, contents, letter closings).
Found by sweeps or the Tesseract alignment and fixed: quote spacing (leaf 45; 169 has two opening quotes in print); a doubled dash (146); ligatures and misreadings (encyclopædia(s), manœuvres, Cæsar, Manichæans); printed spellings the first reader or OCR had normalised ("analagous", "priviledged", "interpretating", "Caunæ"); and others in the ledger.
Paragraphing: 42 breaks added (plus 1 added with a punctuation fix) and 17 false breaks removed. All were checked on the page image.

## (b) The first reader's bulk changes
- 80 random punctuation changes (seed 18823): 1 wrong found (leaf 96 "take up" made "take-up"; reverted). Most were judged on image crops; some pure spacing and quote-spacing items (e.g. leaves 68, 71, 250) were not individually viewed. Not more than 4 wrong, so the rest were not all viewed.
- Word changes where Tesseract supports neither reading (82) or the old one (72 by script, overlap possible): checked on the page (contents numerals on the contents pages). 1 wrong: leaf 58 "privileged" (print "priviledged").
- The 3 added headings (above) were also wrong.

## (c) Accented forms
Checked on the page: "à la dernière" (52) and "Unversitè Catholique" (51); "vice versa" plain on 177; "vicê versa" (91); "vice versá" (355, fixed); "rouê" (121) and "rouè" (315); "resumè" (375). "Linnaeus" (170) is printed without a ligature.

## 5. Final sample
random.seed(18822), one leaf from each tenth (Life 2 parts, body 8), task 1 leaves excluded. Counted before fixing.

| Leaf | Words | Word | Punct | Call | Note | Other | Slips |
|---|---|---|---|---|---|---|---|
| 24 | 484 | 0 | 1 | 0 | 0 | 1 | closing quote not in print after "Vich, 26th July, 1836."; no paragraph break before that dateline |
| 50 | 280 | 0 | 0 | 0 | 0 | 0 | |
| 100 | 236 | 0 | 1 | 0 | 0 | 0 | "nonexistence" for "non-existence" (line-end hyphen, arguable; counted) |
| 149 | 246 | 0 | 0 | 0 | 0 | 0 | |
| 182 | 266 | 0 | 0 | 0 | 0 | 0 | |
| 214 | 248 | 0 | 0 | 0 | 0 | 0 | |
| 258 | 272 | 0 | 0 | 0 | 0 | 0 | |
| 273 | 248 | 0 | 1 | 0 | 0 | 0 | '... Why? . . ."' for '... Why?" . . .' |
| 316 | 280 | 0 | 0 | 0 | 0 | 0 | |
| 351 | 276 | 0 | 0 | 0 | 0 | 0 | |
| Total | 2836 | 0 | 3 | 0 | 0 | 1 | |

4 differences, 1.41 per 1,000 words before fixing. All four fixed.

Limits:
- The same reader who made the second-round fixes did this collation.
- Pages were read at reduced display size; small marks can be missed, so treat the rate as a lower bound.
- The text had already had this check's sweeps and fixes.
- "After everything" was not strictly met: three small changes came after the collation (leaf 355 accent, leaf 45 quote spacing, leaf 146 dash), none on a sampled leaf. Later image checks changed nothing.
- The sample excludes the NOTES and front matter.

## Still wrong, unclear or for the caller
- Unread pages will still hold some errors, punctuation and paragraphing most likely. The paragraph script also raises candidates on contents run-ons and skewed pages that were not all checked one by one.
- Leaf 96: a faint mark between "take" and "up"; kept as two words.
- Leaf 126: "wrong-/headedness" at a line end; joined, as elsewhere in the book.
- Leaf 390: "of the two ideas, Thus" left as read.
- "RISTOI" broken letter read as Ristol; "think weil" broken letter read as "well".
- Printed oddities kept: second "§ II.-Dangers of analysis"; duplicate "§ VIII"; "foregoin"; contents page 208 after 209, no page for ch. III, two entries without §; contents end at § LIX while the body goes to § LX; "Unversitè"; "Rescuscitated"; "heen"; "JAMES BALMES. unclosed (26).
- The header above START is now out of date (e.g. "No missing words were supplied", paragraph counts).
