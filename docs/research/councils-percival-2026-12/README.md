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

## Canons only, anchors set by hand (December 10, 2026)

`spec-canons.json` uses `canonsOnly` (`tools/transcribe_scan.py`, `canon_filter`), one region per council, with `begin` and `end` headings chosen from each council's own headings in the scan; `rescue` keeps a heading at the top of a page that the running-head rule would drop. Second OCR (Tesseract 5.5.0, `eng+lat+ita`, chosen per line); `canons/` holds the run records. No hand fixes and no verified words (rule 12). English only; no notes, epitomes, commentators (Zonaras, Balsamon, Aristenus), excursuses, historical introductions, extracts from the acts, or letters.

| Council | Kept (leaves) | What is kept | Words kept | Raw score | Unread | Words still to read |
|---|---|---|---|---|---|---|
| 1. Nicaea I | 42 to 86 | the Creed and canons 1 to 20 (the 318 Fathers' preamble included); the spurious Arabic canons (from leaf 87) are left out | 2,412 | 99.63% | 9 | passes |
| 2. Constantinople I | 202 to 231 | the Creed and canons 1 to 7 (the synodal letter to Theodosius is left out) | 1,290 | **99.15%** | 11 | 5 |
| 3. Ephesus | 232 to 283 | the decree against Nestorius, the canons (1 to 8), the decree on the Creed, the definition against the Messalians, the decree on Eusebius and Cyril's matter of Euprepius; Cyril's letters and anathematisms are left out | 2,203 | **98.96%** | 23 | 12 |
| 4. Chalcedon | 284 to 337 | the condemnation of Dioscorus, the Definition of Faith, the decrees on Jerusalem and Antioch, the Bishop of Ephesus, and Nicomedia, and the 30 canons | 3,627 | 99.70% | 11 | passes |
| 5. Constantinople II | 338 to 364 | the Sentence, the Capitula, and the anathemas against Origen; Justinian's anathematisms and Vigilius's letter are left out | 5,495 | 99.84% | 9 | passes |
| 6. Constantinople III | 366 to 395 | the Sentence against the Monothelites and the Definition of Faith; the Prosphoneticus and the letters are left out | 1,380 | 99.64% | 5 | passes |
| 7. Nicaea II | 590 to 628 | the decree of the Second of Nicaea and its 22 canons; the 754 conciliabulum's definition (leaves 584 to 589) is left out | 6,481 | 99.54% | 30 | passes |
| **1 to 7 together** | | | **22,888** | **99.57%** | 98 | |

Five of the seven meet the gate raw. Constantinople I (5 words) and Ephesus (12 words) do not. Per rule 12 their hand pass belongs to the local model, checked against the page images.

**Judgment calls to confirm.** Which documents count as "decrees" is an editorial choice: I kept each council's own definitions, sentences, anathemas, and decrees and left out letters, Cyril's anathematisms, and Justinian's imperial anathematisms. The Constantinople III Sentence is brief in this edition (5 words kept apart from the heading; the rest is the Definition). Chalcedon's canon IV prints as "CANON IT." and the pattern accepts it. The score counts known words only, so a misread heading or numeral (or a canon the heading pattern missed) does not show in it: before hosting, check each council's canon count against the printed list (20, 7, 8, 30, 22 here) and have the local model read the headings. Percival's Greek was not measured (the scorer counts Latin-alphabet words only).
