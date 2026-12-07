# Reeves, Adamnan's Life of Saint Columba: run record with Tesseract, December 6, 2026

The Reeves half of the HOLDS row "Plummer and Reeves Irish editions". Not hosted. The November 23 re-measure could not run Reeves, because the page-image downloads from its file server (ia800609) were reset twice. So #160's 90.02% had no run record (`docs/research/read-gate-2026-11/README.md`). This re-runs it on the owner's PC (WSL Ubuntu), which reaches the server: every page image downloaded.

## The scan

`bub_gb_8VULAAAAYAAJ` (Harvard copy, scanned by Google): Adamnan, *The Life of Saint Columba, Founder of Hy*, ed. William Reeves (Edinburgh: Edmonston and Douglas, 1874). Basis `pd-date` (1874).

## Score

| Spec | Leaves | Raw score | Unread | Words still to read for 99.5% | Distinct unread forms | Lines from Tesseract |
|---|---|---|---|---|---|---|
| #150's Reeves spec plus `secondOcr` | 4 to 568 | **90.05%** | 22,381 of 225,000 | 21,256 | 13,757 | 2,253 of 27,255 |

- This confirms #160's figure: 90.05% against 90.02%. The small rise is Tesseract's per-line choice.
- `spec.json` is the spec from #150's `docs/research/irish-editions-2026-11/measure.json` (on the unmerged branch `claude/irish-editions-scoping`), with `secondOcr` added as the read-gate README asks. `ia-bub_gb_8VULAAAAYAAJ.json` is the run record.

## What the gap is made of

- Irish and Scottish names and places: Colg, Tiree, Baithene, Iouan, Coarb, O'Donnell, Hinba, Cenannus, Raphoe.
- Reeves's Latin notes and quotations: titul, Columbae, alicujus, abbatis, inquiens.
- A long tail of misreads in the Google scan.

With 13,757 distinct forms, this is too big for a hand pass on the present OCR. Reeves has no cleaner scan (HOLDS).

## Next

Reeves is one of the books for the Unlimited-OCR-2 trial on the same PC (`tools/ocr/unlimited/`), which waits for the owner's OK on the model download. That trial will show whether a third engine shrinks the hand pass enough to make the edition worth doing. The page images are now cached on the PC, so it can start without new downloads.

## Method and toolchain

`python3 tools/transcribe_scan.py spec.json --cache DIR --measure DIR` at `main` 013106ce0b3, with `secondOcr` (Tesseract `eng+lat+ita`, scale 1); the run took 12 minutes. Tesseract is 5.3.4, as every earlier readGate records, built from the upstream tag with Ubuntu's 4.1.0 language data (home-infrastructure `windows/wsl/bibliotheca-setup.sh`). Checked first by re-measuring the November 23 Cassidy run record at its own commit (ff27086af79): identical.
