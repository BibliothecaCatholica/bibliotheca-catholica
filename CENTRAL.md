# Shared project handoff

Read AGENTS.md and this file at session start. Read detailed references only for the task at hand. Update this file in place at handoff. Cap (owner rule change, November 14, 2026): handoff entries of at most 5 lines, the 3 newest only, and under 80 lines in all (`tests/test_central.py`). No separate dated report files for handoffs. No secrets, reader notes, or private account records here.

When an instruction file and the existing code disagree, follow the conventions in the code, and point out each mismatch in your final reply. Updated December 6, 2026 (America/Chicago). This is the shared site implementation handoff. Organization agents use the private `bibliotheca-ops` README for cross-channel routing, editorial coordination, and approval records.

## Project and authority

Free Catholic reading room and curated resource index: https://bibliothecacatholica.com. Static HTML/CSS/JS with Python generators and pinned npm Study desk dependencies. Catalog/provenance authority lives here; `BibliothecaCatholica/bibliotheca-texts` is the separate delivery copy. Zimit and personal offline archives are separate projects. Owner: Micah Watson. Responsibility follows the assigned task, not the AI provider:

| Responsibility | Deliverable | Boundary |
|---|---|---|
| Owner | Editorial and operational decisions | Approves scope listed in OPERATIONS |
| Research | Exact edition/source evidence and uncertainty | Cannot turn a lead into hosting permission |
| Implementation | Source changes plus generated output | Must preserve rules and other branches |
| QA | Reproducible checks tied to a commit | Reports failures; does not infer approval; never reviews a change it wrote |
| Business / publishing | Owner-authorized account and publication work | No account changes or outreach from a role name alone |
| Local processing | Allow-listed, checkable jobs on the owner's machine (scan fetches, OCR and read-gate measurement, link crawls) | Results go to a branch or report; never merges, publishes, or decides rights |

Any tool can perform an assigned responsibility. References to Research, QA, and Business describe responsibilities or historical reports, not verified identities or grants of access. The private ops roster says which agent holds each responsibility. Approvals come only from the owner and are kept outside the repository: entries record what was done and decided, never quotes or names of approvers.

## Hosting and data flow

GitHub `main` is the source of truth. Cloudflare Pages deploys it automatically to https://bibliothecacatholica.com (every PR gets a preview check); confirm a deploy by comparing the live `/build.json` `id` with `git show origin/main:build.json`. The `CNAME` file stays. texts.bibliothecacatholica.com is served from `bibliotheca-texts`. DNS and the Cloudflare zone belong to Business. GitHub Pages for this repo was turned off on November 15, 2026, so Cloudflare is the only host. The texts repo is served by the `bibliotheca-texts` Cloudflare Pages project (custom domain set there, so the export writes no `CNAME`).

Three repositories: (1) `bibliotheca-catholica` (this one) holds the catalogue, provenance, and the original TXT files in `data/texts/`. (2) `bibliotheca-texts` is a delivery copy exported from here by `tools/build_text_archive.py` (texts, `manifest.json`, `provenance/`) and served by Cloudflare Pages at texts.bibliothecacatholica.com; the reader fetches `textArchive.baseUrl` first and falls back to the local copy. Never edit texts there by hand. (3) `aquinas` (new, November 14 and 15) is a separate local study tool: SQLite search over Summa I and I-II (Project Gutenberg 17611 and 17897) plus an experimental LFM3-1.7B model, the "Aquinas Neuron", released as GitHub prereleases for Ollama. It has no website or domain and does not feed this site; the site's `/summa/` pages are built here by `tools/build_summa.py`.

## Verified snapshot

