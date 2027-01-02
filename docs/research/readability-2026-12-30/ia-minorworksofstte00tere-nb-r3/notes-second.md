# Minor Works of St. Teresa: second-reader check

Text corrected in place: corrected-text.txt. Copy taken before this check: before-second-reader.txt.
Ledger: ledger-second.csv (401 rows; a row is a logged operation, not a count of distinct errors; verse-lineation rows summarise a whole page).

## Verdict
The final 10-page sample found 1 difference in 2,323 words (0.43 per 1,000). Publication should still wait: a read-only check run after the sample shows a class of missing paragraph breaks that nobody has swept (list below).

## Pass A, verse (leaves 47-105)
Every poem page compared with its image. Relineated to one line per printed line, stanzas separated by blank lines. Many line-end full stops were commas; accents restored (redeeme-grave, Belove-grave, blesse-grave and others); "embarked" to "embarbed"; four missing "A PROFESSION SONG." subtitles (leaves 74, 75, 77, 79) copied from the Tesseract reading; stray marks removed. Page images were viewed at about 800 px wide, so a very small mark could be missed.

## Pass B, line-end punctuation and numbered sections
314 candidates by script (212 after the abbreviation filter), judged on the page; prose stops corrected on about 30 leaves; about 30 missing breaks before numbered sections and maxims added; numerals II/11, g/9, J 55/55 corrected.
The same fault also occurs inside lines, which pass B did not cover. A later script comparison found about 30 more commas read as full stops (and the reverse) in mid-line.

## Task 1: 20 whole pages (seed 19131)
Poem leaves 47, 52, 55, 79, 102; prose leaves 24, 107, 112, 137, 156, 166, 187, 202, 217, 235, 242, 261, 271, 287, 313. The draw was 5 from the Poems and one from each fifteenth of the rest, not exactly two per tenth.
Errors in the first reader's text, counted against what was handed over (including those passes A and B had already caught on these leaves):

| leaf | errors | what |
|---|---|---|
| 47 | 6 | 4 line-end stops for commas, "redeemed" for redeemed with grave e, missing stanza break |
| 52 | 4 | 4 stops for commas (one found only by the later script check, so this reading missed it) |
| 55 | 2 | 2 stops for commas |
| 79 | 4 | 3 stops for commas, missing subtitle |
| 102 | 3 | 3 stops for commas |
| 107, 112, 137, 166, 202 | 1 each | punctuation, "CEuvres", punctuation, paragraph break, punctuation |
| 217 | 4 | punctuation and stray hyphens |
| 235 | 4 | three missing breaks, "g." for "9." |
| 261, 271 | 1 each | missing paragraph break |
| 24, 156, 187, 242, 287, 313 | 0 | |

Poem pages: 19 in 801 words (23.7 per 1,000), not counting that every stanza was wrongly lineated. Prose pages: 15 in 3,670 words (4.1 per 1,000). Together 34 in 4,471 (7.6 per 1,000).

## Task 2: footnotes
All note paragraphs compared with the foot of their pages; numbering is consecutive, none missing; note word differences against both engines were tokenisation and accents only. Calls confirmed against the second engine, the doubtful ones by eye. No Greek in the text or in either engine reading. Leaf 200 note "1 Cant. i 1" has no visible call. Leaf 197 "41;" confirmed.

## Task 3: opening and end
Title pages, approbations, thanks, Leo XIII address and contents (leaves 7-14) match. The removals (library garbage, stamp number, half-title, false call) were right; long runs absent from before-reader.txt order are moved notes and running heads, and the ones checked are present. Printer's imprint present. Index (leaves 319-322) compared by script with the second engine: numbers and words agree apart from engine misreadings.
Fixed: headings split over two paragraphs (leaves 62, 64, 72, 121, 155, 157, 224, 269, 298); "CIRCUM-CISION"; "WITH apples"; "GOD.;"; chapter I epigraph in lower case; "S. Saint Teresa's plea" for "8.".

## Task 4: script sweeps (hits found, all judged)
- Space inside quotes: 0 hits by the pattern used, but the pattern missed a quote preceded by an apostrophe (see below). No space outside: 1, legitimate.
- Missing space after punctuation: 1 ("His.greater"). Mixed case: "PoEM", "To THE".
- Odd double quotes: 35 paragraphs, mostly the printing's opening-only marks on successive sayings; 1 real (missing quote, "in Thee do I trust"), and one stray comma-quote on leaf 278.
- False breaks (next paragraph lowercase): 0. Paragraphs without terminal punctuation: 3, two joined wrongly split text (leaves 132, 154), one correct.
- Stray marks: about a dozen removed ("-been", "-persecution", handwritten ticks read as "V", "m.ust", "3'our", "i"). Digits glued to words: 0. Repeats: 24 hits, all printed.
- Alignment with Tesseract: words and then punctuation; see ledger.

## Task 5: final sample (seed 19132), counted before fixing
One leaf from each tenth of the body leaves, the 20 above excluded; 58 and 78 are from the Poems. Each whole page read against the image.

| leaf | words | word | punct | call | note | other | slip |
|---|---|---|---|---|---|---|---|
| 35 | 253 | 0 | 0 | 0 | 0 | 0 | |
| 58 | 152 | 0 | 0 | 0 | 0 | 0 | |
| 78 | 135 | 0 | 0 | 0 | 0 | 0 | |
| 125 | 279 | 0 | 0 | 0 | 0 | 0 | |
| 155 | 220 | 0 | 0 | 0 | 0 | 0 | |
| 191 | 285 | 0 | 0 | 0 | 0 | 0 | |
| 197 | 274 | 0 | 0 | 0 | 0 | 0 | |
| 228 | 255 | 0 | 0 | 0 | 0 | 0 | |
| 284 | 204 | 0 | 0 | 0 | 0 | 1 | no paragraph break at: and all will be well.'" Another nun saw |
| 299 | 266 | 0 | 0 | 0 | 0 | 0 | |
| total | 2323 | 0 | 0 | 0 | 0 | 1 | 0.43 per 1,000 |

The one slip was then fixed. No sweep was run after it.

What limits the number: one reader, the same one who had just corrected the text; leaves 125, 155, 197 and 299 had been partly seen (125 numbering, 155 heading, 197 one note, 299 nearby punctuation) in earlier passes; word counts come from Tesseract; with 1 hit in 10 pages the true rate could plausibly be 2 per 1,000 or more.

## Still wrong (found read-only after the sample, not fixed)
Indented lines in the print that have no paragraph break in the text. Leaf:line (Tesseract line, 0-based):
37:3 ("From what has been said"), 41:3 ("There are three English"), 43:15 ("After her death"), 248:5 ("Fresh trials"), 258:5 ("She passed the night"), 258:24 ("At seven o'clock"), 260:11 ("At the same moment"), 267:13 ("To this sketch Yepes"), 267:22 ("Father Jerome Gratian tells"), 272:24 ("The following document"), 282:8 ('"On the feast of the Kings', after: end with much.'").
The line crops show the sentences start as listed; confirm each indent on the whole page. The detector skips the first line of a page and short paragraphs, so there are probably others. A whole-book indent check is the next job.

## Unclear, left as read or judged
- Leaf 96 "gaze upon": both engines read a comma; removed as a speck.
- Leaf 159 "hearing a religious": faint mark after "hearing", removed. Leaf 169 "state," kept.
- Leaf 123 "please Thee." and leaf 316 "wishes.": broken stops, taken from the capital that follows.
- Leaf 144 "c. i, col."; leaf 262 "302,"; leaf 29 "n. 23,".
- "choose" with grave e, kept as printed.
