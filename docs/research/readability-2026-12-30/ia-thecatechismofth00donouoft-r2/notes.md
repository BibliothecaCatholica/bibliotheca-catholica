# Rebuild notes: Catechism of the Council of Trent (Donovan)

## Printing
Title page: "THE CATECHISM OF THE COUNCIL OF TRENT, published by command of Pope Pius the Fifth. Translated into English by the Rev. J. Donovan, Professor, &c. Royal College, Maynooth. Baltimore: published by Lucas Brothers, No. 170 Market Street. Printed by James Young, Baltimore." No year on the title page; the file header gives 1829.

The header above the START line was left untouched. Its statements about the tool run ("568 paragraphs keep a word...", "316 misreadings...") describe the earlier text, not this rebuild, and should be rewritten by whoever publishes.

Left out on purpose: Praxis Catechismi (book pages 389-400) and the general index (pages 401-413). The images in this folder stop at leaf 394, so those pages were not checked here. Side-notes are left out.

## Corrections (rows in ledger-reader.csv)
paragraph-break 170; note-moved 93 rows (first move of 22, then 91 re-placed after the paragraph breaks had changed which paragraph holds the last call; the rows are not one per move); margin-note-removed 73; corrected-on-page 59; word-swap 49; split-word-joined 25; false-paragraph-break 22; text-from-engine 18; stray-mark-removed 18; small-capitals 15; quote-style 13 (one row covers 483 straight quotes); heading-restored 3; footnote-continuation-joined 3; ligature-restored 2; spacing-or-capitals 2; one each of front-matter-removed, duplicate-scan-removed, footnotes-rebuilt, footnote-in-body-removed, note-to-body, duplicate-line-removed.

The footnote text corrections (hundreds, in scripts/fixes.py) are NOT logged row by row; only the single "footnotes-rebuilt" row stands for them.

## Restored and removed
Lost text restored from the second engine: body lines on leaves 66, 76, 116, 122, 144, 166, 186, 200, 228, 268, 271, 309, 318, 330, 353 (about 725 body words by the counts noted while restoring, not exact), headings on leaves 19, 27, 152, and "THE END." (394).

Removed: library stamp and front matter; duplicate scan leaves 344-345 (1,032 words; same printed pages as 342-343); a duplicated line on leaf 306; footnote text inside the body on leaf 115; running heads and woven side-notes (73 ledger rows).

## Word swaps
realwords.py: first run listed 134 places, all 134 viewed; swaps fixed included develope (x8), illumined (x7), Caesar/Cæsar, appeased, immoveable, behoved, "other Sacraments", "bear up". Second run listed 112, of which 20 were new, all 20 viewed.

That tool missed many silent modernisations by the engine. A later comparison with the Tesseract reading found more, now fixed: e.g. adultered, appropirate, significancy, indued, participators, instructer(s), numerously, adminster, consectary, increated, merchandize, Habaccuc, chargable, prejudge, biassed, correllative, proceedeth, transcendant, importunity. That comparison produced about 980 non-matching words, mostly Tesseract errors. I read the filtered list and viewed only the plausible ones, so other swaps may remain. A second list of 54 real-word differences was only partly viewed (about 12 rows); the rest were judged from the list as Tesseract errors.

## Footnotes
One "[Note: 1 ... 2 ...]" paragraph per page, numeric order, after the body paragraph holding that page's last call. Every footnote page's foot was compared with the notes. 373 note paragraphs, 2,096 calls, about 2,098 numbered notes. Mismatches: leaf 23 note 10 and leaf 142 note 3 have no printed call. Notes running over to the next page were joined (the leaf 320/321 one was found only at the end). The "Maynooth College." line is body text.

## Final measure
Two samples were taken. Differences were counted before fixing. Dash spacing, quote shape and italics not counted. Words are body words (note words not included).

Sample A (seed 1829), taken first and followed by further sweeps, so NOT the final measure: leaves 41, 66, 104, 147, 190, 216, 263, 287, 347, 387. 6 differences (41: 0; 66: "in the next place" for "In", "ascension, is" for "ascension. is"; 104: missing paragraph break; 147: false break; 190: "consists in contrition" for "consists contrition"; 263: stray mark before "Truth"; 216, 287, 347, 387: 0). The sweeps that followed: paragraph breaks, word swaps, woven margin notes, note placement.

Sample B (seed 1830, final; one leaf from each tenth; all 10 have footnotes):

| leaf | words | word | punct. | call | note | other | slips |
|---|---|---|---|---|---|---|---|
| 50 | 526 | 0 | 0 | 0 | 0 | 0 | |
| 80 | 507 | 0 | 0 | 0 | 0 | 0 | |
| 120 | 484 | 0 | 0 | 0 | 2 | 0 | "de revid." for "de re vid."; "(Conc." for "Conc." |
| 151 | 418 | 0 | 1 | 0 | 0 | 0 | "understanding," for "understanding." |
| 184 | 490 | 0 | 0 | 0 | 0 | 0 | |
| 232 | 488 | 1 | 0 | 0 | 0 | 0 | "nuptiae" for "nuptiæ" |
| 256 | 503 | 0 | 0 | 0 | 1 | 0 | "Grèg." for "Greg." (note run over to 257) |
| 285 | 409 | 0 | 0 | 0 | 0 | 1 | false paragraph break before "and who, provided" |
| 320 | 507 | 0 | 0 | 0 | 1 | 0 | note 4 cut off at "Chrys. in", rest set as a separate note |
| 392 | 440 | 0 | 0 | 0 | 0 | 0 | |
| total | 4,772 | 1 | 1 | 0 | 4 | 1 | 7 |

Rate: 1.47 differences per 1,000 body words; word and punctuation errors in the body alone 0.42 per 1,000. All 7 then fixed. Fixes made while measuring (note re-placement, more false breaks, the continuation joins) came after or during this sample; no new sample was taken after them.

The collation was by one reader from page strips; very small note punctuation may have been missed.

## Printed oddities kept
"consecrate stituting in himself" (leaf 346, a line dropped by the printer); "that that species of death"; "pressed upon upon"; "our ourselves"; "amonst"; "its derives its obligation" (263); "principle heads" (50); "MEN." for Amen heading (392); "geneva" in a note (119); unbalanced quotation marks as printed; no calls for the two notes above.

## Unclear
Leaf 303: note reads "hom." in the text, printed like "nom." (broken type). Greek and Latin words were checked only where they fell in pages or notes compared; no separate proof of Greek accents.

## Still likely wrong
- More engine modernisations or misreadings not caught by the comparisons.
- Punctuation was never compared systematically.
- Woven side-notes: several were found late (leaves 27, 121, 233, 274), so more may remain. A broad check (scripts/mg2.py, work2/mg2.txt, 859 rows, mostly false alarms) was not viewed.
- Paragraph breaks: 170 were added by an indent detector. Most were viewed on sheets; a check of paragraph starts skipped 26 paragraphs it could not locate and all paragraphs under 120 characters.
- Two Tesseract garbage lines on leaf 250 (lines 8 and 25) were not viewed.
