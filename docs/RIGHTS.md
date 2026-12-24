# Rights badges (v16)

> Dated implementation details and counts below describe their recorded release. Use `CENTRAL.md` (private `bibliotheca-ops` repository, `site-notes/`) for current work, [OPERATIONS](OPERATIONS.md) for validation, and the maintained data/code for current counts. Existing content and rights restrictions still apply.

Not legal advice. This explains how the site labels and links books.

| Status | Badge | Downloads / reader | Source of the status |
|---|---|---|---|
| `public_domain_us` | Public domain (US) | yes | hosted reading-room editions whose basis was checked under the hosting rule (PROJECT-RULES rule 1); Index records only via `P1` (same PG ebook as a hosted edition, no modern ISBN edition) or a hand-checked `MANUAL` entry |
| `open_license` | Open license | yes | `MANUAL` entry naming the license (none yet); hosted editions whose `rights` begins "Open license" |
| `permission_granted` | Permission granted | yes | `MANUAL` entry citing written permission (none yet); hosted editions whose `rights` begins "Permission granted" |
| `link_only` | Link only | no; link to the source's own page | research codes L1–L6 (1978+, ISBN, renewed, post-1930 Church texts, and similar) |
| `unknown` | Unknown | no; link to the source's own page | research codes H1–H3 and U1a–U4, including every "likely hostable" lead |

Counts for the retired Index records on 2026-10-25: public domain (US) 6, open license 0, permission granted 0, link only 4,149, unknown 2,478 (6,633 records).

## Files

- `data/rights.json` (not shipped): `{v, checked, note, statuses, codes, records:{id:[code, detail?]}}`; `MANUAL` records are `["M", evidence, checked, status, checked_by]`.
- `tools/build_rights.py --research <dir>` derives `rights.json` from `<dir>/hosting-classification.csv`; without `--research` it validates `rights.json` and regenerates `data/rights-pages.js`. `rights.json` is a maintenance source for the retired Isidore Index records: nothing ships it (`data/rights.js` was removed in December 2026).
- `tools/rights_pages.py`: the `/rights` and `/takedown` HTML (one source for the app and the static pages).
- Open data: the `isidore-index` dataset (with `rights_status`) was removed in December 2026; it stays in git history.

## Open decisions for the owner

- DMCA designated agent: `/takedown` gives the contact email micahwatson@bibliothecacatholica.com (November 15, 2026). The owner still has to decide the agent's name, postal address, and registration (US Copyright Office, $6 per 3 years); none may be invented.
- Whether to promise a specific removal time (the research guide suggested 48 hours; the page says "promptly").
- Closed in v18 (2026-10-26): raw isidore.co author-folder links. A folder listing links every file whatever its badge, so the Index's A–Z tab (now "Authors A–Z") opens Isidore Index searches instead, the 211 author-page folder links and the folder-index resource were removed (folder names kept as data in `isidoreFolder`; in v18.1 those 211 authors gained an internal "All their books in the Isidore Index" link, `#/isidore/<catalog name>`), the Denzinger and Ott resources point to their book pages (6229 and 7262, both `unknown`), and the open data carries `index_url` instead of folder URLs. Link-only records stay listed.
