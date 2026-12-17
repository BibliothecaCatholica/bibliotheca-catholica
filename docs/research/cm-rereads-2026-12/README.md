# Chapter-map re-reads, 2026-12-17

Eight texts rebuilt on the home PC from OCR-2 page reads (cached under ~/bibliotheca/cache/uocr), so the printed chapter headings are back for the chapter-map builder. Each is a NEW file, edition id plus -ocr2 (rename as wanted); no hosted text is touched. Tool: origin/main at 0266735c5ba, run with --unlimited-ocr (pages read from the cache, no server needed), CPU only.

| scan | new text | words | read rate | flagged paragraphs | note |
|---|---|---|---|---|---|
| OnThePriesthood | ia-OnThePriesthood-ocr2 | 45,027 | 99.96% | 10 | leaf 10 has less text than OCR-2 read |
| introductiontodefran | ia-introductiontodefran-ocr2 | 95,939 | 99.97% | 24 | leaf 19 has a run OCR-2 read that was not kept |
| dialoguesofsaint00greg | ia-dialoguesofsaint00greg-ocr2 | 100,794 | 99.58% | 199 | 14 leaves where OCR-2 read a run not kept |
| thewayofperfecti00tereuoft | ia-thewayofperfecti00tereuoft-ocr2 | 86,135 | 99.90% | 57 | leaf 298 lacks 20+ OCR-2 words |
| generallyspeakin00ches | ia-generallyspeakin00ches-r2-ocr2 | 67,461 | 99.85% | 63 | leaves 14-304, found by matching the hosted text |
| prayer00moor | ia-prayer00moor-ocr2 | 47,592 | 99.77% | 71 | leaves 5-228 |
| rightswrongsinin00haas | ia-rightswrongsinin00haas-ocr2 | 10,666 | 99.58% | 29 | leaves 3-35 |
| johnenglandameri00gran | ia-johnenglandameri00gran-ocr2 | 53,085 | 99.87% | 45 | old hand fixes dropped (their line text no longer matches OCR-2) |

Specs are the *.json files here. Generally, Prayer and Rights had no spec in the repo; their leaf ranges come from matching the hosted text on the OCR-2 pages and are unchecked on the images. These are not proofread: flagged paragraphs and the old hand fixes (England, Priesthood kept theirs) are still to do. Interior Castle and True Devotion rebuilt later (their old hand fixes had to be dropped and the jobs are requeued as gpu-cm2-castle and gpu-cm2-montfort).
