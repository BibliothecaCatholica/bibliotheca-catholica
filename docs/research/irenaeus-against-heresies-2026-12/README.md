# Irenaeus of Lyons, Against Heresies (Keble, 1872): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `fivebooksofsiren42iren` (James Parker and Co., Oxford and London, 1872), `pd-date` (first published 180), at 99.53% of 221,721 words read. The batch-03 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.37% (1,409 unread forms), under the 99.5% gate. It reached the gate on the CPU, narrowly (99.53%): a caret that the OCR put for an apostrophe or for the ligature of AE was read back as the letter (checked on 14 page crops), and the Gnostic terms and names that fill the book (Pleroma alone is 221 words) were checked on the page crops (64 forms). No vision job is required to pass the gate, but one would improve the Greek. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-fivebooksofsiren42iren.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 2458 lines carry a hand fix.
3. **Checked names and words.** 64 unread forms, mostly the Gnostic terms and names (Pleroma, Ogdoad, Achamoth, Bythos, Horos and others) and some Old Testament names, were checked on the page crops and kept as printed. The OCR's laldabaoth for the printed Ialdabaoth was not accepted.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. The Greek quotations in the notes and margins, and a few hundred lines where the margin notes run into the text, are read badly by the OCR and are left as read; they are the main candidate for a line-level vision job. The subject and scripture indexes are not part of the transcription. Not a manual proofread.
