# Gregory the Great, Dialogues (P. W. translation, ed. Gardner, 1911): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `dialoguesofsaint00greg` (Philip Lee Warner, London, 1911), `pd-date` (first published 593), at 99.59% of 100,804 words read. The batch-03 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.26% (748 unread forms), just under the 99.5% gate. It reached the gate on the CPU: the saints' and places' names that fill the book, and a few words of the old English, were checked on the page crops (about 75 forms), which brought it to 99.59%. No vision job is required. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-dialoguesofsaint00greg.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 59 lines carry a hand fix.
3. **Checked names and words.** About 75 unread forms, nearly all the names of the saints, bishops and places and a few words of the old English translation (strooken, musick, worts, affirmeth), were checked on the page crops and kept as printed.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. The title page in large ornamental type and some black-letter headings are garbled. The names of saints, bishops and places (Sanctulus, Libertinus, Herculanus, Funda, Nonnosus and the rest) are not in the vocabulary and are filed as names after checking. The translation is of the early seventeenth century and keeps its spelling. The index is not part of the transcription. Not a manual proofread.
