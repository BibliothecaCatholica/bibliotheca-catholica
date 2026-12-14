# Walsh, Saint Teresa of Avila: passes the read gate, December 7, 2026

**99.73%** (696 of 254,430 unread; the gate allows 1,272), up from 99.13%. **Not hosted yet** (see "Before hosting").

- **What changed:** 1,017 words added to `verifiedWords` (1,042 in all). No hand fixes, and no change to the scorer or the gate.
- **How they were read (rule 12):** two vision models on the owner's PC, `lfm3-vision` and `gemma4:12b`, each transcribed the printed line from a crop of the scan's own page image, without seeing the OCR. A word was accepted only if archive.org's OCR, Tesseract and both models read it identically, accents included, at every occurrence, and it was not a piece of a split word. Digests are in the run record.
- **Spot-check:** 40 accepted words drawn at random were checked by Claude on the page crops: all 40 right. This is a sample, not a reading of all 1,017: with no errors in 40, an error rate of a few percent among the accepted words cannot be ruled out. An earlier one-model rule got 38 of 40 (a lost accent and a half word), which is why a second model is required.
- **Model test:** on 159 lines from four scans checked by eye, right / wrong / declined: `lfm3-vision` 154 / 3 / 2, `gemma4:12b` 149 / 9 / 1.
- **Language lists:** the new words are filed in `tools/lexicon/sources/languages.json`. The filing was done by `gemma4:12b` and was not checked word by word; it has no part in the score.

## Blocked: printed page 1 is not in the scan (December 13, 2026)

**Not hosted, and not to be hosted from this scan.** `saintteresaofavi00wals` goes from the half title straight to printed page 2, which opens mid-sentence, so the first page of Chapter I is missing. The Internet Archive's page list and OCR both show this. A complete scan of the 1943 printing, or a photograph of page 1 from a copy, is needed; no words may be taken from another edition.

Also measured: with the cached Unlimited-OCR-2 reading, 99.59% before any hand work, and 99.77% with the accent and n-tilde fixes saved in `accent-fixes.json`.

Still to do once page 1 is found: the drop-capital first letter of each chapter opening, the Chapter VI opening line, the title page debris, the garbled table of contents, running heads left in the text, and the rest of the page-continuity check (two extra unnumbered leaves before printed pages 147, 307 and 467 look like plates; confirm).

## Before hosting

- The 696 unread words include real misreads, above all ñ read as "fi" (Dofia for Doña). These need hand fixes.
- The front matter, the chapter openings, and OCR debris the scorer doesn't count still need the full pass that Fichter got (#164).
- Follow-up on the scorer itself, not changed here: it never checks a word containing an accented letter, or an unknown hyphenated word. This book has about 560 such words; counted as unread, the score would still be above the gate (about 99.5%).

---

## Earlier: partial hand pass, November 23, 2026

Round 7, Job W. At that date the book was below the 99.5% read gate. The spec is `spec.json` (leaves 10–609, with the index on pages 585–592 left out, and Tesseract per line). The method record and every remaining unread form are in `ia-saintteresaofavi00wals.json`.

- **Score:** 98.82% → **99.13%** (2,224 of 254,432 unread; the gate allows 1,272). **952 words are still to read.**
- **This pass:** the #159 contact sheet's word-level crops of 25 forms (776 occurrences) were checked against this scan's page images. All are printed as read and are now in `verifiedWords`:
  - names and places: Silverio, Sevilla, Mariano, Stanbrook, Rubeo, Escorial, Beas, Castilla, Duruelo, Tostado, Ormaneto, Bartolomé, Casilda, Zugasti, Cobos, Sega, Caravaca, Teresita;
  - Spanish titles and words: Fundaciones, Epistolario, Provisor, maravedis, patio, Camino, Corregidor.
- **Next:**
  1. **ñ misread as "fi".** The OCR reads ñ as "fi" throughout: Dofia (Doña, 152 lines), Bafiez (Báñez), Sefior (Señor), Donia. Each is a hand fix per line against the image, and the forms also need checking.
  2. **Line-break fragments.** "ity", "astery", "munity", and "esa" come from line-end hyphens the OCR split. They are checked on the image like any other form.
  3. **The long tail.** About 1,400 more distinct forms remain, mostly Spanish names and quotations. The contact sheet's lexicon now proposes candidates for those seen in Fichter, Meyer, and earlier books.
- The front matter, the chapter openings, and OCR debris the scorer doesn't count still need the full pass that Fichter got (#164) before hosting.
