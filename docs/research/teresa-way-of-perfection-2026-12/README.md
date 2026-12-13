# Teresa of Avila, The Way of Perfection (Stanbrook, revised by Zimmerman): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `thewayofperfecti00tereuoft` (Thomas Baker, London, 1919 (second edition)), `pd-date` (first published 1583), at 99.90% of 86,161 words read. The batch-02 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.77% (197 unread forms), already past the 99.5% gate, so this hosting pass was about debris and the largest unread forms. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-thewayofperfecti00tereuoft.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 33 lines carry a hand fix.
3. **Checked names and words.** The largest unread forms (Escorial, the printed abbreviation Excl., Paymaster, Vicaress, and the names and Spanish and Latin words in the editor's notes) were checked on the page crops and kept as printed. 17 forms.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. The printed footnotes are many (cross-references to Teresa's other works, and Spanish and Latin citations) and are kept as [Note: ...] paragraphs. The index (leaves 308 to 312) is not part of the transcription. Drop capitals at chapter openings are sometimes lost. Not a manual proofread.
