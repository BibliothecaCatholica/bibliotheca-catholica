# Documentation map

Start with [AGENTS](../AGENTS.md). The handoff (`CENTRAL.md`) and parked work (`HOLDS.md`) are kept in the private `bibliotheca-ops` repository under `site-notes/`, together with the launch plans, runbooks, audits, and agent prompts that used to sit in this folder (moved December 17, 2026; earlier versions remain in this repository's git history). A session that cannot read that repository loses nothing needed here.

| Document | Use |
|---|---|
| [PROJECT-RULES](PROJECT-RULES.md) | Detailed mandatory content, rights, and preservation rules |
| [ANALYTICS](ANALYTICS.md) | Mandatory GA4 and event rules; read before any analytics change |
| [OPERATIONS](OPERATIONS.md) | Current validation procedure, owner decisions, recovery, and account verification |
| [CATALOG](CATALOG.md) | Maintained catalog and edition workflow |
| [DESIGN](DESIGN.md) | Design rules for every page and both themes; read before visual or layout changes |
| [IMPLEMENTATION-NOTES](IMPLEMENTATION-NOTES.md) | Current technical reference, split by area; read only the part you need |
| SAINTS, SAINTS-CALENDAR, RITES, RIGHTS, SEO, TIMELINE, READING-GUIDES | Topic-specific implementation and rules; check dates before trusting counts |
| [HOSTED-EDITIONS](HOSTED-EDITIONS.md) | Required before any hosted-book task: the structure, gate, rendering, and EPUB pipeline, the presentation standard, and each edition's status |
| [PUBLICATION-STANDARD](PUBLICATION-STANDARD.md) | The ten-item checklist every hosted edition should pass, and the generated [PUBLICATION-STATUS](PUBLICATION-STATUS.md) snapshot |
| [COLLECTION-REVIEW](COLLECTION-REVIEW.md) | Dated collection assessment; not the current backlog |
| HOSTED-TEXT-INVENTORY, HOSTED-TEXT-QUALITY, LIBRARIES-AND-ARCHIVES, AUTHOR-PAGES, PALETTE-NAVIGATION, READING-DESIGN-REFRESH | Topic references; search the inventory with grep rather than reading it whole |
| [architecture/](architecture/) | Proposals with prototypes in `tools/ingest/`: the [parallel-text schema](architecture/parallel-text-schema.md) and license-gated open-corpora ingestion, and [hybrid search](architecture/hybrid-search.md); not hosting decisions |
| [research/](research/) | Dated research: Chesterton and councils source tables, renewal checks, design directions, and the [design refresh screenshots](research/design-refresh-2026-11/README.md) |
| `static-pages.txt` | Generated list of static pages; search with grep, never edit by hand |
| [archive/](archive/) | [Catalog release notes](archive/CATALOG-RELEASE-NOTES.md): archived additions and source checks, including the corrected Summa history. The other historical snapshots (implementation history, October reviews and audits) moved to the private `bibliotheca-ops` repository |
| `source-link-check.json` | Dated observations; not guarantees of present availability or rights |
| `collection-reading-access.jpg`, `design-refresh.jpg`, `reading-guides-polish.jpg`, `reading-preview.jpg`, `restored-palette.jpg` | October screenshots; visual history, not evidence of the current deployed interface |

Keep a procedure in one authoritative document and link to it. Retain evidence and useful release history with a date/scope; do not keep contradictory current instructions. A generated file is not redundant merely because its source is tracked: static entry pages, browser bundles, search indexes, text-delivery fallbacks, and dependency license notices are required by the existing deployment.
