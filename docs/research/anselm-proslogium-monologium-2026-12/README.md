# Anselm of Canterbury, Proslogium, Monologium, Gaunilo and Cur Deus Homo (Deane): read-gate measurement and hand pass, December 11, 2026

Hosted on December 11, 2026 from the Internet Archive scan `stanselmeproslog00anseuoft` (Open Court Publishing Co., Chicago, 1903), `pd-date` (first published 1078), at 99.92% of 95,692 words read. The batch-02 measurement on Unlimited-OCR-2 (cached by the runner) scored 99.61% (376 unread forms), already past the 99.5% gate, so this hosting pass was about debris and the largest unread forms, not about reaching the gate. This record is the hosting pass. It used the CPU only; no GPU lock was taken.

## What was done

1. The cached OCR-2 lines were combined with the archive.org OCR and Tesseract by the usual per-line rule (`tools/transcribe_scan.py`, spec in `spec.json`, run record `ia-stanselmeproslog00anseuoft.json`).
2. **Debris.** A scan of the chosen lines for `^`, `*`, `|`, `[ ]`, `{ }`, `_`, digits inside words and ornament rows. Rules applied only where a sample of crops had been checked: a `^` or `{` inside a word is dropped or read as the letter it replaced, and a token made only of ornament marks is dropped. 48 lines carry a hand fix.
3. **Checked names and words.** The largest unread forms (the interlocutor Boso, the titles, Gaunilo and Gaunilon, and a few English words) were checked on the page crops and kept as printed. 14 forms.

## What the read rate does not show

The read gate counts words the vocabulary does not know. It does not see a misread that spells another real word, or words lost to a large initial capital. Some pages of the scan carry pencil and ink strikes through the printed lines (leaves 48 and 49, and 80 to 82 especially). The OCR read those lines as strings of symbols and letters (for example "Tn'tri i>nrttn?r" where the page prints "another,"). The page crops show the print is legible; the lines were left as the OCR gave them because only a reading by a vision model or a person, not by Claude, can replace them. They are a candidate for a line-level vision job. The first paragraph also begins with a drop capital read as debris ("rT^HE"). Not a manual proofread.
