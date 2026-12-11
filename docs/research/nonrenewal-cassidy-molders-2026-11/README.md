

## Local-model words added, December 11, 2026

**99.89%** (44 of 41,562 unread; the gate allows 207), measured on CPU with the cached OCR from the runner. This spec already carried 100 hand fixes and 38 checked words, so the figure is not comparable with the runner's no-hand-fix projection (99.19% to 99.70%). The text on the site is unchanged.

- **What changed:** 118 words added to `verifiedWords` (148 accepted; the rest were already there). No hand fixes, and no change to the scorer or the gate.
- **How they were read (rule 12):** two vision models on the owner's PC, `lfm3-vision` and `local-uncensored` (Qwen 3.5 9B, no tools), each transcribed the printed line from a crop of the scan's own page image, without seeing the OCR. A word was accepted only if archive.org's OCR, Tesseract and both models read it identically, accents included, at every occurrence, and it was not a piece of a split word. Digests are in the run record (`localModelReadings`). The runner proposed the words; nothing was applied until the spot-check.
- **Spot-check:** 40 accepted words drawn at random were checked by Claude on the page crops: all 40 right. This is a sample, not a reading of all 148.
- **Language lists:** the new words are filed in `tools/lexicon/sources/languages.json`, by hand this time (names, German, French, Italian, English, and Latin for the rest). It has no part in the score.
