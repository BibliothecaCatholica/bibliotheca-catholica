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

## Hosting run and cross-check (December 10, 2026)

`spec-host.json` hosts the two English constitutions as separate texts (they are separate documents, cited separately): `python3 tools/transcribe_scan.py docs/research/councils-manning-vatican-i-2026-12/spec-host.json` with `secondOcr` on the owner's PC (WSL, Tesseract 5.5.0 here; the November records say 5.3.4, so the line choices may differ slightly from the December 6 measurement). Dei Filius runs from the title at the foot of leaf 207 (`startsWith`) to the secretary's attestation; Pastor Aeternus from its title on leaf 226 to the attestation on leaf 234. Both keep Manning's footnotes (the page references to Labbe, Denzinger, and Scripture).

| Text | Leaves | Raw score | Unread of words |
|---|---|---|---|
| *Dei Filius* | 207 to 218 | **99.76%** | 11 of 4,499 |
| *Pastor Aeternus* | 226 to 234 | **99.79%** | 7 of 3,325 |

No hand fixes and no verified words: both meet the 99.5% gate raw. (I typed a set of hand fixes from the page images first, then removed them: PROJECT-RULES rule 1 and AGENTS.md rule 12 say a frontier model never supplies transcription text.)

**What the score does not catch.** The scorer counts words the vocabulary knows, so a misread that is also a word, and misread capitals, pass. Looking at the output: the small-capital chapter headings carry misreads (for example SEEVANT, CEEATOR, EETELATION, EBASON, POUETH, POWBE AKD NATUEB, IKFALLIBLE), the canon numerals I., III., and IV. of Dei Filius are lost or read as "ni.", one canon number reads 8 for 3, and a few lowercase misreads stay ("he" for "be", "leaches", "tru th", "Tor", "bo anathema"). A hand pass on the headings and numerals by the local model (rule 12) would fix most of them; none changes the score.

**Cross-check.** `crosscheck.py` looks up each 4-word run of our text in two later printings of the same English translation, spelling variants folded (-our/-or, -ise/-ize, oe/e). Schaff, *The Creeds of Christendom* vol. 2 (Harper, 1896; `creedschristendo02scha`), prints it beside the Latin, so its OCR interleaves the two columns. *Dogmatic Canons and Decrees* (Devin-Adair, 1912; `dogmaticcanonsan00unknuoft`) uses a revised wording in places ("wrongly confusing" for "utterly confusing", "angelic", "naked"), so it is a weaker witness.

| Text | 4-word runs | In Schaff | In Devin-Adair | In either |
|---|---|---|---|---|
| *Dei Filius* | 4,499 | 80.9% | 76.0% | 91.5% |
| *Pastor Aeternus* | 3,324 | 78.2% | 74.2% | 88.6% |

The runs found in neither are almost all one of three things: a misread in our OCR (the list above), a misread in the two later printings' own OCR, or Manning's footnotes, which the later printings leave out or cite differently. No sentence is missing or added. The cross-check is a witness for a hand pass, not a replacement for the page images.
