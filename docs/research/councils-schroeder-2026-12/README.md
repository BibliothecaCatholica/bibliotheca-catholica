# Schroeder, Disciplinary Decrees of the General Councils: councils 8 to 18 measurement, December 6, 2026

Councils 8 to 18 (HOLDS; `docs/research/councils-sources-2026-11.csv`, rows 8 to 18). Not hosted. This is the first measurement of the scan, which was blocked because the cloud environment could not reach archive.org's file servers. It was run on the owner's PC (WSL Ubuntu), which reaches them.

## The scan and basis

`DisciplinaryCouncils`: H. J. Schroeder, O.P., *Disciplinary Decrees of the General Councils: Text, Translation, and Commentary* (St. Louis and London: B. Herder Book Co., 1937). Leaf 1 of the scan reads "ALL RIGHTS RESERVED / Printed in U. S. A." Basis `pd-nonrenewal`, approved on November 20, 2026 (#87). **The hosting batch still goes to the owner's review.**

The book has two parts:
- leaves 8 to 516: the introduction, then each council's history, Schroeder's English translation of its canons and decrees, his commentary, and a bibliography;
- leaves 518 to 656: "Text of the Canons" (the original Latin and Greek), then the index (leaves 658 to 676).

## Scores (Tesseract per line, no hand fixes)

Each range runs from the council's title page ("The Eighth General Council (869-70)") to the last page before the next council, found from the running heads. **Each range therefore includes Schroeder's history, commentary, and bibliography, not only the canons.**

| Council | Leaves | Raw score | Unread | Words still to read for 99.5% | Distinct unread forms |
|---|---|---|---|---|---|
| 8. Constantinople IV (869 to 870) | 164 to 183 | 99.02% | 84 of 8,542 | 42 | 67 |
| 9. Lateran I (1123) | 184 to 201 | 98.03% | 140 of 7,106 | 105 | 111 |
| 10. Lateran II (1139) | 202 to 220 | 98.15% | 139 of 7,510 | 102 | 113 |
| 11. Lateran III (1179) | 221 to 242 | 99.31% | 68 of 9,790 | 20 | 55 |
| 12. Lateran IV (1215) | 243 to 303 | 99.01% | 275 of 27,765 | 137 | 237 |
| 13. Lyons I (1245) | 304 to 330 | 99.08% | 116 of 12,623 | 53 | 93 |
| 14. Lyons II (1274) | 331 to 371 | 98.30% | 329 of 19,347 | 233 | 268 |
| 15. Vienne (1311 to 1312) | 372 to 449 | 97.63% | 885 of 37,378 | 699 | 684 |
| 16. Constance (1414 to 1418) | 450 to 462 | 96.04% | 242 of 6,115 | 212 | 192 |
| 17. Basel, Ferrara, and Florence (1431 to 1449) | 463 to 486 | 98.09% | 230 of 12,063 | 170 | 180 |
| 18. Lateran V (1512 to 1517) | 487 to 516 | 98.24% | 230 of 13,097 | 165 | 201 |
| **8 to 18 together** | | **98.30%** | 2,738 of 161,336 | 1,932 | |

## What the gap is made of

- **The bibliographies.** German titles and their abbreviations: Konzil, Konstanzer, Gesch, Kirchengeschichte, Handbuch, allg, and Jahrbuch, which the OCR reads as "Jabrbuch" or "Jabrb".
- **Scholars' names**: Mansi, Denzinger, Finke, Kober, Hergenröther, Duranti, Olivi.
- **Latin terms in the commentary**: procuratio, spolii, cessatio, approbante.
- **A few misreads**: essense, actuallv, citv, bv.

Constance (96.04%) and Vienne (97.63%) are lowest because their sections carry the longest German bibliographies.

**The hosted unit is narrower.** HOLDS says "canons and decrees only", so the hosting spec will cut each council down to the translated canons, with `startsWith`/`endsWith` or one range per canon. That leaves out most of the bibliography words that pull these figures down, so the canons-only scores should be higher. They are not measured yet.

`spec.json` holds the eleven council specs. The run records are `ia-disciplinarycouncils-<nn>-<council>.json`.

## Canons only: what a leaf range can and cannot isolate (December 6, 2026)

**English.** Schroeder sets each canon's translation and his commentary on the same leaves, canon by canon (the commentary in smaller type). No `firstLeaf`/`lastLeaf` range isolates the canons, and `omitted` only drops whole leaf ranges. A canons-only English measurement needs a new option in `tools/transcribe_scan.py` (for example, keep only the larger body type, or line ranges per leaf). That is a tool change for its own PR.

**Latin.** The original texts are printed together after the commentary, one council after another (leaves 538 to 656, "Canones Conciliorum"), so each council's Latin is a clean leaf range. `spec-latin.json` has one spec per council and `latin/` holds the run records.

| Council | Leaves | Raw score | Unread |
|---|---|---|---|
| 8. Constantinople IV | 538 to 548 | 74.27% | 1,360 of 5,286 |
| 9. Lateran I | 549 to 551 | 73.64% | 271 of 1,028 |
| 10. Lateran II | 552 to 556 | 73.21% | 494 of 1,844 |
| 11. Lateran III | 557 to 566 | 73.58% | 1,282 of 4,852 |
| 12. Lateran IV | 567 to 591 | 72.78% | 3,411 of 12,531 |
| 13. Lyons I | 592 to 601 | 70.91% | 1,366 of 4,696 |
| 14. Lyons II | 602 to 613 | 70.75% | 1,775 of 6,068 |
| 15. Vienne | 614 to 628 | 71.97% | 2,248 of 8,020 |
| 16. Constance | 629 to 631 | 71.57% | 261 of 918 |
| 17. Basel | 632 to 636 | 70.50% | 644 of 2,183 |
| 18. Lateran V | 637 to 656 | 72.45% | 2,522 of 9,155 |
| **Total** | 538 to 656 | **72.37%** | 15,634 of 56,581 |

These low scores are mostly the scorer's vocabulary, not the OCR. The vocabulary comes from the hosted texts, which hold little canonical Latin, so correct words fill the unread lists: *synodus*, *interdicimus*, *praecipimus*, *excommunicationi*, *volumus*, *cetero*. The real misreads are a smaller share (for example *ct* for *et*, and *pracjudicium*). The way to a fair Latin score is the sample-verified `foreignWords` route (owner approval, November 22): list the Latin forms per council, check the drawn sample on the page images, and hand-check everything if any sampled form is wrong.

## Next

1. Canons only: add a body-type (or line-range) option to `tools/transcribe_scan.py` in its own PR, then measure the English canons per council; for the Latin, the `foreignWords` sample check per council.
2. Hand-pass each council to 99.5%, against this scan's page images.
3. Structure each council (canons as sections), link it from /councils/, and open the hosting PR for the owner's review (`pd-nonrenewal`, PROJECT-RULES rule 14).
4. Optional: check the imprint of the second upload, `schroeder-disciplinary-councils`, which the CSV lists as not checked.

## Method and toolchain

`python3 tools/transcribe_scan.py spec.json --cache DIR --measure DIR` at `main` 013106ce0b3, with `secondOcr` (Tesseract `eng+lat+ita`, scale 1). Tesseract is 5.3.4, as every earlier readGate records, built from the upstream tag with Ubuntu's 4.1.0 language data (home-infrastructure `windows/wsl/bibliotheca-setup.sh`). Checked first by re-measuring the November 23 Cassidy run record at its own commit (ff27086af79): identical.

## Canons only: the option and the first scores (December 10, 2026)

`tools/transcribe_scan.py` now takes `canonsOnly` in a spec (`canon_filter`, tested in `tests/test_canon_filter.py`); `spec-canons.json` holds the eleven specs and `canons/` the run records. The history, summaries, commentary, bibliographies, and footnotes are left out.

- **Councils 8 to 15** print each canon as `CANON n`, `Summary.`, `Text.`, `Comment.`. The region switches on at `CANON` and `Text`, off at `Summary` and `Comment`, drops the "Text." tag, and cuts the page's footnote block. The type sizes are too close to separate them (about 51 against 55 in the OCR), so the markers decide.
- **Councils 16 to 18** print the decrees as numbered paragraphs after the history, so each is a leaf range with a first-line anchor: Constance 460 to 462 ("Wishing to remove"), Basel 480 to 486 ("Of the following decrees"), Lateran V 494 to 516 ("From the bull Apostolici"). Lateran V's range includes its decree headings and "Satisfactory proof" glosses; the hosting pass trims them.

Scores with **archive.org's OCR only**, because this PC has no Tesseract (the apt install needs a sudo password) and the second OCR was not run. They are a floor, and the hand pass is still ahead. Canons `CANON 1` to the last are all present in 8 to 15 (Lateran IV has 70 headings for 71 canons; one heading is misread, its text is kept).

| Council | Raw score | Unread of words |
|---|---|---|
| 8. Constantinople IV | 99.80% | 6 of 3,022 |
| 9. Lateran I | 99.57% | 6 of 1,396 |
| 10. Lateran II | 99.55% | 12 of 2,639 |
| 11. Lateran III | 99.73% | 18 of 6,651 |
| 12. Lateran IV | 99.37% | 124 of 19,684 |
| 13. Lyons I | 99.50% | 43 of 8,580 |
| 14. Lyons II | 99.45% | 54 of 9,836 |
| 15. Vienne | 99.04% | 191 of 19,800 |
| 16. Constance | 99.41% | 6 of 1,016 |
| 17. Basel, Ferrara, and Florence | 98.87% | 34 of 3,005 |
| 18. Lateran V | 98.19% | 184 of 10,154 |
| **8 to 18 together** | **99.21%** | 678 of 85,783 |

Councils 8 to 11 already pass the 99.5% gate on archive OCR alone. Rerun with `secondOcr` (`bash tools/setup-ocr.sh` first) for the figures to quote.

## Canons only with the second OCR (December 10, 2026)

The same `spec-canons.json`, run on the owner's PC with `secondOcr` (Tesseract 5.5.0, `eng+lat+ita`, chosen per line; the November records say 5.3.4, so the line choices may differ slightly from older runs). `canons-second-ocr/` holds the run records. No hand fixes and no verified words.

| Council | Raw score | Unread of words | Words still to read for 99.5% |
|---|---|---|---|
| 8. Constantinople IV | 99.83% | 5 of 2,992 | passes |
| 9. Lateran I | 99.57% | 6 of 1,396 | passes |
| 10. Lateran II | 99.55% | 12 of 2,639 | passes |
| 11. Lateran III | 99.73% | 18 of 6,651 | passes |
| 12. Lateran IV | 99.39% | 120 of 19,687 | 22 |
| 13. Lyons I | 99.62% | 33 of 8,582 | passes |
| 14. Lyons II | 99.57% | 42 of 9,833 | passes |
| 15. Vienne | 99.12% | 174 of 19,815 | 75 |
| 16. Constance | 99.51% | 5 of 1,017 | passes |
| 17. Basel, Ferrara, and Florence | 98.90% | 33 of 3,005 | 18 |
| 18. Lateran V | 98.44% | 158 of 10,153 | 108 |
| **8 to 18 together** | **99.29%** | 606 of 85,770 | 223 across four councils |

Seven of the eleven meet the gate raw. Four need a hand pass: Lateran IV (22 words), Vienne (75), Basel (18), and Lateran V (108). Per rule 12 that pass belongs to the local vision model on Paladin, checked against the page images. As with Manning, the score counts known words only, so misread headings and canon numerals still need a look before hosting. Nothing here is hosted, and the pd-nonrenewal hosting batch still goes to the owner first.
