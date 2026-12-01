"""Provenance-first ingestion of open bulk corpora into the passage-aligned parallel-text model.

Design: docs/architecture/parallel-text-schema.md and docs/architecture/hybrid-search.md.

Ingestion is not hosting. A file that passes the license gate (`license_gate.gate`) is eligible for the build
pipeline only; hosting a text on the site still follows docs/PROJECT-RULES.md rule 1 and the owner decisions in
docs/OPERATIONS.md. Output goes to a working directory (default `.ingest/`, gitignored), never into `data/`.
"""
