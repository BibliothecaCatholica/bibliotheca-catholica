# Parallel-text schema: passage-aligned, language-keyed, provenance-first

Status: proposal and prototype (November 30, 2026). Nothing here is hosted or published; the pipeline writes to `.ingest/` (gitignored), never to `data/`. Hosting any text still follows [PROJECT-RULES](../PROJECT-RULES.md) rule 1 and the owner decisions in [OPERATIONS](../OPERATIONS.md#owner-decisions).

- JSON Schema: [`tools/ingest/schema/parallel-text.schema.json`](../../tools/ingest/schema/parallel-text.schema.json) (2020-12)
- Validator the pipeline runs: `problems()` in [`tools/ingest/schema.py`](../../tools/ingest/schema.py) (stdlib only; `tests/test_ingest_schema.py` keeps it and the JSON Schema in step)
- Example payload: [`tools/ingest/schema/example-john-1.json`](../../tools/ingest/schema/example-john-1.json) (John 1:1-2 in Greek, Latin, and English, aligned; its provenance is marked `example`, not a real revision)

## Model

```
work  (bible.john, augustine.confessiones)        language-independent
 └─ witness  (one edition or translation, one language)   = one passage-set file
     ├─ provenance        file-level: source, revision, SHA-256, license tier, gate decision
     ├─ passages[]        ref, display_text, normalized_text, sha256  (optional per-passage provenance)
     └─ alignments[]      source_passage_id <-> translation_passage_id, method, confidence
```

One file per witness keeps provenance whole: a file's bytes, checksum, and license are one unit, and only a witness the gate admitted is ever written, so a non-commercial or held source can never be mixed into a public one.

### Identifiers

| Field | Form | Example |
|---|---|---|
| `work_id` | lower-case dotted id, shared by every witness of a work | `bible.john`, `scta.almn78` |
| `witness_id` | the edition or translation | `example.vulgate-clementine.john` |
| `ref` | position in the work's citation scheme; no spaces or colons | `1.1` (chapter.verse), `2.3.12` (book.chapter.section) |
| `passage_id` | always `<witness_id>:<ref>` | `example.vulgate-clementine.john:1.1` |
| `cts_urn` (optional) | when the source is CTS-addressed (csel-dev, First1KGreek) | `urn:cts:latinLit:stoa0040.stoa001.opp-lat1:1.1` |

The mapping to CTS is direct: CTS `textgroup.work` is our `work_id`, `textgroup.work.version` our `witness_id`, and the passage component our `ref`. We keep our own ids as the key because most open corpora are not CTS-addressed, and record the URN beside them when one exists.

`witness.ref_scheme` says how far a `ref` can be trusted for alignment:

- `canonical`: a citation scheme shared across editions (chapter.verse, book.chapter.section). Only these align by shared ref.
- `scta-pid`: SCTA's own paragraph ids, stable across SCTA releases and resolvable at `https://scta.info/resource/<pid>`.
- `provisional-paragraph`: blank-line paragraphs numbered in reading order, for flat text files with no structure (most of the CatholicCorpus text layer). Paragraph 12 of one witness is not paragraph 12 of another, so these never align by ref.

### Two text layers

- `display_text`: the cleaned text for reading. Cleaning is limited to whitespace (single line breaks unwrapped, soft hyphens removed); spelling, punctuation, and line-end hyphens are kept as the source has them. `sha256` is of `display_text` as UTF-8, so any later edit is visible.
- `normalized_text`: `normalize(display_text)` from [`tools/ingest/normalize.py`](../../tools/ingest/normalize.py), id `bc-norm/1`: the letter folds `scripts/search.js` already uses; NFD with every combining mark dropped (Latin diacritics, Greek accents, breathings, diaeresis, iota subscript); case folding; final sigma to sigma; j to i and v to u; modifier apostrophes dropped; punctuation and symbols to spaces; whitespace collapsed. The folding is the same for every language, so a query needs no language detection; the validator rejects a passage whose `normalized_text` is not exactly `normalize(display_text)`.

`IN PRINCIPIO ERAT VERBVM` and `in principio erat uerbum` both become `in principio erat uerbum`; `Ἐν ἀρχῇ ἦν ὁ λόγος,` becomes `εν αρχη ην ο λογοσ`.

### Alignment

```json
{"source_passage_id": "example.sblgnt.john:1.1",
 "translation_passage_id": "example.vulgate-clementine.john:1.1",
 "method": "shared-ref", "confidence": 1.0}
```

Each link is stored once, in the translation's file, and read in both directions (`index_alignments()`). Methods: `shared-ref` (same canonical ref, confidence 1.0), `upstream` (the corpus aligned it, as the bilingual Aquinas files do), `manual`, `sentence-embedding`, and `length-ratio` (automatic, with the model's score as confidence). `verified_by` records a human check. A translation witness names the witness it was made from in `translation_of`, or `null` until that is identified.

