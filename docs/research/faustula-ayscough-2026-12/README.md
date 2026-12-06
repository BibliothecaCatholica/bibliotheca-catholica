# Ayscough, Faustula: raw read-gate measurement, December 6, 2026

Not hosted: the book is below the 99.5% read gate. This records the first measurement of the HOLDS row "Faustula (John Ayscough, 1912)", which was blocked because the cloud environment could not reach archive.org's file servers. It was run on the owner's PC (WSL Ubuntu), which reaches them.

## The scans

Both dated scans are the same printing: New York, Cincinnati, and Chicago: Benziger Brothers, "Copyright, 1912, by Benziger Brothers" (the title and copyright leaves, 6 and 7). Neither is lending-restricted. The basis would be `pd-date` (first published 1912).

| Scan | Copy | Leaves scored | Raw score with Tesseract per line | Unread | Words still to read for 99.5% | Distinct unread forms | Lines from Tesseract |
|---|---|---|---|---|---|---|---|
| `cu31924013588847` | Cornell University Library | 4 to 437 | **98.51%** | 1,290 of 86,652 | 857 | 218 | 568 of 11,996 |
| `faustulanad34000aysc` | Boston Public Library | 4 to 437 | 98.50% | 1,300 of 86,783 | 867 | 219 | 533 of 12,060 |

- Leaves 4 to 437 run from the half title through the last page of the story (page 434): half title, title page, copyright page, dedication, and both parts. Nothing is omitted. The Cornell copy's leaves 438 to 450 are Benziger's catalogue of other books, which is not part of this book and lies outside the scored range.
- **Proposed source: `cu31924013588847` (Cornell).** It scores slightly higher, and its OCR reads the running heads and the copyright line more cleanly.
- `spec.json` is the measured spec; `ia-cu31924013588847.json` and `ia-faustulanad34000aysc.json` are the run records (method and every unread form).

## What the gap is made of

The unread forms are almost all the novel's own Roman names, which the library's vocabulary does not know: Faustula (428), Clodia (81), Tacita (55), Acilia (54), Maltro (47), Accia (42), Domnio (40), Vestalis (28), Tullia (27), Dirce (26), Livia (19), and so on. Only 218 distinct forms stand between the raw OCR and the gate, so the hand pass is small: verify those names on this scan's page images (`verifiedWords`), then hand-fix the remaining misreads.

## Next

1. Hand pass with the contact-sheet tool (`tools/lexicon/contact_sheet.py`) on `cu31924013588847`: verify the names on the page images, then fix the misreads, each against the same scan.
2. The full pass before hosting (front matter, chapter openings, and OCR debris the scorer does not count), as Fichter got.
3. Then the hosting PR. As a `pd-date` text it may merge on green CI under the standing approval (PROJECT-RULES rule 14).

## Method and toolchain

`python3 tools/transcribe_scan.py spec.json --cache DIR --measure DIR` at `main` 013106ce0b3, with `secondOcr` (Tesseract `eng+lat+ita`, page images at scale 1) and no hand fixes or verified words. Tesseract is 5.3.4, the version every earlier readGate records, built from the upstream tag with Ubuntu's 4.1.0 language data (home-infrastructure `windows/wsl/bibliotheca-setup.sh`). As a check, the November 23 Cassidy run record (`docs/research/read-gate-2026-11/tesseract/ia-moldersofmedieva00cass.json`) was re-measured on this PC at the commit that made it (ff27086af79): the words, unread count, line choices, and every unread form came out identical.
