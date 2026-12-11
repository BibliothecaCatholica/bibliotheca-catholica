# Francis de Sales, Introduction to a Devout Life: read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `introductiontodefran` (F. Pustet & Co., undated (catalogue [190-?])), `pd-date` (first published 1609), at 99.97% of 95,940 words read. The batch-01 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.89% (106 unread forms), already past the 99.5% gate. This record is the hosting pass that followed. It used the CPU and the local text model only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-introductiontodefran.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 157 lines carry a hand fix.
3. **Local model proposals, each checked on the page crop.** The unread forms were sent to the local text model (gemma4-agent, ask-local) in chunks; every proposal was looked at on the page crop and kept only where the crop showed that reading. Most were refused (the model "corrected" names and printed spellings that the crop showed as printed).
4. **Checked names and words.** 61 forms the vocabulary did not know (names, Latin, Spanish, old spellings) were checked on the crops and kept as printed.
5. **Notes and headings.** 2 keep marks (`ocr` equal to `reading`) stop the footnote splitter from swallowing body text, chapter headings or chapter summaries.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, tokens with hyphens or symbols, or words lost to a large initial capital. The title page as transcribed names no translator and no year. The drop capitals that open chapters are often lost or misread by the OCR (the text shows openings such as "SASLTHOUGH" and "WT is said"), and a few lines carry a misread that spells a real word ("Son" where the page has the end of "devo-tion"). The scorer cannot see those; lines were fixed only where the debris scan or the unread-form check flagged them. Not a manual proofread.
