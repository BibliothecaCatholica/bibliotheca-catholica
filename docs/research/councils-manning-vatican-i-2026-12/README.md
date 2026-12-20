# Manning, The Vatican Council and Its Definitions: Vatican I measurement, December 6, 2026

Councils Part 3, Vatican I (HOLDS; `docs/research/councils-sources-2026-11.csv`, row 20). Not hosted. This is the first measurement of the scan, which was blocked because the cloud environment could not reach archive.org's file servers. It was run on the owner's PC (WSL Ubuntu), which reaches them.

## The scan

`cu31924029359332` (Cornell): a bound volume of pamphlets whose first item is Henry Edward Manning, *The Vatican Council and Its Definitions: A Pastoral Letter to the Clergy* (London: Longmans, Green, and Co., 1870). Basis `pd-date` (1870). The two constitutions are its **Appendix IV, "Text of the Constitutions"**, leaves 197 to 234 (pages 182 to 219):

- *Dei Filius*: Latin, leaves 197 to 207; Manning's English translation, from the foot of leaf 207 to leaf 218;
- *Pastor Aeternus*: Latin, leaves 219 to 225; English, leaves 226 to 234, ending with the attestation by Joseph, Bishop of St. Pölten, Secretary to the Council.

Appendix III ends on leaf 196 and "Rules laid down by theologians for doctrinal definitions" begins on leaf 235, so the appendix stands on whole leaves.

## Scores (Tesseract per line, no hand fixes)

| Range | Leaves | Raw score | Unread | Words still to read for 99.5% | Distinct unread forms |
|---|---|---|---|---|---|
| Appendix IV, Latin and English | 197 to 234 | 91.75% | 1,081 of 13,097 | 1,016 | 934 |
| *Dei Filius*, English | 208 to 218 | **99.77%** | 10 of 4,431 | 0 | 10 |
| *Pastor Aeternus*, English | 226 to 234 | **99.79%** | 7 of 3,326 | 0 | 6 |

The English rows leave out the title lines of the *Dei Filius* translation at the foot of leaf 207, which shares the page with the end of the Latin canons.

- **The English translations meet the gate on raw OCR.** What is left is "Œcumenical" (read as CEcumenical or CBcumenical), a few Latin words quoted in the notes, and the misreads Suta, bolorum, vaLo, and ythe.
- **The Latin halves account for almost all of the gap**: iurisdictionis, Quapropter, Apostolici, magisterio, declaramus, and other ordinary Latin. Hosting the Latin as well would need `foreignWords` (lat) sampling against the page images.

`spec.json` holds the three specs. The run records are `ia-cu31924029359332-vatican-i.json`, `ia-cu31924029359332-dei-filius-english.json`, and `ia-cu31924029359332-pastor-aeternus-english.json`.

## Next

1. Decide whether the hosted work is the English translations only, or Latin and English. The CSV's plan is "one work, the two constitutions with chapters and canons as sections".
2. Cross-check against a second printing of the same translation. The CSV names Schaff, *The Creeds of Christendom*, vol. 2 (`creedschristendo02scha`), and *Dogmatic Canons and Decrees* (Devin-Adair, 1912; `dogmaticcanonsan00unknuoft`).
3. Then the full pass, structure (constitutions, chapters, and canons as sections), the link from /councils/, and the hosting PR. As a `pd-date` text it may merge on green CI under the standing approval.

## Method and toolchain

`python3 tools/transcribe_scan.py spec.json --cache DIR --measure DIR` at `main` 013106ce0b3, with `secondOcr` (Tesseract `eng+lat+ita`, scale 1). Tesseract is 5.3.4, as every earlier readGate records, built from the upstream tag with Ubuntu's 4.1.0 language data (home-infrastructure `windows/wsl/bibliotheca-setup.sh`). Checked first by re-measuring the November 23 Cassidy run record at its own commit (ff27086af79): identical.

## One edition, footnotes out (December 19, 2026)

`spec-host.json` now describes one edition, `ia-cu31924029359332-vatican-i-english`: the English of *Dei Filius* (from its title at the foot of leaf 207 to leaf 218) and of *Pastor Aeternus* (leaves 226 to 234), in that order. The Latin (leaves 197 to 207 and 219 to 225) is left out by `leafRanges` and by `from` on leaf 207.

Manning's footnotes (Scripture and Labbe references, marked with an asterisk, dagger, and so on) are cut with `dropNotes`, and the printer's signature marks ("p 2", "o 2") with `drop`. The filter was replayed in the cloud over the home PC's line dump (`docs/research/council-reads-2026-12-19/manning-vatican-i/leaves-207-234-lines.json` on branch `local/council-reads-2026-12-19`): every footnote block on the 21 leaves is cut (leaves 211, 212, 215, and 226 to 233), no body line is lost, and each page ends on body text.

Left for the local model on the home PC (hand fixes read from the page images, never typed by a frontier model):

- the small-capital headings (the two titles, the "Pius, Bishop" lines, and the chapter titles on leaves 210, 212, 214, 227, 228, 229, and 231);
- the canon group numerals I. to IV. on leaves 216 to 218 (III. reads "ni."), and canon 3 of group III on leaf 217, which reads "8.";
- about 22 footnote marks left inside the body where a note was cut (asterisk, "f", "t", section mark), to be removed;
- "Œcumenical", the attestation lines on leaves 218 and 234, and the remaining misreads.

Then the cloud builds one work with two parts (each constitution with its chapters and canons), and links it from council 20 on /councils/.
