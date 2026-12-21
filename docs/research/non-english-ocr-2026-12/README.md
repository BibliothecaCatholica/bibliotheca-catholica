# Non-English OCR: language and era hints, second reader (December 21, 2026)

For the PC runner. Owner (Micah, Dec 21): non-English reads are paused until this is in; resume after the period-list PR merges (`git pull` first).

## 1. Score with the period lists (no flags needed)
`tools/lang/<es|fr|it|de|pt>-period.txt` are committed, so `tools/transcribe_scan.py` uses them in CI and on the PC. Keep `--hunspell` on the PC (local dictionaries) too: a word is read if the period list or Hunspell has it, in a passage detected as that language. Held-out books: Hunspell alone 79 to 95%, with lists 96 to 99% (tools/lang/SOURCES.md). Expect OCR scores above the old 67 to 86%; the rest is real misreads, which rule 13 still has checked against the page image. Do not shrink the all-unread-words page check below what rule 13 says: it now covers far fewer words, which is where the 3 hours go.

## 2. Hints per book (set in each job spec)
| lang | Tesseract `langs` | era notes the second reader and any prompt should carry |
|---|---|---|
| fra | `fra` (+`lat`) | long s (ſ) only before 1800; accents on capitals; guillemets « »; ligatures œ æ |
| deu | `deu` (+`lat`); pre-1930 Fraktur printings: `frk` (or `deu_latf`/`Fraktur` model) | Fraktur vs Antiqua: check the title page; ß, ä ö ü; old spellings Theil, seyn, Thun, Muth |
| ita | `ita` (+`lat`) | accents grave on è à ì ò ù; apostrophes; old ajuto/avea forms |
| spa | `spa` (+`lat`) | ¿ ¡ ñ; old accents on monosyllables (dió, fué, á, ó); 1700s: ſ, x for j |
| por | `por` (+`lat`) | ã õ ç; old ph th ch; hyphenated clitics (dá-se) |
Add `lat` because every book quotes Latin. State the language and printing year in the job's `ocrHints` (`{"lang":"spa","year":1911,"script":"antiqua"}`) so the runner picks the model and the lists; the scorer takes the language from the passage, not the hint.

## 3. LightOnOCR-3 as second reader on hard pages
1. First pass as today (archive.org OCR default, local model/Tesseract with the hinted langs).
2. Per page, count the words neither the period list nor Hunspell reads. Pages with an unread rate above 2%, or fewer than 60 words (plates, headings), go to LightOnOCR-3 (vLLM on the PC, 8 concurrent) with the page image only; no prompt text from the first read.
3. Merge line by line with `choose_lines` (engine `lighton`): keep the line with more read words; ties keep the first read. Log which engine won per page in `readGate` (`secondOcr: {"engine":"lighton-3","pages":N}`).
4. Never let a model supply words it cannot see: a line the second reader changes by more than 40% of its characters stays unread for the page check.

## 4. Order for the paused queue
Re-score the 13 front-of-queue books with the new lists before any page check; only books still under 99.5% need pages checked, and only for the words still unread. Report old and new scores per book to the coordinator.
