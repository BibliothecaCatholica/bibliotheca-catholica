# Grant, John England, American Christopher: local-model words, December 11, 2026

The spec is `spec.json` (the November hand pass) and the run record is `ia-johnenglandameri00gran.json`.

## Local-model words added, December 11, 2026

**99.97%** (17 of 53,063 unread; the gate allows 265), up from 99.66% (178 unread). This book was already hosted; the change only records more printed words as read.

- **What changed:** 144 words added to `verifiedWords` (178 accepted; the rest were already there). No hand fixes, and no change to the scorer or the gate. The text on the site is unchanged.
- **How they were read (rule 12):** two vision models on the owner's PC, `lfm3-vision` and `local-uncensored` (Qwen 3.5 9B, no tools), each transcribed the printed line from a crop of the scan's own page image, without seeing the OCR. A word was accepted only if archive.org's OCR, Tesseract and both models read it identically, accents included, at every occurrence, and it was not a piece of a split word. Digests are in the run record (`localModelReadings`). The job ran on the bibliotheca-jobs runner on December 10 and proposed the words; nothing was applied until the spot-check.
- **Spot-check:** 40 accepted words drawn at random were checked by Claude on the page crops: all 40 right. This is a sample, not a reading of all 178.
- **Model choice:** see `docs/research/vision-model-comparison-2026-12/`.
- **Language lists:** the new words are filed in `tools/lexicon/sources/languages.json` (a new `italian` list was added). The filing was done by `gemma4-agent` and was not checked word by word, apart from a few corrections by hand (Latin words it called Spanish, Italian or French; Dutch words are filed under `german`). It has no part in the score.

