# Bibliotheca Catholica open data

Version: v8 (2026-12-24). License: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), public domain dedication. You do not have to give credit, but a link to https://bibliothecacatholica.com is appreciated.

Each dataset ships as both `.json` and `.csv`.

**The JSON files** are objects with these keys:
- `name`
- `description`
- `license`
- `generated`
- `count`
- `fields`, which documents every column
- `records`

**The CSV files** have one row per record. List values are joined with `; `.

`manifest.json` lists every dataset with its record count and field descriptions.

| Dataset | Records | What it is |
|---|---|---|
| `authors` | 476 | Curated Catholic authors in 12 eras: dates, roles, our one-line summary, **Wikidata QIDs** (450 people, plus 5 work items for anonymous authors), and cross-links. |
| `editions` | 111 | The "Which edition?" guide: recommended translations and editions of 69 classics, with ISBNs checked against Open Library. |
| `doctors-free-texts` | 270 | The 38 Doctors of the Church and their key works. There are 248 free full-text links, each with a per-edition rights status, plus rows for works with no free text. |
| `rare-works` | 122 | Rare & Obscure: forgotten Catholic works in digital archives, grouped by theme. Modern unlicensed translations are linked to their item pages only. |
| `projects` | 73 | Catholic digital projects and translations, labeled human, AI-assisted, or unclear. Flagged entries are excluded. |

## How it was made, and the caveats

**Wikidata QIDs** (450 people, plus 5 work items for anonymous authors), and cross-links. |
| `editions` | 111 | The "Which edition?" guide: recommended translations and editions of 69 classics, with ISBNs checked against Open Library. |
| `doctors-free-texts` | 270 | The 38 Doctors of the Church and their key works. There are 248 free full-text links, each with a per-edition rights status, plus rows for works with no free text. |
| `rare-works` | 122 | Rare & Obscure: forgotten Catholic works in digital archives, grouped by theme. Modern unlicensed translations are linked to their item pages only. |
| `projects` | 73 | Catholic digital projects and translations, labeled human, AI-assisted, or unclear. Flagged entries are excluded. |

## How it was made, and the caveats

**Author matching** (retired December 24, 2026, with the isidore datasets; kept for the record of how the earlier releases matched names):
- an exact name match;
- an exact match on surname plus forename, with no conflicting life dates and only one candidate;
- an exact match on birth and death years plus a shared name token;
- one hand-verified alias, Billuart = "Carolus Renatus".

**Wikidata QIDs** come from each author's English Wikipedia article (`pageprops.wikibase_item`). Each was confirmed on Wikidata by checking that the item's enwiki sitelink is that same article. Authors without an article have no QID, and no QIDs were guessed.

**What CC0 covers.** CC0 applies to our compilation, normalization, and curation: summaries, notes, rights labels, matches, and QID links. We include **no Wikipedia text**, which is CC BY-SA. Titles, names, and links are facts. Texts reached through the links keep their own rights. The reading catalog metadata outside this folder, `data/library.json`, is also CC0 (it contains no Wikipedia text); see `LICENSING.md` at the repository root for every part of the site.

**Rights labels** in `doctors-free-texts` and `rare-works` follow a simple US rule: public domain if published before 1931, judged by the specific edition linked. They are research aids, not legal advice.

## Changelog

- **v8 (2026-12-24):** the Isidore Index was removed from the site, so the `isidore-index` and `isidore-folders` datasets are no longer published (earlier releases stay in the repository history) and `authors` drops its `isidore_index_url` column.
- **v7.1 (2026-10-26):** `index_url` in `isidore-folders` and `isidore_index_url` in `authors` now search the author name as the books carry it (for example `Wojtyła, Karol`, not the folder's `Wojtyla, Karol`) and show all subjects (`#/isidore/author=<name>`), so every link finds that author's books. Fields are unchanged.
- **v7 (2026-10-26):** `isidore-folders` drops the raw isidore.co folder `url` and gains `folder` (the folder name as text) and `index_url` (the author's Isidore Index search, where rights badges decide each book's links). `authors` replaces `isidore_folder_url` with `isidore_index_url`. Folder listings link straight to files whatever their rights status, so they are no longer linked (rights rule 10).
- **v6 (2026-10-25):** `isidore-index` gains `rights_status`, `rights_evidence`, and `rights_checked`; file links are given only for public-domain, openly licensed, or permitted records.
- **v5 (2026-10-21):** first documented release.
