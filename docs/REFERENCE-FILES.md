# Reference files: design (approved, not built)

Status: **design approved by the owner, December 7, 2026** (his answers are under "Owner decisions" at the end). Nothing here is built, fetched or extracted yet. The read-gate rule in section 3 is approved; its wording goes into [PROJECT-RULES](PROJECT-RULES.md) rule 1 ("Read gate") in the pull request that builds it. Every source download still needs its own approval (decision 5).

## In short

The read gate flags many correct words as unread, because its vocabulary is the English of our own hosted texts. On *Teresa*, about 90% of the unread words were real names and foreign words that both OCR engines read the same way. Today the only cure is a hand pass (or the two local vision models) book by book.

This design adds one shared, sourced set of Catholic reference files: people, places, orders, terms, Church Latin, Scripture books, councils and documents, and feasts. Every entry says where it came from, and every source is public domain or openly licensed. The tools share them:

- the read gate counts a word as read through the reference only under the same kind of checked sample the gate already uses for foreign words (section 3);
- the lexicon's candidate list, the contact sheet and the vision pass use it to suggest and to flag, never to decide;
- later, the site can link names, councils and Scripture references from it.

The files grow by batch jobs on Paladin (the job runner and local models). Claude reviews samples only.

**First slice (approved):** persons and Church Latin. Section 5 estimates what it would remove on *Teresa*, Huber and Plummer, and shows that Plummer needs Irish places as well.

## What exists today (reused, not duplicated)

| Existing | What it holds | How the reference uses it |
|---|---|---|
| `tools/transcribe_scan.py` `vocabulary()` | every word of the proofread hosted texts in `data/texts/` (`ia-*` left out) | unchanged; the reference is a second, separate list the scorer may consult (section 3) |
| spec `verifiedWords`, `handFixes`, `foreignWords` | readings checked on the page image of one scan; sampled foreign words | unchanged; still the only way a word that is in no reference counts as read |
| `tools/lexicon/` (`words/*.json`, `repairs.json`, `sources/seeds.json`) | readings verified in earlier books; OCR to reading pairs; an empty, licensed seed slot | the lexicon keeps its one job, proposing. The reference becomes a registered seed (rank 5, after the four existing candidate kinds) |
| `data/saints.json`, `data/saints-aliases.json` | 185 saints with Wikidata ids, aliases from Wikidata (CC0), feasts, Catholic Encyclopedia links | person entries point to `saints.json` ids; facts (dates, feasts) stay there and are never copied |
| `data/catholic-hub.json` `authors` | 476 authors with Wikidata ids | person entries point to hub author ids |
| `data/councils.json` | the 21 ecumenical councils, names and summaries | council entries use the same ids and add only name variants and documents |
| `data/lectionary-references-2026.json` | Scripture citations from the USCCB 2026 calendar (citations only) | evidence of the modern abbreviations in use (the citation forms only) |
| `docs/research/*` run records | unread forms per book; Phase A buckets (both engines agree, misread, split) | the measure for section 5 and for every later batch |

**Never a source:** CatholicSaints.Info (link only, rule 8), and anything built from it. That includes `data/saints-days.json`, whose calendar facts are credited to CatholicSaints.Info on the Resources page. The new build refuses an entry whose only source is either. New Advent's online text is not copied either: the 1913 *Catholic Encyclopedia* is taken from a public-domain transcription (section 2), and New Advent stays a link.

The current lexicon builds 803 verified names, 309 Latin words, 475 Spanish, 14 Irish and 381 English words. A quick check found that today's in-repo name data (saints, aliases, hub authors, councils: 1,358 distinct name words) covers only 25 of *Teresa*'s 2,011 "both engines agree" unread words, 15 of Huber's 2,393 and 6 of Plummer's 7,734. So the gain has to come from new sources, not from what is already here.

## 1. Domains, layout and schema

### Where

```
data/reference/
  README.md                 how it is built and checked; licences
  sources.json              the source register (one entry per source; section 2)
  persons.json              saints, popes, Fathers and Doctors, authors, other people
  places.json               places and peoples (dioceses, abbeys, towns, regions, tribes)
  orders.json               religious orders and institutes, with post-nominal abbreviations
  terms.json                liturgical and theological terms, English and Latin
  scripture.json            Scripture books: Douay-Rheims and Vulgate names, abbreviations
  councils.json             councils and Church documents (ids from data/councils.json)
  feasts.json               the calendar and feasts, by calendar edition
  latin/forms.tsv           Church Latin word forms (large, so TSV)
  latin/forms.sources.json  which source each block of forms came from
  build/                    generated: folded lookup tables the tools load (never edited by hand)
```

