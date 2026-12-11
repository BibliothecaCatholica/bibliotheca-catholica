# Percival, The Seven Ecumenical Councils: hosting run, December 11, 2026

Owner decisions (December 11, 2026): host each council's whole section with Percival's notes and excursuses, and make Percival **one work**, "The Seven Ecumenical Councils", with each council a part. Only councils that pass the read gate are hosted; the rest are added as they pass. Measurement and scan details: `docs/research/councils-percival-2026-12/`.

## What is hosted

One edition, `ia-sevenecumenicalc00perc`, made from three separate runs of leaves of the scan (`leafRanges` in `spec-host.json`, a tool option added for this: `transcribe_scan.py` lays the runs end to end and every council keeps its own title page):

| Council | Leaves | Read rate (OCR-2 lines, 333-word list applied) |
|---|---|---|
| First Council of Nicaea | 42 to 97 | 99.64% (139 of 38,485 unread) |
| Second Council of Constantinople | 338 to 364 | 99.73% (45 of 16,642) |
| Second Council of Nicaea | 562 to 628 | 99.82% (76 of 42,565) |
| Whole edition | | **99.75%** (249 of 97,708) |

Per-council scores: `spec-measure-<council>.json`. All were re-measured on CPU from the cached OCR-2 pages: `python3 tools/transcribe_scan.py SPEC --cache DIR --unlimited-ocr --unlimited-endpoint http://127.0.0.1:9 [--measure DIR]`. The endpoint is a dead address on purpose: every leaf's Unlimited-OCR-2 output was already cached, so no OCR server runs and nothing is fetched.

## The verified words

Each list comes from a two-model pass on the owner's PC (lfm3-vision digest 2a9ed66a40a9, local-uncensored digest 518c2f4606e9): a word is accepted only where archive.org OCR, Tesseract, and both models read it the same way at every occurrence. Spot-checks against the line crops, as the rule requires (40 random words per section; Constantinople II has only 37, all checked): Nicaea II 40 of 40 right, Nicaea I 40 of 40, Constantinople II 37 of 37. The one word of Nicaea I the model list reads as "impiego" (Italian) was left out because the lexicon has no Italian list yet.

## Not hosted

- Ephesus: its spot sheet had one wrong word ("mocanons", the second half of "Nomocanons", accepted as a whole word), so by the rule none of its accepted words are applied. It needs a re-run of the pass.
- Constantinople I and Chalcedon: below the gate after the pass (99.474% and 99.487% projected).
- Constantinople III: 99.55% raw, but the Tesseract text of leaf 378 is garbled; an OCR-2 job for it is queued.

## Greek

**The Greek in Percival's notes is not checked.** The scorer counted Latin letters only. The text carries OCR-2 Greek (181 Greek tokens) and Latin-letter junk where earlier OCRs failed on Greek. The read-gate change that counts Greek and Hebrew (#260) has not landed. This PR stays a draft and must not be merged until it has and the Greek is verified.

## Not yet done

Chapter map, structure, About note, EPUB (items 1 to 6 of the publication standard); /councils/ links each hosted council to the work page, with section anchors to come with the chapter map.
