# Ayscough, Faustula: read-gate measurement and hand pass, December 6, 2026

Hosted (December 11, 2026) from the Cornell scan `cu31924013588847` at 100.00%, `pd-date`. The raw OCR was below the 99.5% read gate; after the hand pass below and the full pass at the end of this file, the scan reads 100.00%. This records the first measurement of the HOLDS row "Faustula (John Ayscough, 1912)", which was blocked because the cloud environment could not reach archive.org's file servers. It was run on the owner's PC (WSL Ubuntu), which reaches them.

## The scans

Both dated scans are the same printing: New York, Cincinnati, and Chicago: Benziger Brothers, "Copyright, 1912, by Benziger Brothers" (the title and copyright leaves, 6 and 7). Neither is lending-restricted. The basis would be `pd-date` (first published 1912).

| Scan | Copy | Leaves scored | Raw score with Tesseract per line | Unread | Words still to read for 99.5% | Distinct unread forms | Lines from Tesseract |
|---|---|---|---|---|---|---|---|
| `cu31924013588847` | Cornell University Library | 4 to 437 | **98.51%** | 1,290 of 86,652 | 857 | 218 | 568 of 11,996 |
| `faustulanad34000aysc` | Boston Public Library | 4 to 437 | 98.50% | 1,300 of 86,783 | 867 | 219 | 533 of 12,060 |

- Leaves 4 to 437 run from the half title through the last page of the story (page 434): half title, title page, copyright page, dedication, and both parts. Nothing is omitted. The Cornell copy's leaves 438 to 450 are Benziger's catalogue of other books, which is not part of this book and lies outside the scored range.
- **Proposed source: `cu31924013588847` (Cornell).** It scores slightly higher, and its OCR reads the running heads and the copyright line more cleanly.
- `spec.json` is the measured spec; `ia-cu31924013588847.json` and `ia-faustulanad34000aysc.json` are the run records (method and every unread form).

## What the gap is made of

The unread forms are almost all the novel's own Roman names, which the library's vocabulary does not know: Faustula (428), Clodia (81), Tacita (55), Acilia (54), Maltro (47), Accia (42), Domnio (40), Vestalis (28), Tullia (27), Dirce (26), Livia (19), and so on. Only 218 distinct forms stand between the raw OCR and the gate, so the hand pass is small: verify those names on this scan's page images (`verifiedWords`), then hand-fix the remaining misreads.

## Hand pass on `cu31924013588847`, December 6, 2026: 100.00%

After the hand pass the Cornell scan reads **100.00%** (0 unread of 86,592 words), with 160 `verifiedWords` and 39 `handFixes`. `spec.json` now carries those decisions; the run record is `hand-pass/ia-cu31924013588847.json`.

How it was done:

1. `tools/lexicon/contact_sheet.py` cropped every one of the 1,290 unread occurrences from this scan's own page images (43 sheets). Every crop was looked at; no lexicon candidate was taken without that.
2. 140 forms were printed exactly as read: the novel's names (Faustula, Clodia, Tacita, Acilia, Maltro, Accia, Domnio...), Latin and Roman terms (Vestalis, Olibanum, Suggestum, tablinium, catenatos, morituri...), and ordinary English the vocabulary lacks (toadies, marshmallow, weazened, puling...). Three are the printer's own spellings and are kept as printed: *talbrium* (leaf 154), *Arimlustrium* (leaf 16) and *Memorice* (leaf 278).
3. With those names verified, Tesseract's line wins on many more lines (602 of 11,996 in the final run, up from 568), and most misreads disappear on their own. The 53 left were all misreads already marked on the sheets: broken *ll* and *li* (TuUia, MeliUa, wiU, deUberately), the *æ* and *œ* ligatures (Vestse for Vestæ, pupce for pupæ, Mcesia for Mœsia, iEneas for Æneas), small capitals on the copyright line, and words split by the OCR (uncomf ortahle, Pr£ef ect). Each fix changes only the misread words of that line, as the crop shows them.
4. The 20 readings those fixes introduce (Vestæ, pupæ, Melilla, suffibulum, Faustulizes...) were added to `verifiedWords`, since each was checked on the crop.

The read gate only counts words it does not know. Real-word misreads (one was *sold* for *solâ* on leaf 365, now fixed) and OCR debris are left to the full pass.

## Full pass, December 11, 2026

The gate does not see real-word misreads, tokens with symbols or hyphens, or debris, so the first 100.00% still hid them. The pass that followed (400 `handFixes` and 179 `verifiedWords` in all, up from 39 and 160):

