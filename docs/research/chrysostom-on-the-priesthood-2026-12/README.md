# John Chrysostom, On the Priesthood (Cowper, 1866): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `OnThePriesthood` (Williams and Norgate, London and Edinburgh, 1866), `pd-date` (first published 390), at 99.96% of 45,027 words read. The batch-03 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.81% (88 unread forms), already past the 99.5% gate, so this hosting pass was about the Google watermark lines and the largest unread forms. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-OnThePriesthood.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 106 lines carry a hand fix.
3. **Checked names and words.** The largest unread forms (Gehenna, cautery, forewarn, the names of earlier translators Hohler and Hollier, and some rarer English words) were checked on the page crops and kept as printed. 22 forms. The OCR's Bonce for the printed Bunce was not accepted.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. The scan is a Google Books copy; the Digitized by Google lines were deleted. Cowper's marginal Scripture references and the few notes are kept inline or as [Note: ...] paragraphs. Greek words in the notes are read badly by the OCR. Not a manual proofread.
