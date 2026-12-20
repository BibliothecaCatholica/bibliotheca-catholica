# Hosted-text proofreading sweep, December 18, 2026

Read-only sweep of the live hosted editions (retired editions skipped; 347 live and 63 retired when re-run on December 19, 2026, 81 with candidates; the first run on December 18 covered 191 and found 72) for stray page numbers, running heads, hyphen breaks, note-mark symbols, and digits fused to words. Run `python3 docs/research/proofread-sweep-2026-12/sweep.py` to regenerate `candidates.md`.

**Nothing was changed in any hosted text.** Hosted bytes never change (PROJECT-RULES rule 16; a correction is a new `-r2` edition), and rule 12 says a frontier model never supplies transcription text: every reading must come from the OCR engines or the two-model local pass (`lfm3-vision`, `local-uncensored`) checked against the page image. So the candidates here are for the home PC to verify against the scans, then correct in `-r2` editions, batched so EPUB and PDF re-hashing happens once (see the planned mass sweep).

Notes for triage:
- `lone-number` hits in `fp-*` and `pg-*-r2` editions are mostly verse or section numbers, not page numbers; check before treating as stray.
- `symbol` hits in `ia-*` editions are often note marks, tables of contents dot leaders, or Greek and Hebrew misread as symbols (see `docs/research/gate-damage-2026-11`).
- Hyphen breaks are only listed for non-Gutenberg editions; Gutenberg files wrap by design (the reader reflows them).
- Candidate counts are not error counts.

Re-run, December 19: ten editions flagged on December 18 have since been replaced by corrected `-ocr2` or `-r2` editions from the home PC (On the Priesthood, True Devotion, Gregory's Dialogues, Devout Life, Moore's Prayer, The Resurrection of Rome, Haas, The Way of Perfection, The Thing, The Dream of Gerontius); their replacements and nine newly hosted editions are listed afresh.