`data/reference/` and not `tools/lexicon/`, because the lexicon is a record of what reviewers verified in our scans, while these files record what outside sources print. Keeping them apart keeps both honest: a lexicon word means "checked on our page image"; a reference word means "printed in a named source". It sits outside `data/open/`, so the CC0 grant does not cover it: the files are used only inside the build (decision 4).

### Format

- **JSON** for the entity domains (persons, places, orders, terms, scripture, councils, feasts): one array, sorted by `id`, written with one entry per line block so a change shows as a small diff. These are thousands of entries, not millions.
- **TSV** for `latin/forms.tsv`: one form per row (`form`, `lemma`, `source_id`, `locator`). Tens of thousands of rows, where JSON would be bulky and hard to diff.
- Generated lookup tables in `build/` (like the lexicon's `words/*.json`) are rebuilt by one script; a test fails if the committed tables differ from a fresh build.

### The common entry

Every JSON domain uses the same core, with a few domain fields:

```json
{
  "id": "maedoc-of-ferns",
  "domain": "persons",
  "canonical": "Máedóc of Ferns",
  "kind": "saint",
  "links": {"wikidata": "Q...", "saint": null, "author": null},
  "variants": [
    {"form": "Maedoc", "lang": "en", "type": "spelling", "src": "plummer-bnne-1922", "loc": "leaf 23"},
    {"form": "Aidanus", "lang": "la", "type": "language", "src": "wikidata", "loc": "Q... label la"},
    {"form": "Mogue", "lang": "en", "type": "spelling", "src": "ce1913-wikisource", "loc": "Saint Aidan of Ferns"}
  ],
  "sources": [{"src": "wikidata", "loc": "Q...", "checked": "2026-12-.."}],
  "added": {"job": "ref-extract persons-wikidata-1", "reviewed": "sample 40/40, 2026-12-.."}
}
```

(The ids, Q-number and locations above are placeholders to show the shape, not data.)

Rules for every entry:

1. **Nothing invented.** `canonical` and every `variant.form` must appear, letter for letter, in the cited source at `loc`. The build checks this against the downloaded source file wherever the source is a file we hold (Wikidata dump, Vulgate text, Douay text, a Wikisource page); an entry it cannot check is refused.
2. **Each variant cites its own source.** A spelling seen only in one book is recorded with that book as its source (only once it is verified there on the page image, through the existing `verifiedWords`).
3. **Variant types:** `spelling`, `language` (Latin, Spanish, Italian, Irish, French, German), `printed` (a historic printed form: ſ, æ, œ, accents, u for v, i for j, ligatures), `abbreviation`, `inflection` (Latin case forms of a name: *Antonius, Antonii, Antonio*).
4. **OCR misreads are never variants.** "Dofia" for *Doña* or "Bafiez" for *Báñez* are machine errors, not printed forms. They belong in `tools/lexicon/repairs.json` or the scorer's `CONFUSIONS`, where they stay suggestions.
5. **Folding is done by the loader, in one place, and is not stored:** long s to s, æ to ae, œ to oe, accents removed, case ignored for terms but kept for names (a person or place counts only with its capital). Any new fold is a rule change.
6. **Facts stay where they are.** Dates, feasts and biographies live in `saints.json`, `catholic-hub.json` and `councils.json`. A reference entry holds names, variants, ids and provenance, and a `links` block that joins to those files.

### Domain fields

| Domain | Extra fields | Notes |
|---|---|---|
| persons | `kind` (saint, blessed, pope, father, doctor, author, other), `links.saint`, `links.author`, `links.wikidata` | popes carry regnal names and the Latin form (*Pius PP. X*) as variants |
| places | `kind` (diocese, abbey, town, region, people), `country`, `links.wikidata`, `links.geonames`, `links.pleiades` | historic names (*Hippo Regius*, *Lugdunum*) as variants; peoples and tribes (*Muscraige*) here |
| orders | `kind` (order, congregation, institute), `postnominals` (S.J., O.P., O.F.M., O.S.B., C.Ss.R.), `founded` only as a link | abbreviations count only in their dotted printed forms |
| terms | `lang` of the canonical, `kind` (liturgical, theological, canonical, office) | *coarb*, *erenagh*, *Tenebrae*, *Introit*, *hypostasis* |
| scripture | `dr` (Douay-Rheims 1899 name), `vulgate` (Clementine name), `abbrev[]` (each with its source), `testament`, `order` | *1 Kings* (DR) = *1 Samuel*; *Paralipomenon*, *Machabees*, *Apocalypse*; *Liber Psalmorum* |
| councils | `council` (id in `data/councils.json`), `docs[]` with incipit, date and the Latin and English titles | *Dei Filius*, *Pastor aeternus*, *Unam sanctam*, Trent's decrees |
| feasts | `calendar` (for example "Missale Romanum 1920", "Roman Martyrology 1916"), `date`, `rank` as printed, `person` | never mixed across calendars; Vatican News dates keep their label (rule 8) |
| latin/forms.tsv | `form`, `lemma`, `source_id`, `locator` | forms only as they occur in the source texts, not generated by a grammar |

## 2. Sources and rights

Each source gets one entry in `data/reference/sources.json`:

```json
{"id": "vulgate-clementine", "title": "Biblia Sacra Vulgatae Editionis (Clementine)", "edition": "...",
 "url": "...", "licence": "public domain (text); transcription: ...", "basis": "pd-date",
 "takes": "word forms and book names only", "domains": ["latin", "scripture"],
 "file_sha256": "...", "retrieved": "2026-12-..", "approved": {"by": "owner", "date": "..."}}
```

The build refuses an entry whose source is not in the register, has no licence, or is not approved. Only words, names, abbreviations and ids are taken; no prose is copied from any source.

| Source | Licence | Domains | Status |
|---|---|---|---|
| Wikidata (items with a *Catholic Encyclopedia* ID, P3241, or already in `saints.json` / hub authors) | CC0 | persons, places, orders, councils | proposed; the repo already takes aliases from it |
| *Catholic Encyclopedia* (1907 to 1914), Wikisource transcription | text public domain in the US; only headwords and names taken | persons, places, orders, terms | **approved** (decision 3); New Advent stays link only |
| Douay-Rheims, Challoner revision (1899 American printing), eBible.org `dra` | public domain | scripture, terms, persons (Biblical names) | proposed; already a source for two hosted texts |
| Clementine Vulgate (Latin text) | text public domain; the digital edition's own terms to be confirmed | latin, scripture | **licence to confirm** before use |
| *Missale Romanum* (1920 typical edition) and *Breviarium Romanum*, from public-domain scans | public domain | latin, feasts, terms | proposed; scans go through our own read gate first, so only words read under the gate are taken |
| *Roman Martyrology* (English, 1916) | public domain by date | persons, places, feasts | proposed; same condition (our own OCR, gated) |
| *The Book of Saints* (Benedictines of Ramsgate, 1921) | public domain by date | persons, feasts | proposed (`docs/SAINTS-CALENDAR.md` already reserves it) |
| Hogan, *Onomasticon Goedelicum* (1910); *Martyrology of Donegal* (1864); Stokes, *Félire Óengusso* (1905) | public domain by date | Irish persons and places | proposed; needed for Plummer and Reeves; same OCR condition |
| GeoNames alternate names | CC BY 4.0 (credit on /credits/) | places | deferred until a places slice is built (decision 3) |
| Pleiades (ancient places) | CC BY 3.0 | places | deferred until a places slice is built (decision 3) |
| Whitaker's *Words* dictionary | its own permissive terms, not a standard licence | latin | **not proposed** until its terms are read and approved |
| Lewis and Short via Perseus | CC BY-SA | latin | **not proposed**: share-alike would bind the files |
| CatholicSaints.Info, `data/saints-days.json`, New Advent text, Papal Encyclicals Online text | not open | none | **never** |

A source we only hold as a scan (Martyrology, Missal, Onomasticon) is not trusted raw: OCR errors would become "reference words". Its words are taken only from lines that pass our own read gate method, so a bad OCR word can never enter the reference unchecked.

## 3. How the tools use it

### The read gate (rule change approved by the owner, December 7, 2026; not built)

Today a word counts as read if it is in the hosted-text vocabulary, in the spec's `verifiedWords`, or in a sampled `foreignWords` language. The approved fourth way, modelled on the foreign-word rule the owner approved on November 22, 2026:

1. The spec opts in: `"referenceWords": {"domains": ["persons", "latin"], "build": "<sha256 of data/reference/build>"}`. Without it, nothing changes.
2. A token can count through the reference only if **both OCR engines read it identically at that place** (the Phase A "real word" test). A form that only one engine saw, or that the engines read differently, stays unread.
3. Names and places count only when printed with a capital; tokens of two letters or fewer never count through the reference.
4. The forms that counted this way are listed in the source record's `readGate.referenceWords`, each with its entry id and source.
5. A reproducible random sample (`foreign_sample()`'s rule: at least 10% of the distinct forms and at least 30, seeded with the edition id and "reference") is checked against the page images. If every sampled form is right, they all count. If any is wrong, every form is checked by hand and only the right ones count.

So the gate stays honest: a word counts only if it is in a sourced reference **and** two engines agree **and** a checked sample of the book's own page images confirms it, or if it is verified on the page image as today. A misread that happens to spell another real name (the risk of any word list) is what the two-engine test and the sample are there to catch, and the run record shows exactly which words were counted this way.

Not changed: `handFixes`, `verifiedWords`, the 99.5% line, and the rule that no model supplies transcription text. The scorer still never checks tokens with accented letters or unknown hyphenated tokens; that gap (Phase A counted 560 such tokens on *Teresa*, 186 on Huber, 973 on Plummer) is a separate owner decision, and the reference cannot fix it alone.

### The lexicon and the contact sheet

`build_lexicon.py --propose` gains a fifth candidate kind, "in the reference (source, entry)", after the four existing kinds. The contact sheet pre-fills it the same way, with the source shown beside the crop. It remains a candidate until checked on the page image.

### The vision pass (`vision-readings`)

The two local models are **not shown** the reference: they must stay blind to every suggestion, as they are blind to the OCR. The reference is used only afterwards, as a flag:

- a word both models accept that is one letter away from a reference entry is set aside for a human check (both engines and both models may share a misread);
- a word both models accept that is a reference form is marked so in `accepted.json`, which helps Claude's 40-word spot check.

### The draft map (`draft-map`)

`tools/draft_text_map.py` may use `scripture.json` and `feasts.json` to recognise headings such as "THE BOOK OF TOBIAS" or a feast title, and `councils.json` for decree and canon headings. It only labels; the map is still a draft a person checks.

### The site, later (separate proposal)

From the same files, built pages could link a hosted text's Scripture references ("Matt. v. 3", parsed with `scripture.json` abbreviations) to hosted Douay-Rheims text; council and document names to `/councils/`; and person names to an existing saint or author page, only where the entry's `links` points to one. Nothing is linked from a name match alone in the first version; links would be proposed per book and reviewed. This needs its own design and the owner's approval.

## 4. How it grows (jobs on Paladin)

All extraction runs on Paladin through the job runner (`windows/wsl/bibliotheca-jobs`) and local Ollama models. Claude never reads whole sources; it reviews samples and the code. New job types (none built):

| Job | What it does | Model |
|---|---|---|
| `ref-fetch` | downloads one registered source (only the URL in `sources.json`) into `~/bibliotheca/downloads/reference/<source>/`, records its SHA-256, and runs only after the owner approves that source's download (decision 5); Wikidata through one committed SPARQL query file | none |
| `ref-extract` | one deterministic parser per source: Wikidata labels and aliases; Douay and Vulgate book names; Vulgate and Missal word forms; Wikisource *Catholic Encyclopedia* headwords; writes a proposed batch to `~/bibliotheca/measure/ref-<batch>/` | none |
| `ref-sort` | where a source does not say what an entry is (an encyclopedia headword: person, place, order or term?), a local model (`gemma4-agent`) sorts it. The model only labels; the string itself must come from the source file, and the build checks it | local only |
| `ref-gate-scan` | for scanned sources (Martyrology, Missal, Onomasticon): runs `transcribe_scan.py --measure` and keeps only words both engines agree on in lines that pass the gate | none (OCR) |
| `ref-measure` | rescores the given books with and without the batch: words moved from unread to read per book, collisions (a reference form that is also a common misread of an English word), forms of three letters or fewer; draws the 40-entry review sheet | none |
| `docs-branch` (exists) | commits an approved batch to a `local/ref-<batch>` branch with its run record | none |

Review per batch: Claude checks a random 40 entries against the cited source and every collision `ref-measure` lists; if any of the 40 is wrong, the batch is not committed. The owner approves each new source in `sources.json` and each source download separately; batches from an approved source then follow rule 14 (data and tooling).

## 5. The first slice (approved: persons and Church Latin)

**Persons and Church Latin.** Persons from Wikidata (items with a *Catholic Encyclopedia* ID, plus everyone already in `saints.json` and the hub), with Latin, Spanish, Italian and Irish labels and aliases; Latin forms from the Vulgate (once its licence is confirmed) and the 1920 Missal.

### Estimate on *Teresa*, Huber and Plummer

Method (December 7, 2026; nothing fetched or built):
- Start: the Phase A run, OCR only, before any hand pass or vision readings (`~/bibliotheca/measure/phaseA/out/*.forms.json`).
- Only the unread words that both engines read the same way ("real words") are counted, because rule 2 of section 3 lets nothing else through.
- The local model (`gemma4-agent`, temperature 0) sorted every form seen twice or more, plus a seeded sample of 150 forms seen once, into kinds: person, place, Latin, Spanish, Irish, and so on. The sample was scaled up to all forms seen once.
- The labels are rough. The model called Drumlane and Rahen people (they are places), and it called "Dofia" (a misread of *Doña*) a name; it is counted as a misread below. Treat each figure as plus or minus 15%.

| | *Teresa* | Huber | Plummer |
|---|---|---|---|
| Words scored | 254,432 | 58,326 | 176,691 |
| Unread at Phase A | 2,224 (99.13%) | 2,513 (95.69%) | 8,651 (95.10%) |
| Both engines agree | 2,011 | 2,393 | 7,734 |
| of which person names | 563 | 808 | about 5,700 |
| of which Latin (words and Latin Church terms) | 25 | about 1,050 | about 240 |
| of which place names | 114 | 143 | about 1,100 |
| of which Irish words and terms (*coarb*, *erenagh*) | 0 | 0 | about 400 |
| of which Spanish or Italian words | 863 | 172 | 8 |
| **First slice at most (persons and Latin)** | **about 590: 99.13% to 99.36%** | **about 1,860: 95.69% to 98.89%** | **about 5,930: 95.10% to 98.46%** |
| With places and Irish terms as well | 99.40% | 99.13% | 99.30% |
| Unread words allowed at the 99.5% gate | 1,272 | 291 | 883 |

These are ceilings: they assume the sources hold every name and Latin word of the book. They will not. What is likely to be missing:
- ***Teresa*:** minor sixteenth century people (Cetina, Reinoso, Brianda), and *Doña* read as "Dofia" (149 times, an OCR confusion, not a reference matter). The biggest single block is Spanish (863), which the reference does not cover; adding Spanish to the sampled foreign languages is a separate question for the owner, not part of this design.
- **Huber:** the modern scholars of the bibliography (Kerval 214 times, Locatelli, Scaramuzzi, Facchinetti) are probably not in Wikidata with a *Catholic Encyclopedia* ID. Bibliographic Latin (*Typis*, *Informatio*) is not in the Vulgate or the Missal. Huber's Latin could already count through the approved foreign-word sample today; the reference would make that pass smaller.
- **Plummer:** short forms such as *Maed*, *Coem*, *Aed* and *Rua* (about 950 together) need a look in context: they may be names printed that way, or halves of names. The place names (*Breifne*, *Rossinver*, *Drumlane*) need the Irish place sources (Hogan's *Onomasticon*), not Wikidata persons.

So on its own, no slice brings any of the three books through the gate. Its value is that it removes the largest block of honest false alarms for every future book, so the vision pass and the hand pass deal with the remainder. *Teresa* already passed (99.73%, PR 214) with the vision pass. For Plummer and Reeves, persons **and Irish places** matter more than Latin; the owner chose persons and Latin first and Irish places when Plummer is next to finish (decision 2). Before a batch is committed, `ref-measure` replaces these ceilings with measured figures.

## Owner decisions (December 7, 2026)

The owner answered the five open questions of this proposal on December 7, 2026 ("Approval all your picks"):

1. **Read gate rule (section 3): approved.** A word counts as read when it is in a sourced reference entry, both OCR engines read it the same way, and a checked sample of that book's own page images (at least 10% of the distinct forms and at least 30) is all correct; if any sampled form is wrong, every form is checked by hand.
2. **First slice: persons and Church Latin.** Irish places come later, when Plummer is next to finish.
3. **Sources:** the Wikisource transcription of the 1913 *Catholic Encyclopedia* is approved now. GeoNames and Pleiades (sources that need a credit line) are deferred until a places slice is built. The other sources in section 2 stay proposed until the owner approves each one.
4. **Licence:** `data/reference/` stays out of the CC0 open data (`data/open/`) for now; the files are used only inside the build.
5. **Downloads:** the owner approves each source download separately. Nothing is downloaded or built until the first download has its own approval.
