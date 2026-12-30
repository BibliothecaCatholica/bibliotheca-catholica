# The Minor Works of St. Teresa: reader clean-up notes

## Printing, as the title page gives it
MINOR WORKS OF ST. TERESA. Conceptions of the Love of God, Exclamations, Maxims and Poems of Saint Teresa of Jesus. Translated from the Spanish by the Benedictines of Stanbrook. Revised with notes and an introduction by the Reverend Father Benedict Zimmerman, O.C.D. of Wincanton Priory. Also a short account of the Saint's death and canonisation, etc., by the translator. London: Thomas Baker, MCMXIII.

## Corrections
ledger-reader.csv has 917 rows. A row is a logged operation, not a count of distinct errors: moving a note is two rows (removed, inserted), and some rows cover many places (the index re-paragraphing is one row; a few global quote and "O" for "0" rows carry leaf "*"). Kinds: replace 371; note-removed-from-place 163; notecall 150; note-inserted 135; quote-space 68; paragraph 10; note-to-body 8; running-head 5; text-from-engine 5; front-matter-removed 2.

## Removed at the opening and end
Opening: library stamp and book-plate garbage, a stamp number, and the half-title repeat of "MINOR WORKS OF ST. TERESA"; a false call "[3]" on the title page. Kept: Nihil obstat and Imprimatur, title block, thanks, Pope Leo XIII address, contents (rebuilt from the second engine), introduction.
End: nothing removed. The printer's imprint now stands on its own line. The index was split into one paragraph per entry; one entry missing from the text ("Ignatius, St., 254") was copied from the second engine.

## Footnotes
One "[Note: ...]" paragraph per printed page, after the paragraph holding that page's last call. Notes running over a page are joined to the page where they start. About 235 calls and 136 note paragraphs. In a sequence check calls and notes match one for one, except:
- leaf 200, note "1 Cant. i 1: Meliora sunt ubera tua vino." has no call (none visible on the page).
- leaf 154, note 6: the numeral did not print; "6" was supplied to match the call.

## Sample (final measure, counted before fixing)
random.seed(1913), one leaf from each tenth of the 299 body leaves with text (leaves 15-317). Words per leaf are from the page reading, running head excluded. Columns: word / punctuation / call / note / other.

| leaf | words | w | p | c | n | o | slips |
|---|---|---|---|---|---|---|---|
| 31 | 243 | 0 | 1 | 0 | 0 | 0 | "Father Jerome. Gracian" |
| 59 | 161 | 1 | 3 | 0 | 0 | 3 | "beloved" for "belovèd"; "I groan." for "groan,"; "see Thy face." for "face," (twice); false breaks after "beloved Lord!" and twice before "And seeing" |
| 81 | 131 | 0 | 2 | 0 | 0 | 6 | "to tread." for "tread,"; "didst redeem." for "redeem,"; false breaks after those two, before "Welcome, all hail!", before the last "Welcome! all hail!" (note set inside the stanza), after "our sole solace:", and inside the heading "FEAST OF THE / HOLY CROSS." |
| 110 | 256 | 0 | 0 | 0 | 0 | 0 | |
| 146 | 224 | 0 | 0 | 0 | 0 | 0 | |
| 194 | 259 | 0 | 1 | 0 | 0 | 0 | "in the past. He" for "past, He" |
| 208 | 268 | 0 | 1 | 0 | 0 | 0 | "need of us. and" for "us, and" |
| 245 | 240 | 0 | 0 | 0 | 0 | 1 | missing break before "11. Nothing happens" |
| 280 | 259 | 0 | 0 | 0 | 0 | 0 | |
| 292 | 264 | 0 | 1 | 0 | 0 | 0 | "cinders-like" for "cinders like" (a speck read as a hyphen) |
| total | 2305 | 1 | 9 | 0 | 0 | 10 | 20 differences |

Rate: 8.7 per 1,000 words for all differences; 4.3 per 1,000 leaving out layout ("other"). All 20 sampled slips were then fixed.
The two verse leaves (59, 81) hold 15 of the 20; the eight prose leaves (2,013 words) hold 5 (2.5 per 1,000).

## Changes made after the sample (outside the sampled leaves)
Three word errors already known from the engine comparison but missed in the edit: "Sella" for "Selfa" twice (leaf 107) and "nourished" for "flourished" (leaf 301). No sweep was run.

## Kept as printed
"Cant. i 1" (no stop); "C. iii, 7" and "C. ii, 36" and "example of. C. ii." in the index; "Don Fuente"; "had had"; Spanish verse headings without accents where the page has none ("veleis", "excedeis", "militais", "corazon") although the introduction accents some of them; opening-only quotation marks on the successive sayings in the last chapter.

## Unclear
- "Gillow" (leaf 37) has a broken letter.
- Index "204" prints like "2c4" (broken zero).
- Leaf 154 note numeral 6 (above).
- No Greek found in the text.

## Still wrong or unverified
- VERSE is the weak part. Stanzas are broken into separate paragraphs inside the stanza, and line-end commas are often read as full stops. The sample shows this; it was not swept afterwards, so expect the same on unsampled poem leaves (about leaves 47-104).
- Elsewhere, paragraph breaks between numbered sections may be missing (leaf 245).
- Real-word misreadings that both readings share would not have been caught by any pass.
- The index was checked against the second engine and by eye in part, not mark by mark.