### Provenance

Every passage set carries one provenance record; a passage carries its own only where it differs. The rights fields come from the license gate's verdict, never from the upstream claim; the upstream `_source.json` is kept whole under `upstream`, with its SHA-256.

| Field | Meaning |
|---|---|
| `source_repo`, `source_revision`, `source_path` | e.g. `hf:CatholicCorpus/catholiccorpus-text`, the **commit SHA** it was read at (never a branch), the file path |
| `source_url`, `upstream_url` | from the sidecar: where the corpus got it, and the original upstream |
| `sha256`, `bytes` | of the source file as fetched (an audit, which fetches no text, leaves `sha256` null) |
| `license_tier`, `license_claim`, `license_url` | our tier; the upstream license string verbatim |
| `rights_basis` | a key of `rights_rule.BASES` (`pd-date`, `open-license`, ...) or null |
| `gate_decision`, `gate_reasons`, `public_build` | `admit`, `link-only`, `exclude`, or `review`, and why; only `admit` may be `public_build: true` |
| `attribution_required`, `attribution_text` | the exact string to show wherever the text appears (required for CC BY 4.0) |
| `cutoff_year`, `cutoff_verified`, `cutoff_basis`, `first_published_year` | `rights_rule.pd_last_year()` on the day the gate ran; whether the edition year passed it, by `date` or by a `dedication` (CC0, Unlicense) |
| `quality_flags` | e.g. `pdf-source`, `ocr-noise-suspected`, `empty-extraction`, `scta-temporary-ids`, `upstream-uses-1928-line` |
| `ingested_at`, `sidecar_path`, `sidecar_sha256`, `upstream` | when; which sidecar, its hash, and the sidecar itself |

Adapters add context fields beside these (`sidecar_repo` and `sidecar_revision`, `quality_metrics`, `upstream_notice`, `manifest_sha256`, `structure_files`).

## The license gate

[`tools/ingest/license_gate.py`](../../tools/ingest/license_gate.py) decides every unit before any text is fetched:

