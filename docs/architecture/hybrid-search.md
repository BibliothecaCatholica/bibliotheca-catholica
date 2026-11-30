# Hybrid search: normalized exact phrase plus multilingual semantic

Status: proposal and prototype (November 30, 2026). Nothing here changes the site's search. New hosting, accounts, or services are owner decisions ([OPERATIONS](../OPERATIONS.md#owner-decisions)); this document names options and recommends an order.

Inputs are passage sets in the shape of [parallel-text-schema.md](parallel-text-schema.md). Both halves read the same three things from each passage: `normalized_text` (for exact phrase), `display_text` (for embeddings and excerpts), and the filter facets: author, language, collection, and license tier. Both index only passage sets the license gate admitted and no owner hold covers; non-commercial sources are link-only and are never indexed (there is no non-public build). Every result shows its set's `attribution_text`.

## 1. Exact phrase over normalized text

A reader types `in principio erat verbum`, `IN PRINCIPIO ERAT VERBVM`, or `Ἐν ἀρχῇ ἦν`; the query goes through the same `bc-norm/1` folding as the index (diacritics, breathings, accents, case, punctuation, u/v, i/j), then matches whole words in order.

| Option | Phrase queries | Filters | Fits today's static Cloudflare Pages site | Cost to run |
|---|---|---|---|---|
| **Pagefind** (pinned 1.6.0, already builds `/study/`) | yes: a query in double quotes runs an exact search (checked in the 1.6.0 bundle and in a browser, below) | yes | yes: static files, loaded in chunks | none beyond the build |
| Tantivy | yes, positional | yes | no: a server or a Worker with a custom WASM build | a service to host and keep up |
| Meilisearch | yes, quoted phrases | yes | no: a server | a service to host (an owner decision) |

**Recommendation: Pagefind.** It is already a pinned dependency, it is static, and it does the one thing needed. Records go in through the Node API (`index.addCustomRecord`) with `normalized_text` as content and language `und`, so Pagefind uses its unknown-language index and applies no stemmer: an English stemmer over Latin or Greek would split forms wrongly, and normalized text should match as typed. A second, separate index (`/corpus/`) keeps corpus passages out of the site's Everything search until the owner chooses otherwise.

Prototype, run on November 30 against SBLGNT passages ingested from CatholicCorpus:

```bash
python3 tools/ingest/catholic_corpus.py --unit 04_direct_downloads/sblgnt --limit 4
python3 tools/ingest/search_prototype.py .ingest/catholiccorpus/public --pagefind .ingest/pagefind-records.json
node tools/ingest/build_corpus_index.mjs .ingest/pagefind-records.json .ingest/pagefind-corpus
```

736 passages made a 2.8 MB index. In a browser, `"ο ην απ αρχησ"` (quoted) returned only 1 John 1:1; the same words unquoted returned three passages (1 John 1:1, 2:7, and 3:11); `"αρχησ ο ην"` returned none. `exact_phrase()` in `tools/ingest/search_prototype.py` does the same check in Python, and `tests/test_ingest_adapters.py` covers it.

Open points:

- **Query folding in the browser.** `bc-norm/1` is in Python. The browser needs the same folding before it calls Pagefind; `scripts/search.js` `norm()` already does the first steps. A JS port should be tested against shared vectors (`tests/fixtures/ingest/normalize-vectors.json`, which the Python tests already check).
- **Scale.** The admitted CatholicCorpus units are about 1,400 files (Aquinas Opera Omnia is held); the Catholic Encyclopedia alone runs to millions of words. Index size grows with distinct terms, and Pagefind loads only the chunks a query needs, but the full corpus should be measured before it ships; one index per collection is the fallback.
- **Display.** Results carry `display_text` in `meta.excerpt` and link to `/corpus/<witness_id>/#<ref>`, a reader view that does not exist yet.

## 2. Multilingual semantic search

Goal: a reader asks in English and finds the Latin or Greek passage that says it, filtered by author, language, collection, and license tier.

**Embeddings** are computed offline, at ingestion, from `display_text`, with an open multilingual model. Candidates to evaluate rather than assume: BGE-M3, multilingual-E5, and LaBSE. Latin and polytonic Greek are thin in every model's training data, so quality must be measured, and the corpus gives a free test: aligned passages (SBLGNT, Vulgate, and Douay-Rheims by shared ref; the bilingual Aquinas files) are cross-language pairs, and recall at 10 for "find the Latin of this English verse" is a direct score. `embedding_records()` writes one row per passage (id, text, SHA-256, filter payload) so a model run is reproducible and a changed passage is re-embedded by hash.

| Option | Metadata filters | Hosting | Notes |
|---|---|---|---|
| Static vectors in the browser | in the client | none | int8 vectors in chunked files with a small client index; fine for a few hundred thousand passages; the query still needs a model to embed it, which is the hard part in a browser |
| Cloudflare Vectorize with a Worker | yes | same Cloudflare account as the site | closest to the current footprint; the Worker embeds the query (Workers AI, if it offers a suitable multilingual model) and queries Vectorize |
| Qdrant | yes, strong payload filters | Qdrant Cloud or a server | best filtering; another service |
| pgvector | yes, SQL | a Postgres host | good when there is already a database; there is not |

**Recommendation, in order:** (1) compute and store embeddings for the admitted passages and run the recall test above; (2) only if the scores justify it, propose Vectorize plus one Worker to the owner, since it stays inside the existing Cloudflare account; (3) keep Qdrant as the fallback if Vectorize's filtering or limits fall short. Each step past (1) needs the owner's approval, and none sends reader queries anywhere new until then.

## 3. Putting them together

- A query in quotes, or any query in Greek script, runs exact phrase first, and those hits rank first.
- Otherwise both run, and the lists merge by reciprocal rank fusion (score = sum of 1 / (60 + rank) over the two lists), deduplicated by `passage_id`.
- Aligned passages ride along: a hit in the Latin shows its Greek source and English translation through the alignment index, each with its own attribution.
- Filters apply to both halves the same way, and `license_tier` is always one of them, so a reader can limit results to public-domain texts.

## Privacy and analytics

Search runs in the reader's browser for the exact half. A semantic half served by a Worker would send the query text to that Worker; that is new data handling and needs the owner's decision before it is built. The existing analytics rules apply unchanged: only the bounded `search_term` exception on the search event ([ANALYTICS](../ANALYTICS.md)).
