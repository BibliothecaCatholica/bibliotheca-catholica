# John of the Cross, The Ascent of Mount Carmel (Lewis, Zimmerman): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `ascentofmountcar00johnuoft` (Thomas Baker, London, 1922 (fourth impression)), `pd-date` (first published 1618), at 99.89% of 113,966 words read. The batch-02 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.69% (346 unread forms), already past the 99.5% gate, so this hosting pass was about debris and the largest unread forms. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-ascentofmountcar00johnuoft.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 281 lines carry a hand fix.
3. **Checked names and words.** The largest unread forms (the place names of the prefatory essay, the biblical names Nadab, Abiu and Jethro, the English word cognisable, and the titles in the notes) were checked on the page crops and kept as printed. 21 forms.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. The rule lines above the footnotes and some strips of the page margin were read by the OCR as strings of two or three letters ("ee", "eee"); 100 such lines were deleted or trimmed, 87 of them whole lines. The printed footnotes are kept as [Note: ...] paragraphs. The scriptural and subject indexes (leaves 412 to 423) are not part of the transcription. One footnote cites a Spanish title as "musticismo", the OCR's misreading of "misticismo"; it is left unread. Not a manual proofread.
