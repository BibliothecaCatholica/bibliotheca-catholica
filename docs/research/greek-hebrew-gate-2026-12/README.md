# Greek and Hebrew in the read gate (December 11, 2026)

Owner decision: the 99.5% read gate must cover Greek, Hebrew and other scripturally relevant scripts, not only the Latin alphabet. Latin-language words already count because they use the Latin alphabet.

## What changed in the scorer

- `WORD` still matches only the Latin alphabet. New `SCRIPTS` patterns match Greek (monotonic and polytonic) and Hebrew (consonants with points and cantillation; the maqaf ends a word). Syriac and Coptic: **not added**. None appears in any hosted text (checked all 157 files in `data/texts`) or in any measured held text; a row in `SCRIPTS` adds one when a text needs it.
- Greek and Hebrew words are in `words` and, when unread, in `unknownWords` and `flagged`. `readGate.scripts` gives words, unread and rate for `latin`, `grc`, `heb`.
- A line of Greek or Hebrew is no longer dropped by `body()` as noise (it had no two Latin letters).
- Second-OCR line choice (`unread()`) counts unchecked Greek and Hebrew as unread, so an engine is not preferred for producing Greek it did not get checked.
- `python3 tools/transcribe_scan.py x --rescore` scores every hosted scan record again (CPU, no network); output in `rescore-hosted.jsonl`. `tests/test_transcribed_scans.py` now fails if any hosted record fails the new gate.

## Design choice for the owner: overall or each script

Recommended: **each script on its own, and the whole text** (`SCRIPT_GATE = 'each'`, the default in this PR). Why: Greek is a tiny share of a book. A 100,000-word book with 200 Greek words, all misread, scores 99.80% overall and passes while every Greek word is wrong. With `each`, a script in the text must itself reach 99.5%; for a handful of Greek words that means every one is checked on the page image, which is minutes of work and is what the hand pass already does (Butler's *Eulalia* and Meyer have 2 Greek words each, all checked). Switch: set `SCRIPT_GATE = 'overall'`; nothing else changes.

## How a Greek or Hebrew word counts as read

1. In `verifiedWords`, or in the reading of a `handFixes` entry (both are checked on the page image of the same scan).
2. A `foreignWords` language `grc` or `heb` with the existing 10% sample rule (min 30).
3. It occurs in the proofread hosted texts (the scorer's vocabulary now includes their Greek and Hebrew words, compared as NFC, lower case, one sigma, accents and points kept). Today that vocabulary is small: about 350 Greek tokens (Gutenberg texts) and no Hebrew.

**Proposals, nothing fetched, each needing the owner's approval:** a larger Greek vocabulary from the Greek New Testament and Septuagint (for example the SBLGNT, or Rahlfs' LXX text from a public-domain edition) and a Hebrew vocabulary from the Westminster Leningrad Codex. They would let common biblical words count as read without a page check, but any source and any download is the owner's decision; rights and edition of each must be checked first. Until then every Greek and Hebrew word is checked on the image.

## OCR engines

- **Archive.org's OCR does not output Greek at all**: Percival's whole djvu.xml has 0 Greek letters; Greek comes out as Latin letters and symbols (hosted Furfey, leaf 176: "yvxwós dv0pozos" for ψυχικὸς ἄνθρωπος).
- **Tesseract here has `deu eng fra ita lat osd` only** (WSL). Greek needs `grc` (and `ell`), Hebrew `heb`: a download of the tessdata files (a few MB each, from the Tesseract project's tessdata repository). **Proposed, not fetched.**
- **OCR-2 (Unlimited-OCR-2) reads polytonic Greek.** Its cached outputs (already run, no GPU needed to look): Percival 142 of 286 cached pages, 1,006 Greek words (e.g. γεννηθέντα, ὁμοούσιον, ἀγένητος); Furfey 11 words on 6 pages; Reeves 21; Schroeder 6; no Hebrew anywhere. Spot check against the page image: Furfey leaf 176 reads "ψυχικὸς ἄνθρωπος", matching the print. OCR-2's Greek still counts as unread until a person checks it; its accuracy over a whole page is not measured here. I did not start the OCR-2 server or queue a job: the cached outputs answer the question. A full Greek accuracy measure on Percival's notes is a job for the runner when the GPU is free.

## Impact on hosted works (CPU re-score)

`rescore-hosted.jsonl` covers all 26 hosted scan records with a text and a score. **None drops below the gate on the text as hosted.** Reason: the hosted text contains Greek script in only two editions (Butler's *Eulalia*, 2 words; Meyer, 2 words), and every one was checked by hand (hand fixes or verified words): both stay at 100.00% and 99.98%. Counting the script changes no hosted score.

The real exposure is not visible in the hosted text: archive.org's OCR turns Greek into Latin-looking junk, which the gate scored as Latin words. Where OCR-2's cache exists I compared:

| Hosted work | Greek words per OCR-2 | Effect |
|---|---|---|
| Furfey, *The Mystery of Iniquity* (99.52%, 282 of 58,909 unread; allowed 294) | 11 on leaves 90, 91, 176, 184, 187, 189 | The hosted text prints them as junk ("zAovovos", "rrovovor", "zévytes", "yvxwós dv0pozos"). Some are flagged, some (zévytes, yvxwós) were counted as read. With the Greek correct but unchecked the overall rate is 99.50% to 99.51%, on the edge; under `each` the Greek script is at 0% until the 11 words are checked. **The hosted Furfey text prints wrong Greek today.** |
| Fichter, Grant, Cassidy | 0 | no change |
| Walsh *Teresa*, Huber (not hosted) | 0 | no change |

For the other hosted scans (Chesterton, Gilbert, Haas, Moore, Walsh *High Points*, and the rest) no OCR-2 output is cached, so whether their scans carry Greek is **unknown from the CPU alone**. Proposal: have the runner OCR-2 those scans (GPU, after Kraken) and count Greek and Hebrew in the result; that is the only reliable detector. Percival and Schroeder are not hosted; the councils scope (English canons, no notes) leaves Percival's Greek out of the text, but if notes are ever hosted, 1,006 Greek words need checking.

Decisions the owner has: `each` or `overall`; whether the hosted Furfey Greek is corrected and verified (11 words), or the text is held; approval of the OCR-2 sweep of the other hosted scans; and approval of any Greek or Hebrew vocabulary source and of the `grc`/`heb` tessdata download. Hosted status is unchanged by this PR.

## Method for the councils-hosting session (Percival's notes)

Use `foreignWords` `grc` for Greek in script: take OCR-2's Greek for the note lines (archive.org's has none), list the distinct forms, draw the sample with `--sample`, check it on the page images, and record any wrong form; or put checked words in `verifiedWords`. The score then reports Greek separately in `readGate.scripts.grc`.