1. **Chapter headings.** The transcriber dropped 44 of the 47 "CHAPTER N" lines as running heads (each is the first line of its page). 47 keep marks (`ocr` equal to `reading`, `heading: true`) keep them, and make each a paragraph of its own. The text has the three parts (First, Second, Third) and 47 chapters.
2. **Debris.** A scan of the OCR for `^`, `*`, `|`, `[ ]`, `_`, digits inside words, `l`/`ll` read as `U` (`aU`, `feU`, `stiU`), mid-word capitals and odd hyphens found 219 lines. A `^` that follows a dash is OCR noise: 16 of 16 sampled crops, and the rule was applied only to that pattern. Other carets stood for a comma or a letter (`love^ he must` is `love, he must.`; `ask^d` is `asked`) and were read one by one. The `U` rule replaces `U` by `ll`, `il` or `li` only where the result is a word that occurs at least 10 times in the proofread vocabulary: 16 of 16 sampled crops were right.
3. **Real-word misreads and stray spaces.** `windows\ai\ask-local.ps1` (gemma4-agent, on the owner's GPU) read the generated text in 52 chunks of about 9.5 KB and listed suspected errors with their line numbers: **52 calls, 141,762 tokens in and 67,962 out** (one earlier attempt with 36 KB chunks degenerated into repetition and was discarded: 1 call, 12,856 in, 16,384 out). Its 89 suggestions on located lines were each checked on the page crop: 68 were right and were applied; 18 were wrong or not printed that way (for example *Constantine* for *Emperor*, *me:* for *us:*, *Faustulizes* for *Faustulises*, *serv'es* for *serves*) and were refused, keeping only the debris removal; 3 deleted debris (a page number read as `21T`, a page number read as `3S9`, a printer's line read as `RETIRED TO BEITZAUB BROTHERS`). The model suggested no reading that was applied without a crop check.
4. **Names at line ends.** Names the vocabulary did not know (Clo-dia, Glabrio, Olibanum...) were left hyphenated by the transcriber where a line ended in the middle of them. The new spec key `rejoinVerified` (off by default, so no pinned text changes) lets a `verifiedWords` entry count as known when a line-end hyphen is resolved, and the names were joined. A test covers it.
5. **Hand fixes read on the crops.** 55 more lines (the compounds `fellow-poet` and `hare-lip`, `suffibulum`, `Præfect`, `Vestæ`, opening quotes the OCR read as `*`, `!` read as `1`, the broken words `intel-ligent`, `dis-mounted`, `con-founded`, `bid-ding`, `Tul-lius`...) were put on contact sheets, 18 crops to a sheet; eight proposals were corrected on the crop (for example the comma that `^` stood for, and *Vestæ* for *Vesta*), and every reading applied matches the page.

After the pass the text scan finds no `^`, no mid-word capital, no `|` or `[ ]` outside the header note, and no `1` for `!`.

**What it still leaves.** The first words of four chapter openings were set as a large capital or in small capitals and the OCR dropped them (XXII "HE Vestalis Maxima" for *The*, XXIII, which begins "first impressions of the Vestals" for *Faustula's*, XXXIV "s the Atrium Veste" for *As*, and in chapter VI the "A 8" the OCR read for *As* was repaired). No wording was supplied from outside the scan, so these four are left as the OCR has them and are the first thing a vision pass should read. *Tanaguil* is kept as the OCR reads it; the crop does not settle whether the print is *Tanaquil*. The read gate is still a floor: no one has proofread the 86,548 words.

## Next

1. A vision pass (LFM3 plus Qwen, rule 12) on the page images for the four chapter openings and any real-word misread the gemma pass missed.
2. A chapter map (`tools/draft_text_map.py`), then structured text, chapter pages, EPUB and print (PUBLICATION-STANDARD items 1 to 6). Faustula is hosted as the other scan editions are: items 7 to 10 only.

## Method and toolchain

`python3 tools/transcribe_scan.py spec.json --cache DIR --measure DIR` at `main` 013106ce0b3, with `secondOcr` (Tesseract `eng+lat+ita`, page images at scale 1) and no hand fixes or verified words for the raw scores; the hand-pass run uses the decisions in `spec.json`. Tesseract is 5.3.4, the version every earlier readGate records, built from the upstream tag with Ubuntu's 4.1.0 language data (home-infrastructure `windows/wsl/bibliotheca-setup.sh`). As a check, the November 23 Cassidy run record (`docs/research/read-gate-2026-11/tesseract/ia-moldersofmedieva00cass.json`) was re-measured on this PC at the commit that made it (ff27086af79): the words, unread count, line choices, and every unread form came out identical.