| Tier | Decision | Rule |
|---|---|---|
| `PD` | admit | the edition year (latest year the sidecar's `publication_year` names) is on or before `rights_rule.pd_last_year()`, or the license is a named dedication (CC0, Unlicense) |
| `CC-BY-4.0` | admit | only with an attribution text, which travels with every passage |
| `CC-BY-NC-SA` | link-only | non-commercial: never fetched, stored, or indexed; the site may only link to the source |
| `NC-other` | link-only | other non-commercial terms ("non-commercial use permitted", CC BY-NC): the same |
| `script-only` | exclude | copyrighted (and the whole of `17_modern_magisterium`, whatever its sidecar says): never fetched |
| `needs-cutoff-review` | review | a public-domain claim the date check cannot confirm: an edition year after the line, no edition year, an open-ended range ("1900+"), a year after the line in the path, or a series that runs past the line (CSEL, Sources Chretiennes, CCSL, CCCM, Leonine, Quaracchi) with only collection-level dates |
| `unverified` | review | no sidecar, an unclear or per-item license, or a license outside this list (CC BY-SA, for instance) |

The request named the cutoff tier `needs-1931-review`. Its id here names no year because the line moves every January 1 (PROJECT-RULES rule 1 asks that no cutoff year be written into copy, asserts, or tests); `TIER_ALIASES` accepts the old name. In 2026 the line is 1930: first published before 1931.

Owner decisions (November 30, 2026): non-commercial sources stay link-only, and there is no non-public build, so no flag or code path fetches their text. `HOLDS` in the gate keeps a unit at `review` whatever its sidecar says; Aquinas Opera Omnia is held until a verified, named source edition first published on or before the line is recorded (its rights note also names a 1947 printing, and the Latin comes from an unnamed digital source). The hold is checked again when provenance is validated and when search records are built. SBLGNT is admitted as recorded, with its `additional-terms` flag kept.

Ingestion is not hosting. `admit` makes a file eligible for the build pipeline; hosting it on the site is a separate decision under rule 1.

## Adapters

[`tools/ingest/adapter.py`](../../tools/ingest/adapter.py) defines the interface: `audit()` returns one entry per unit (a scope that shares one provenance record) from listings and sidecars only, and `passage_sets(entry)` yields validated passage sets for an admitted unit only (any other decision raises before text is fetched). Routing, validation, and the manifest are shared. `HubClient` reads a Hugging Face dataset pinned to the commit it resolved; `LocalClient` reads a local copy (tests, offline runs, a `git clone` of the dataset). A new corpus is one subclass that builds sidecar-shaped records and passages; the gate, schema, and outputs stay the same.

- [`tools/ingest/catholic_corpus.py`](../../tools/ingest/catholic_corpus.py): CatholicCorpus text layer, with sidecars from the raw corpus. Verse-per-line files (SBLGNT) get canonical `chapter.verse` refs; other files get provisional paragraphs.
- [`tools/ingest/scta_corpus.py`](../../tools/ingest/scta_corpus.py): SCTA paragraphs keyed by SCTA id, with the ancestor chain (collection, item, block, titles) under `structure`, and every file checked against the release manifest's SHA-256.

## What the first audits found (November 30, 2026)

CatholicCorpus text layer at `6d19399edce0`, sidecars from the raw corpus, line 1930. 62 units, 47,404 text files:

| Decision | Files | Main units |
|---|---:|---|
| admit | 1,443 | Brenton LXX (1,119), SBLGNT (109, CC BY 4.0), Byzantine Majority Text (61, Unlicense), CCEL fathers and Summa, 1913 Catholic Encyclopedia, papal encyclicals to 1922 |
| link-only | 9,946 | Corpus Corporum (9,942, non-commercial), Rahlfs LXX (4, CC BY-NC-SA) |
| exclude | 54 | Modern Magisterium |
| review | 35,961 | Divine Office (31,066, license "unclear"), eBible (2,059, varies per translation), Aquinas Opera Omnia (1,796, owner hold), CSEL (673, series runs past the line), and seven collections with no sidecar at all |

Points that need a person, not code: the full list is in the draft PR. In short: two-thirds of the corpus is held because its own records are unclear or missing; the Corpus Corporum sidecars repeat a Migne boilerplate even for modern editions; the sidecars reason from a 1928 line and from life plus 70, neither of which is our rule; the SBLGNT sidecar names an additional EULA that the upstream license file at this revision does not carry; and five raw-corpus sidecars have no text-layer files. SCTA (391 texts at release 2026.10) is CC BY-NC-SA 4.0 throughout, gives no edition years, strips punctuation from its paragraph texts, has no paragraph text for 164 of its top-level texts, and uses temporary `tmp:` ids for some paragraphs.

## Running it

```bash
python3 tools/ingest/catholic_corpus.py --audit-only
python3 tools/ingest/catholic_corpus.py --unit 04_direct_downloads/sblgnt
python3 tools/ingest/scta_corpus.py --audit-only
python3 -m unittest tests.test_ingest_license_gate tests.test_ingest_schema tests.test_ingest_adapters
```

Ingestion runs the audit first and halts (exit 2) when the selection includes a unit awaiting review; `--skip-review` ingests only the decided units. Everything goes to `.ingest/`.

## Next steps

1. Clear review units with evidence, not code: per-volume years for CSEL from its TEI headers (`file_year`), per-translation licenses for eBible, the Divine Office source's license.
2. Book ids for Bible witnesses (OSIS), so SBLGNT, Brenton, Douay-Rheims, and the Vulgate align by shared ref across corpora.
3. Canonical refs for TEI sources (csel-dev is CTS-compliant EpiDoc; the raw corpus has the XML).
4. An `alignments/` store for automatic sentence alignment of the bilingual Aquinas files, with `verified_by` for checked links.
