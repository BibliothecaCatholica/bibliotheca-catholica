# Contributor instructions

Bibliotheca Catholica is a static Catholic reading room and curated resource index. Owner: Micah Watson. These instructions apply to every contributor and agent.

Internal handoff and planning notes are kept privately outside this repository: `CENTRAL.md` (handoff) and `HOLDS.md` (parked work) now live in the private `BibliothecaCatholica/bibliotheca-ops` repository, under `site-notes/` at the same names (moved December 17, 2026), together with cross-channel assignments, review and approval scope, and private editorial and approval records. If your session cannot read that repository, this file and `docs/` are enough to work from: do not fail or stall on the missing files, and put your handoff in the pull request description instead. Do not treat a dated implementation note as a current task or fresh approval.

## Rules to retain

1. Host new texts only with owner authorization and a recorded, edition-specific basis ([hosting rule](docs/PROJECT-RULES.md), stated once in `tools/rights_rule.py`): public domain in the US by date (in 2026, first published 1930 or earlier; the line moves each January 1), or written evidence of no renewal, a defective notice, an open license, or permission. Texts may come from any source; the edition, not the website, carries the rights. Rights badges permit eligible links, not automatic hosting. Unknown rights fail closed.
2. Retain source notices, original text bytes, checksums, provenance, and local fallback texts. Read the [detailed rules](docs/PROJECT-RULES.md) before content or rights changes.
3. Reading here stays primary; downloads and affiliate purchases stay secondary. No Amazon links, except Amazon's generic Kindle help pages in the EPUB guide (`tools/guide_pages.py`); never an Amazon product or affiliate link. Flagged titles are never featured or indexed; listing is not endorsement.
4. Preserve the licensing boundaries, Wikipedia attribution, portrait credits, and editorial source requirements. Never invent rights evidence or source facts.
5. Keep the Oxford comma and neutral, sourced writing. No em-dashes or en-dashes in our own site/Advent copy (en-dashes added by the owner, December 6, 2026); write ranges as "1873 to 1897". Dashes inside hosted book texts, quotations, and third-party records stay as given. Existing en-dashes are being cleared in a separate pass (the Advent data after December 26); `tests/test_site_copy_dashes.py` covers em-dashes until then. Advent wording starts in `data/advent-2026.json`, including material copied to Substack.
6. Edit maintained sources and regenerate their browser bundles together. Generated pages, `pagefind/`, `data/search/`, `sitemap.xml`, `robots.txt`, `404.html`, `build.json`, and `docs/static-pages.txt` are built on deploy (`tools/deploy_build.sh`), ignored by git, and never committed. Never edit generated files alone. Preserve stable IDs and existing reader storage.
7. Preserve the one GA4 tag, production-host gate, sanitized real-path page views, and `BCAnalytics.track`. No personal data, notes, quotations, or full outbound URLs. The existing bounded `search_term` exception applies only to the search event. Read the [analytics rules](docs/ANALYTICS.md) before analytics changes.
8. Preserve `CNAME`, `.nojekyll`, `.well-known/atproto-did` (until the owner confirms the old social account it verifies is deleted; the site dropped that network on December 2, 2026, and this file goes then), verification files, `_headers`, `_redirects`, `assets/og-image.png`, `data/texts/`, and `data/sources/`. `robots.txt`, `sitemap.xml`, and `404.html` are written by `tools/build_static.py` at deploy: change them only through it, never by hand, and do not commit them. Generated files may be regenerated. Never add an unscoped noindex rule.
9. Preserve accessible keyboard controls, source-linked uncertainty labels, and contrast in both themes. Search defaults to Everything.
10. Respect the [owner decision boundaries](docs/OPERATIONS.md#owner-decisions), including hosting/DNS, expanded affiliate links, new analytics, and external outreach. Explicit authorization already given for the current task applies. Use the standing approval described there only within its documented scope and while current holds and task-specific instructions allow it. Record independent QA against the PR head SHA when required.
11. When an instruction file and the existing code disagree, follow the conventions in the code, and point out each mismatch in your final reply.
12. Transcription text comes from OCR engines and, during hand passes, from readings a local vision model on Paladin proposes from page-image crops (owner decision, December 6, 2026). Every proposal is checked against the image before it is kept, and the run record names the model. Claude spot-checks a sample of the kept readings; it does not re-read every proposal. A frontier or other hosted model never supplies transcription text ([read gate](docs/PROJECT-RULES.md)). Translations are a separate matter: rule 13 of the detailed rules lets a model draft a labeled, machine-assisted translation of a hosted original.

## Adding an edition after the shard change

Hosting records live in one shard per edition, `data/published/<slug>.json` (plus `data/published/_meta.json`), so hosting PRs no longer conflict on shared files. `data/epubs.json`, `data/epubs.js`, `data/pdfs.json`, `data/r2-manifest.json`, and `docs/R2-INVENTORY.md` are git-ignored build outputs: never edit or commit them. `python3 tools/assemble_published.py` rebuilds the last three (`npm run build`, `tools/deploy_build.sh`, and CI run it first and fail if a shard is malformed, duplicated, or over a batch limit); `tools/build_epub.py --publish` writes `epubs.*`.

A hosting PR adds or changes only `data/published/<slug>.json`, through the normal tools (`build_epub.py --publish`, `publish_pdfs.py`, `r2_inventory.py`, `r2_upload.py`), which read and write through `tools/published.py` and touch only the shards that changed. On a merge conflict in `data/published/`, take both sides: the files differ per edition. (`tools/batch_hosting.sh` needs nothing special; its rebuild reassembles.)

## Validate and hand off

Use the [current validation procedure](docs/OPERATIONS.md#validation), matching `.github/workflows/validate.yml`: `npm run validate` runs it with a one-line result per step, and `npm run validate -- --drift` after committing checks for drift. After adding or removing a hosted book, `python3 tools/hosted_counts.py --write` refreshes every stated count. Report failures honestly. If a step fails twice, stop and report it rather than trying a third way.

`main` is branch-protected (a PR and the validate check). Never force-push a shared branch, and never delete a branch that an open PR uses as its base (that closes the PR).

Review source changes only: `git diff origin/main -- . ':(exclude,attr:linguist-generated=true)'` (generated paths are marked in `.gitattributes`). Confirm generated output with the drift check in [OPERATIONS](docs/OPERATIONS.md#validation), never by reading generated pages. Search `docs/static-pages.txt` and `docs/HOSTED-TEXT-INVENTORY.md` with grep; do not open them whole.

Record significant updates, handoffs, decisions, and status notes in `site-notes/CENTRAL.md` in the private `bibliotheca-ops` repository, in place, newest first (handoff entries at most 5 lines, only the 3 newest kept, the file under 80 lines; no test in this repository enforces that any more). A session with no access to that repository puts the same note in its pull request description. No separate dated report files for handoffs in this repository. Check live PR state before acting. Do not overwrite another contributor's work.

Visual and layout changes follow the [design rules](docs/DESIGN.md).

Before any task that touches a hosted book (its text, reader, chapter pages, EPUB, cover, or work page), read [hosted editions](docs/HOSTED-EDITIONS.md): how books are prepared and presented, and what must never change.

Details: [project rules](docs/PROJECT-RULES.md), [analytics](docs/ANALYTICS.md), [implementation reference](docs/IMPLEMENTATION-NOTES.md), [catalog](docs/CATALOG.md), [rights](docs/RIGHTS.md), [saints](docs/SAINTS.md), [calendar](docs/SAINTS-CALENDAR.md), [rites](docs/RITES.md), [SEO](docs/SEO.md), [reading plans](docs/READING-GUIDES.md).
