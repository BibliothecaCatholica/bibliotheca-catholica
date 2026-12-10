# Percival, The Seven Ecumenical Councils: raw read-gate measurement, December 6, 2026

Councils Part 3, councils 1 to 7 (HOLDS; `docs/research/councils-sources-2026-11.csv`). Not hosted. This is the first measurement of the scan, which was blocked because the cloud environment could not reach archive.org's file servers. It was run on the owner's PC (WSL Ubuntu), which reaches them.

## The scan

`sevenecumenicalc00perc` (University of Illinois copy): Henry R. Percival, ed., *The Seven Ecumenical Councils of the Undivided Church* (A Select Library of Nicene and Post-Nicene Fathers, Second Series, vol. 14; Oxford: James Parker and Company; New York: The Christian Literature Company, 1900). Basis `pd-date` (1900), as the councils CSV records.

## Scores (Tesseract per line, no hand fixes)

Each council's leaves run from its section title ("The First Ecumenical Council") to the last page before the next section, so each range includes Percival's introduction, extracts from the acts, the canons, his notes, and the excursuses. They were found from the running heads in the scan's OCR.

| Range | Leaves | Raw score | Unread | Words still to read for 99.5% | Distinct unread forms |
|---|---|---|---|---|---|
| Whole volume (title page to the appendix; the indexes, pages 617 to 671, left out) | 6 to 656 | 98.60% | 5,376 of 384,604 | 3,453 | 3,335 |
| 1. Nicaea I (325) | 42 to 97 | 98.49% | 582 of 38,639 | 389 | 424 |
| 2. Constantinople I (381) | 202 to 231 | 98.69% | 259 of 19,801 | 160 | 213 |
| 3. Ephesus (431) | 232 to 283 | 99.07% | 318 of 34,179 | 148 | 252 |
| 4. Chalcedon (451) | 284 to 337 | 98.58% | 495 of 34,959 | 321 | 320 |
| 5. Constantinople II (553) | 338 to 364 | 99.28% | 120 of 16,657 | 37 | 100 |
| 6. Constantinople III (680 to 681) | 366 to 395 | **99.55%** | 81 of 17,898 | 0 | 79 |
| 7. Nicaea II (787) | 562 to 628 | 99.22% | 331 of 42,604 | 118 | 238 |

Not in the table: the provincial synods (Ancyra to Laodicea, leaves 98 to 201), the Council in Trullo (396 to 449), Sardica and the African Code (450 to 561), and the appendix of non-conciliar canons (630 to 656). They count in the whole-volume score only.

`spec.json` holds the whole-volume spec and the seven council specs. The run records are `ia-sevenecumenicalc00perc.json` and `ia-sevenecumenicalc00perc-<council>.json`.

## What the gap is made of

- Canonists' and editors' names: Van Espen (208 in the volume), Balsamon (134), Mansi, Aristenus, Ballerini, Justellus, Paschasinus.
- Lower-case Roman numerals the vocabulary does not know: ij, iij, vij, vj.
- Technical terms: chorepiscopi, anathematism, homousios, Synodicon, prostrators.
- Latin, German, and French in the notes.

Most of these can be verified on the page images (`verifiedWords`) or counted by language after a sample (`foreignWords`), so each hand pass is smaller than the "still to read" column.

**One limit of the score.** The scorer counts only words in the Latin alphabet (`WORD` in `tools/transcribe_scan.py`), so the Greek in Percival's notes is not counted at all, read or unread. If the hosted text keeps the Greek, it needs its own check against the page images before hosting.

## Next

1. Decide the hosted unit per council: the canons and decrees only (as Trent), or with Percival's notes. The ranges above score the whole section, so a canons-only spec (`startsWith`/`endsWith` per section) will give different, probably higher, figures.
2. Constantinople III already meets the gate on raw OCR; the other six need hand passes (37 words for Constantinople II, up to 389 for Nicaea I).
3. The independent second printing for the cross-check is still to be found (the CSV notes that the archive.org and HathiTrust scans are the same Illinois copy).

## Method and toolchain

`python3 tools/transcribe_scan.py spec.json --cache DIR --measure DIR` at `main` 013106ce0b3, with `secondOcr` (Tesseract `eng+lat+ita`, page images at scale 1). Tesseract is 5.3.4, as every earlier readGate records, built from the upstream tag with Ubuntu's 4.1.0 language data (home-infrastructure `windows/wsl/bibliotheca-setup.sh`). Checked first by re-measuring the November 23 Cassidy run record at its own commit (ff27086af79): identical. The whole volume took 21 minutes.

## Canons only: first marker run (December 10, 2026), incomplete

`spec-canons.json` uses `canonsOnly` (see `tools/transcribe_scan.py`, `canon_filter`) with one region per council: it switches on at `CANON n.`, the creeds, definitions, decrees, anathemas, and capitula headings, and off at `NOTES`, `Ancient Epitome`, `EXCURSUS`, `HISTORICAL`, `INTRODUCTORY`, `EXTRACTS FROM THE ACTS`, `SESSION`, and the letters. Second OCR (Tesseract 5.5.0, `eng+lat+ita`); `canons/` holds the run records. No hand fixes.

| Council | Raw score | Unread of words | Words still to read |
|---|---|---|---|
| 1. Nicaea I | 99.64% | 6 of 1,689 | passes |
| 2. Constantinople I | 98.30% | 11 of 647 | 8 |
| 3. Ephesus | 98.89% | 29 of 2,617 | 16 |
| 4. Chalcedon | 99.79% | 6 of 2,884 | passes |
| 5. Constantinople II | 99.76% | 1 of 413 | passes |
| 6. Constantinople III | 100.00% | 0 of 5 | passes |
| 7. Nicaea II | 99.55% | 31 of 6,816 | passes |
| **1 to 7 together** | **99.44%** | 84 of 15,071 | |

**These word counts are too small to be the whole canons and decrees.** Constantinople III keeps 5 words, Constantinople II 413, and Chalcedon 2,884 (its definition alone is longer). The headings in this book differ from council to council (Chalcedon's definition, Constantinople III's definition and prosphoneticus, Constantinople II's anathemas, Ephesus's decree against Nestorius), and several start in a different way from the markers. Before any hosting spec, each council's regions need anchors set by hand from its own headings: the markers keep what they match and silently drop the rest. Use the scores above as a floor for what was kept, not for the hosted unit. Per rule 12 the hand pass is the local model's.
