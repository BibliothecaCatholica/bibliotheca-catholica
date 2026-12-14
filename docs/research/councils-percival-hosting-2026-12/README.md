# Percival, The Seven Ecumenical Councils: hosting run, December 11, 2026

Owner decisions (December 11, 2026): host each council's whole section with Percival's notes and excursuses, and make Percival **one work**, "The Seven Ecumenical Councils", with each council a part. Only councils that pass the read gate are hosted; the rest are added as they pass. Measurement and scan details: `docs/research/councils-percival-2026-12/`.

## What is hosted

One edition, `ia-sevenecumenicalc00perc`, made from three separate runs of leaves of the scan (`leafRanges` in `spec-host.json`, a tool option added for this: `transcribe_scan.py` lays the runs end to end and every council keeps its own title page):

| Council | Leaves | Read rate (December 13, Greek counted) | Greek words |
|---|---|---|---|
| First Council of Nicaea | 42 to 97 | 99.76% (93 of 38,413 unread) | 379, all read |
| Second Council of Constantinople | 338 to 364 | 99.78% (37 of 16,619) | 41, all read |
| Second Council of Nicaea | 562 to 628 | 99.84% (69 of 42,542) | 126, all read |
| Whole edition | | **99.80%** (199 of 97,590) | **546, all read** |

The `spec-measure-<council>.json` files are the December 11 measurement, made before the gate counted Greek. To reproduce the current numbers: `python3 tools/transcribe_scan.py SPEC --cache DIR --unlimited-ocr --unlimited-endpoint http://127.0.0.1:9 [--measure DIR]`. The endpoint is a dead address on purpose: every leaf's Unlimited-OCR-2 output was already cached, so no OCR server runs and nothing is fetched.

## The verified words

Each list comes from a two-model pass on the owner's PC (lfm3-vision digest 2a9ed66a40a9, local-uncensored digest 518c2f4606e9): a word is accepted only where archive.org OCR, Tesseract, and both models read it the same way at every occurrence. Spot-checks against the line crops, as the rule requires (40 random words per section; Constantinople II has only 37, all checked): Nicaea II 40 of 40 right, Nicaea I 40 of 40, Constantinople II 37 of 37. The one word of Nicaea I the model list reads as "impiego" (Italian) was left out because the lexicon has no Italian list yet.

## Not hosted (as of December 11; see the sections below)

- Ephesus: its spot sheet had one wrong word ("mocanons", the second half of "Nomocanons", accepted as a whole word), so by the rule none of its accepted words are applied. It needs a re-run of the pass.
- Constantinople I and Chalcedon: below the gate after the pass (99.474% and 99.487% projected).
- Constantinople III: 99.55% raw, but the Tesseract text of leaf 378 is garbled; an OCR-2 job for it is queued.

## Greek (December 13, 2026)

The December 11 text kept only part of the printed Greek: the line rule preferred Latin-letter junk to unchecked Greek. All Greek in the three councils is now in the text and counted by the gate (546 words).

**Who checked.** Claude checked the words against crops of this scan's page images. No person has proofread them. The words come from the engines (Unlimited-OCR-2; Tesseract `grc`, tessdata 4.1.0; the local pair lfm3-vision and local-uncensored for three disputed forms), and `spec-host.json` records them as `handFixes` and `verifiedWords`.

**Marks set from the page image where no engine read them exactly:** ὂν, οὗτος, ἁμάρτημα, ἁμαρτήματα, and a few words put together from halves split across two lines. Treat these accents and breathings as the least certain.

**Printed forms kept as printed**, including misprints: ὀυσία, προςφέρειν, προςκύνεσις, ἑνώςεως, χρόνον.

Words that Unlimited-OCR-2 missed entirely (left as junk letters) were found by scanning the unread words and the Latin tokens beside Greek. That search is not proof that none remain.

## Dropped passages found and restored (December 13)

The archive.org OCR had no lines at all for two passages, so the December 11 text omitted them: most of footnote 2 on printed page 524 (the Meyrick book), and the italic rubric on page 542 ("refutation, and Gregory, the bishop of Neocæsarea, the Definition of the Mock Council"). Both are restored from the Unlimited-OCR-2 reading, checked on the image. The builder's remaining "run of words" warnings on leaves 339 and 563 are OCR-2 inventions on blank space ("The quick brown fox...").

## Lost headings restored (December 13, after hosting)

The builder had dropped 26 lines at the tops of pages as running heads, among them "The Nicene Creed", Canons V, VI, XVI, XVIII, and XIX, and the heading of the Seventh Council's canons. All are restored as `handFixes` with `heading`, checked on the page images, and misread headings are corrected (for example "EXCUKSUS", "THE IMPEEIAL SACRA"). The text is now 97,698 words, 197 unread (99.80%); per council 99.76%, 99.78%, 99.84%. The December 13 table above is the measurement before this.

## Constantinople I, Ephesus, and Chalcedon added (December 13)

| Council | Leaves | Read rate (Greek counted) | Greek words |
|---|---|---|---|
| First Council of Constantinople | 202 to 231 | 99.56% | 98, all read |
| Council of Ephesus | 232 to 283 | 99.74% | 180, all read |
| Council of Chalcedon | 284 to 337 | 99.66% | 191, all read |
| Whole edition, six councils | | **99.74%** (486 of 186,477 unread) | **1,021, all read** |

Claude did the checking on the page images; no person has proofread it.

- **Verified words.** The words the December 10 two-model pass accepted for these three councils were each checked again on a crop of the page, not sampled, so Ephesus's failed spot sheet ("mocanons") no longer matters: that word was left out. Six accepted words that could not be located on a crop were also left out.
- **Greek.** Every Greek word Unlimited-OCR-2 read on these leaves was checked against its line on the page; where Tesseract read it differently the image decided. Printed misprints are kept as printed.
- **Canon headings.** The builder was dropping headings such as "CANON III." as library stamps (the same short capital line on three or more pages), which a volume of several councils does by nature. The spec now sets `keepRepeatedCapitals`. A few headings at the tops of pages, and Chalcedon's Canon I (swept into a footnote), are restored with `handFixes`.

## Third Constantinople added (December 13): all seven

Leaves 366 to 395, after the Unlimited-OCR-2 run on the owner's PC: **99.56%**, all Greek read. Whole edition: **99.74%** (540 of 204,342 unread; 1,067 Greek words, all read).

Claude checked the Greek on these leaves on the page images; no person has proofread it. Printed forms are kept, including the misprints λεγσμένῳ (leaf 367) and οἰκονομκῆς (leaf 387).

## Known limits

Reading order is wrong in places where the archive.org OCR mixes the two columns, mostly in footnotes: a clause can sit out of order or a paragraph split at a page or column break. About 200 words (0.2%) remain misread.

## Not yet done

Chapter map, structure, About note (items 1 to 6 of the publication standard); /councils/ links each hosted council to the work page, with section anchors to come with the chapter map.
