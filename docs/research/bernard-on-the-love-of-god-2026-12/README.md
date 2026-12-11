# Bernard of Clairvaux, On the Love of God (Patmore, 1884): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `saintbernardlove00bernuoft` (Burns and Oates, London, 1884 (second edition)), `pd-date` (first published 1126), at 99.92% of 47,335 words read. The batch-03 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.88% (56 unread forms), already past the 99.5% gate, so this hosting pass was about the largest unread forms. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-saintbernardlove00bernuoft.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 10 lines carry a hand fix.
3. **Checked names and words.** The unread English words (edifies, imbruted, sherds, begrudgingly, lowlihead, pasturest, metest and others) were checked on the page crops and kept as printed. 17 forms. Hortu is an OCR remnant of a black-letter heading and was not accepted.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. The black-letter headings in the second part of the book (page headings and rosary titles) are read by the OCR as strings of letters and digits (for example 33Ie00eti); about 25 such tokens remain unread. They are left as read because only a reading by a vision model or a person can replace them. Not a manual proofread.
