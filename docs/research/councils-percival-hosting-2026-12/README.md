# Percival, The Seven Ecumenical Councils: hosting runs, December 11, 2026

The owner chose (December 11, 2026) to host each council's whole section from Percival's volume, with his notes and excursuses, not the canons alone. Measurement and scan details: `docs/research/councils-percival-2026-12/`.

## Nicaea II (leaves 562 to 628)

- Run: `python3 tools/transcribe_scan.py spec-nicaea-ii.json --cache DIR --unlimited-ocr --unlimited-endpoint http://127.0.0.1:9`. The endpoint is a dead address on purpose: every leaf's Unlimited-OCR-2 output was already in the cache from the GPU measurement, so no OCR server runs and nothing is fetched.
- Raw read rate with OCR-2 lines: 99.39%. After 109 verified words: **99.82%** (42,565 words, 76 unread), re-measured on CPU.
- The 109 words come from a two-model pass on the owner's PC (lfm3-vision digest 2a9ed66a40a9, local-uncensored digest 518c2f4606e9), kept only where archive.org OCR, Tesseract, and both models read the word the same way at every occurrence. Forty of them, drawn at random, were checked by hand against the line crops: 40 of 40 right.
- **Greek is not checked.** The scorer counted Latin letters only, and the hosted text still has Greek in Percival's notes (OCR-2 Greek and Latin-letter junk where the older OCRs failed). The read-gate change that counts Greek (branch `feat/read-gate-greek-hebrew`) has not landed. This PR must not be merged until it has, and the Greek is verified.
- Not yet done for this edition: chapter map, structure, About note, EPUB (the standard's items 1 to 6).
