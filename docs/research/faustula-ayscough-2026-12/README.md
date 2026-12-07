# Ayscough, Faustula: read-gate measurement and hand pass, December 6, 2026

Not hosted yet. The raw OCR is below the 99.5% read gate; after the hand pass below, the Cornell scan reads 100.00%. This records the first measurement of the HOLDS row "Faustula (John Ayscough, 1912)", which was blocked because the cloud environment could not reach archive.org's file servers. It was run on the owner's PC (WSL Ubuntu), which reaches them.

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

## Hand pass on `cu31924013588847`, December 6, 2026: 100.00%

After the hand pass the Cornell scan reads **100.00%** (0 unread of 86,592 words), with 160 `verifiedWords` and 39 `handFixes`. `spec.json` now carries those decisions; the run record is `hand-pass/ia-cu31924013588847.json`.

How it was done:

1. `tools/lexicon/contact_sheet.py` cropped every one of the 1,290 unread occurrences from this scan's own page images (43 sheets). Every crop was looked at; no lexicon candidate was taken without that.
2. 140 forms were printed exactly as read: the novel's names (Faustula, Clodia, Tacita, Acilia, Maltro, Accia, Domnio...), Latin and Roman terms (Vestalis, Olibanum, Suggestum, tablinium, catenatos, morituri...), and ordinary English the vocabulary lacks (toadies, marshmallow, weazened, puling...). Three are the printer's own spellings and are kept as printed: *talbrium* (leaf 154), *Arimlustrium* (leaf 16) and *Memorice* (leaf 278).
3. With those names verified, Tesseract's line wins on many more lines (602 of 11,996 in the final run, up from 568), and most misreads disappear on their own. The 53 left were all misreads already marked on the sheets: broken *ll* and *li* (TuUia, MeliUa, wiU, deUberately), the *æ* and *œ* ligatures (Vestse for Vestæ, pupce for pupæ, Mcesia for Mœsia, iEneas for Æneas), small capitals on the copyright line, and words split by the OCR (uncomf ortahle, Pr£ef ect). Each fix changes only the misread words of that line, as the crop shows them.
4. The 20 readings those fixes introduce (Vestæ, pupæ, Melilla, suffibulum, Faustulizes...) were added to `verifiedWords`, since each was checked on the crop.

The read gate only counts words it does not know. Real-word misreads (one was *sold* for *solâ* on leaf 365, now fixed) and OCR debris are left to the full pass.

## Next

1. The full pass before hosting (front matter, chapter openings, real-word misreads, and OCR debris the scorer does not count), as Fichter got.
2. Then the hosting PR. As a `pd-date` text it may merge on green CI under the standing approval (PROJECT-RULES rule 14).

## Method and toolchain

`python3 tools/transcribe_scan.py spec.json --cache DIR --measure DIR` at `main` 013106ce0b3, with `secondOcr` (Tesseract `eng+lat+ita`, page images at scale 1) and no hand fixes or verified words for the raw scores; the hand-pass run uses the decisions in `spec.json`. Tesseract is 5.3.4, the version every earlier readGate records, built from the upstream tag with Ubuntu's 4.1.0 language data (home-infrastructure `windows/wsl/bibliotheca-setup.sh`). As a check, the November 23 Cassidy run record (`docs/research/read-gate-2026-11/tesseract/ia-moldersofmedieva00cass.json`) was re-measured on this PC at the commit that made it (ff27086af79): the words, unread count, line choices, and every unread form came out identical.
