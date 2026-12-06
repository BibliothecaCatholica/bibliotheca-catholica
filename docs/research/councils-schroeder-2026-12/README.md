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
