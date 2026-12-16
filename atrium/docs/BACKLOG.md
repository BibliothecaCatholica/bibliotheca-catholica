# Prioritized delivery backlog

[Inventory](../dist/data/inventory.json) and [status](../dist/data/status.json) at 9492442 report 581 persons (565 reconciled), 521 works, 588 editions, 166 hosted editions, 3,871 passages, 142 traditions, 21 populated collections, and 207 unclassified works. Recompute counts when inputs change.

P0 protects records, rights, and access. P1 adds research functions. P2 adds optional environments and distribution. Within each priority work in phase order. The hall proof was developed independently. [Feature rows](../tools/features.json) feed the next status build. The base snapshot predates the hall test.

Planned means proposed. Designed means a written specification exists. Implemented records source availability only. Tested requires a passing named automated check. Verified requires another reviewer against the PR head. Checks below are pending unless explicitly recorded as passed.

| Priority | Phase and item | Status | Acceptance and check |
| --- | --- | --- | --- |
| P0 | I. Catalog and rights | implemented | Rebuild from configured inputs, compare inventory totals, reject hosted rows without hashes, and detect duplicate IDs. Base inventory inspection found no ID clashes. Run tests/test_catalog.py on integration. |
| P0 | I. Relational schema | implemented | Load all records with foreign keys enabled and zero foreign_key_check results. Base status records implementation. Run tests/test_catalog.py with the database build. |
| P0 | I. Compatibility | designed | Resolve all 4,868 legacy targets or retain a recoverable prototype address. Pass the rollback matrix in [MIGRATION](MIGRATION.md) before cutover. |
| P0 | II. Library | planned | Discover, My Library, Collections, Authors, and Works open real records. Find unclassified works and distinguish aliases. Add keyboard, theme, and search checks to tests/smoke.cjs. |
| P0 | III. Reader | planned | Open an authorized text, retain notices and position, and reject a corrupted copy. Exercise good, mismatched, and link-only editions in tests/smoke.cjs. |
| P1 | III. Research Desk | planned | Keep two independent positions, persist notes and highlights, export Markdown, and preserve edition and locator in Chicago, BibTeX, and RIS. Round-trip two editions in tests/smoke.cjs. |
| P1 | IV. Downloads | planned | Limit local copies to permitted editions. Verify digests, resume interruption, and remove withdrawn items. Run an offline cache and revocation test. |
| P1 | V. Research graph | planned | Trace each edge to a source record, distinguish inferred relationships, and preserve source IDs. Compare graph and list navigation on reconciled persons and unresolved links. |
| P2 | VI. Grand Reading Hall | tested | Match resident book counts, inspect real titles, gate Read, and release the context. tests/hall.smoke.cjs passed at low, medium, and high. See [HALL](HALL.md). |
| P2 | VI. App integration and performance | planned | Verify no 3D requests outside #/hall, route both callbacks, and unmount on exit. Run a network trace and a 10-second hardware walk targeting 60 fps at medium. |
| P2 | VII. Additional rooms | planned | Reuse catalog IDs, quality settings, and keyboard controls. Test changing rooms repeatedly for stale contexts and incorrect selections. |
| P2 | VIII. Source-grounded assistance | planned | Link claims to retrievable edition locators, decline unsupported claims, and keep model output out of hosted transcription. Run citation and missing-evidence fixtures. |
| P2 | IX. Packaging | planned | Install a versioned build, verify its manifest and notices, upgrade, and roll back without losing local notes. Run a clean install and restore rehearsal. |
