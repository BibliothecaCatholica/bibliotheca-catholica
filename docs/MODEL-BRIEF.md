# MODEL BRIEF: Bibliotheca Catholica

This brief defines the operational role split and verification rules for models working on Bibliotheca Catholica. It supplements [AGENTS.md](../AGENTS.md) and [PROJECT-RULES.md](PROJECT-RULES.md); where any wording differs, those governing files and the code win.

## Role Split

- **Frontier and hosted models** perform code changes, structured data extraction, three-layer rights-fact intake, editorial QA, and documentation. They **never** supply transcription text for hosted editions (`AGENTS.md` rule 12).
- **Local Paladin vision models** (`lfm3-vision` and `local-uncensored`) propose diplomatic readings from crops of public-domain page images during hand passes. Every kept reading must pass the two-model consensus check or human spot-check against the scan image. Disagreements stay visible as `disclosedUncertain` footnotes quoting both readings.
- **OCR engines** (Archive.org positional OCR and Tesseract) supply baseline transcription text via `tools/transcribe_scan.py`, which also governs line-end hyphen rejoining and optional back-matter omissions (`omitted` in `readGate`).

## Hard Rules for All Tasks

1. **Preserve diplomatic evidence on scan crops.** When proposing readings from page images, preserve long s (`ſ`), printed `u/v` and `i/j`, ligatures (`æ`, `œ`), abbreviations, and printed spelling errors. Do not silently modernize or expand abbreviations.
2. **Keep front matter intact.** Title page, verso, copyright page, imprimatur, nihil obstat, translator's preface, and publisher's note are first-class rights and edition evidence.
3. **Never state a rights verdict in prose.** Fill the typed three-layer intake schema (`underlyingWork`, `translationLayer`, `editorialApparatus`) in `tools/rights_rule.py` (`evaluate_intake()`), which computes hostability from facts and fails closed. For US date-based eligibility, always read `pd_last_year()` from `tools/rights_rule.py` rather than repeating a fixed year.
4. **Separate unverified identifiers.** Every URL, Archive.org ID, Google Books ID, shelfmark, Denzinger number, canon number, page number, or date not directly read from a file or page image in front of you must be placed under a heading labeled `VERIFY BEFORE COMMIT`. Prefer search strings over guessed URLs.
5. **Use a Catholic reference register.** Use Catholic book names. When recommending, summarizing, or citing a Protestant edition or translation (for example, NPNF/Schaff), add one neutral sentence flagging theological slant in its preface or notes when relevant.
6. **Do not flatten historical discipline or live disputes.** When asked about historical law or devotion (for example, the 1917 Codex Iuris Canonici or pre-1970 liturgical books), answer from the text in scope without silently reconciling it to current practice; name the year and document where discipline changed. On contested historical or Eastern/Rites questions, list the claims, supporting sources, opposing sources, and what remains open, citing CCEO canons where the discipline is legal.
7. **Stop and escalate on repeated failure.** If an acceptance check fails twice, stop and report the exact failure instead of retrying silently.

## Required Provenance

Every machine-assisted translation and local vision run must record:

- model name and exact model digest (when available from Ollama)
- SHA-256 hash of the prompt template
- UTC timestamp
- source scan ID or input file path
- anomaly or QA report summary

## Acceptance Checks

- Hosted text files remain SHA-256 pinned and immutable; corrections ship as new `-r2` editions.
- No em-dashes or en-dashes in our own site copy or docs.
- Gap analysis is computed from `data/library.json` and `data/doctors.js` (for example, `python3 tools/doctor_coverage.py`), never guessed from memory.
- Rights intake records pass `tools/rights_rule.py` `intake_problems()` and `evaluate_intake()` with no `verdict` key.