As of December 6, 2026: `main` at `013106ce0b` (after #195):

- 207 work records; 152 hosted editions of 147 works in `data/library.json` (230 editions in all, 5 retired); 67 structured editions with openers and EPUBs (`python3 tools/hosted_counts.py`).
- 6,001 sitemap URLs (recounted November 29, 2026); 9,185 tracked files, most generated (`linguist-generated` in `.gitattributes`); build-on-deploy: Phase 1 merged (#135) and the switch runbook merged (#176, `docs/CLOUDFLARE-SWITCH-RUNBOOK.md`); the switch waits for the owner's go after December 26. Tests (November 23): 127 Node and 337 Python.

## Standing decisions

- **Notice rules (November 14, 2026):** the Gutenberg notice is the licence's own 1.E.1 sentence, verbatim, once per page after the text; quality labels in edition details only; one-line affiliate disclosure; rights badges only on a record's own page; one-line Wikipedia credit and a Credits toggle for public-domain portraits; this file's cap. Details: `docs/PROJECT-RULES.md` rules 2, 7, 10, 11, 14, and 15.
- **Hosting rule (November 15, 2026):** no fixed date cutoff. Host a full text only with a recorded, edition-specific basis: US public domain by date (stated once in `tools/rights_rule.py`; in 2026, 1930 or earlier, moving each January 1), or written evidence of no renewal, a defective notice, an open license, or permission. Texts may come from any source. Unknown or in-copyright without permission is link only, never hosted in part. Details: PROJECT-RULES rule 1.
- **Non-renewal basis (November 17, 2026):** `pd-nonrenewal` approved as built in PR #53, with the B. Herder "Printed in U.S.A." reading (US publication at least simultaneous with London; no URAA restoration). Each `pd-nonrenewal` batch still waits for the owner's review. Schroeder's Disciplinary Decrees (B. Herder, 1937; councils 8 to 18) approved as pd-nonrenewal on November 20, 2026 (#87); its hosting batch still goes to the owner's review.
- **Standing approval:** presentation, docs, tests, and tooling may merge on green CI when the documented scope, current holds, and task-specific owner instructions allow it, as may hosted texts public domain by date (November 15, 2026); the owner's review is still required for new hosted texts on any other basis (each `pd-nonrenewal` batch), rights-rule changes, hosted-text wording, rights or licence statements, affiliate placements, analytics, hosting or DNS, takedown identity, and outreach ([OPERATIONS](docs/OPERATIONS.md#owner-decisions)).
- **Settled (November 15, 2026):** Story of a Soul matching rule; EPUBs published for structured editions; hero engraving; takedown contact email; covers design C; Summa Design A.
- **Donations (November 19, 2026):** Buy Me a Coffee was removed. PayPal is the only donation option.
- **Kindle help links (November 22, 2026):** the EPUB guide may link Amazon's generic Kindle help pages; no Amazon product or affiliate links anywhere (PROJECT-RULES rule 7).
- **Magisterium AI (November 19, 2026):** the placements as built in #73 (PROJECT-RULES rule 7, `PAGES` in `tools/study_partner.py`), and counting its /study/ clicks as the existing affiliate kind (#75).

## Handoff log

Newest first, 3 entries of at most 5 lines. Older entries: `git log -p -- CENTRAL.md`.

### 2026-11-30, Claude (Claude Code): open-corpora ingestion prototype (PR #193, branch `feat/open-corpora-ingestion-schema`)

- Added `tools/ingest/` (license gate on `rights_rule.pd_last_year()`, `bc-norm/1` normalized text, `_source.json` provenance mapping, CatholicCorpus and SCTA adapters, hybrid-search prototype) and `docs/architecture/` (parallel-text schema, hybrid search). Tooling and docs only: output goes to `.ingest/` (gitignored); nothing hosted, `data/` untouched.
- Decided November 30: Aquinas Opera Omnia held (review, `HOLDS` in `license_gate.py`) until a named source edition on or before the line is verified; SBLGNT admitted with its `additional-terms` flag kept; non-commercial sources link-only, with no non-public build. Audit (47,404 files): 1,443 admit, 9,946 link-only, 54 exclude, 35,961 review. Next: CSEL per-volume years from TEI headers; a JS port of `bc-norm/1` tested on `tests/fixtures/ingest/normalize-vectors.json`.

### 2026-11-30, Claude (Claude Code): Pray section audit (merged as #192)

- Saints: 17 "Saint X" names shortened (Anne, Joseph, Patrick, Peter); `sortKey()`/`s_sort()` file Mother Teresa under T; Michael shows Archangel once; dateless `/saints/` Today line filled by `BCTodayLine`. Calendar: under Prayer in the nav, Jump to today, a key for shaded days. Status review notes on 8 saints (values unchanged; owner to confirm, see the PR).
- Prayers: jump bar; Hodie draws the hub's Daily links once (dropped from the directory); Regina Caeli collect; static `/prayers/` grouped by category. Rites sources page: "Colors". Tests: `tests/pray-audit.test.js`, `tests/test_pray_audit.py`.

### 2026-11-30, Gemini (Antigravity): merged #188-#190; P3 polish and code fixes

- Merged #188, #189, and #190 to `main` (`c1ecc78682`); left draft #170 parked. Branch `claude/p3-polish-and-fixes`: warm sepia-charcoal dark theme (`styles.css`), 3-column `.footer-groups` (`Read`, `Explore & tools`, `The project`), home Today ribbon above Saints and authors with liturgical-color dot, portrait sepia unification, inner hairline matting on `.hero-art` and `.page-art`, and `/study/` token alignment, outlined secondary buttons, Pagefind `aria-label`, and Copy buttons.
- Fixed Isidore author (`#/isidore/author=`) and off-topic tag links, hid retired editions behind a disclosure on work pages and `/study/`, corrected `keepStatic`/`setNav`/`disclosure`, fixed `h1`->`h3`/`h4` heading jumps, and upgraded Project Gutenberg `http://` source URLs to `https://` (#179).

## Open items

- Parked items, owners, and next steps: [HOLDS.md](HOLDS.md).
- Owner: the takedown agent's name and postal address, and DMCA agent registration (the page shows only the contact email).
- Hosted texts: further editions batches; manual proofread of Orthodoxy Chapter IV; Supplement Q1 scan review.
- Advent launches November 29: data and local UI verified (#72); live-site checks and the publishing steps remain ([checklist](docs/ADVENT-LAUNCH.md), HOLDS row). Social readiness for Advent is owned by Publishing (private ops roster), not tracked here.
- Libraries research candidates need rights and provenance review before import. The enforced CSP and security headers are live in `_headers` (#83, merged). Low-priority npm audit findings are paused. Page-audit decisions: the publish allowlist. `/study/` is indexed, canonical, and in the sitemap (November 20). CI's Study drift check names the missing `study/passages` (harmless).
- Recover the evidence listed in the [repository audit](docs/REPOSITORY-AUDIT-2026-11-09.md); confirm backups and account responsibilities ([OPERATIONS](docs/OPERATIONS.md)).

## Reference map

- Repos: this one (source of truth); `BibliothecaCatholica/bibliotheca-texts` (exported delivery copy, see PROJECT-RULES "Document archive"); `BibliothecaCatholica/aquinas` (separate tool; read its own README and AGENTS.md).
- Rules: `docs/PROJECT-RULES.md` and `docs/ANALYTICS.md`. Technical reference: `docs/IMPLEMENTATION-NOTES.md`; history in `docs/archive/`; map in `docs/README.md`. Operations and approvals: `docs/OPERATIONS.md`.

When resuming: fetch `main`, inspect open PRs, record the task here, and reconcile conflicts before editing. End with changed paths, the commit or PR, checks run, known failures, and the next action.
