# Louis-Marie Grignion de Montfort, A Treatise on the True Devotion to the Blessed Virgin (Faber, 1863): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `bub_gb_OccCAAAAQAAJ` (Burns and Lambert, London, 1863), `pd-date` (first published 1843), at 99.60% of 48,864 words read. The batch-02 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.28% (354 unread forms), under the 99.5% gate. It reached the gate on the CPU: deleting the 185 Google watermark lines ("Digitized by Google", one on most pages) and checking about 110 Latin and English forms on the page crops brought it to 99.60%. No vision job is required. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-bub_gb_OccCAAAAQAAJ.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 394 lines carry a hand fix.
3. **Checked names and words.** About 110 unread forms, nearly all Latin words in the quotations and a few names (Grignon, Amboise, Blain, Odilon, Phalacius), were looked at on the page crops, one crop each, and kept as printed. Forms the page prints differently (with æ or œ, or another spelling such as Gueric, Bonaventure, effluant) were not accepted.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. The title page and table of contents are in large display type that the OCR read as garbage (for example "LOmS-HAEEB, GBI6N0N JIE MONTFOBT"); they are left as read, and are a candidate for a line-level vision job. The ligatures æ and œ in the Latin quotations were read as "ie" or "CE" (gratie for gratiae, CEcolampadius for Oecolampadius); forms that differ from the page that way were not accepted as verified and are still counted unread. Not a manual proofread.
