# Reference files

Sourced Catholic reference lists shared by the tools. Design and owner decisions: [docs/REFERENCE-FILES.md](../../docs/REFERENCE-FILES.md). These files are used only inside the build. They are not part of the CC0 open data (`data/open/`; decision 4).

| File | What | Built by |
|---|---|---|
| `sources.json` | the source register: licence, what is taken, the SHA-256 of the downloaded file, and the owner's approval | by hand |
| `persons.json` | persons: printed headword, forenames, name variants, links to `data/saints.json` and hub authors, source page and revision | `tools/reference/ce1913.py --assemble` |
| `latin/forms.tsv` | Church Latin word forms, each with the source page and revision where it is printed | `tools/reference/ce1913.py --assemble` |
| `excluded.tsv` | strings a review found doubtful, with the reason; never assembled | by hand |
| `build/check.json` | the record of the last full spelling check | `tools/reference/check_reference.py --source` |

## First slice (December 2026)

The only source so far is the Catholic Encyclopedia on English Wikisource. Only pages that Wikisource marks Proofread or Validated are used: 741 of 13,250, almost all in volume 1. The other pages are raw OCR with misreads, so their text is left out. Names from all volumes come instead from the 11,629 article titles, which Wikisource editors typed.

How the slice was built, all on Paladin:
1. Download through the Wikisource API (`fetch_ce1913.py`).
2. `ce1913.py` proposes persons by a rule: a bold headword whose lead has a birth, death or floruit mark, or a title such as Saint or Pope.
3. A local model (`gemma4-agent`) sorts the same leads on its own, without seeing the rule's answer. A person is kept only when the rule and the model agree.
4. Article titles (all volumes) are sorted by two local models of different families (`gemma4-agent` and `local-uncensored`); a title is kept only when both call it one person.
5. Latin forms come from italic passages that have at least two strong Latin words and no French, Italian, Spanish or German marker.
6. Claude checked a 40-entry sample of the persons and every Latin form.

## Checks

- `python3 tools/reference/check_reference.py --source ce1913-wikisource=DIR` runs on Paladin. It finds every headword, forename, variant and Latin form letter for letter on the page and revision it cites, and writes `build/check.json`.
- `tests/test_reference.py` runs in CI. It checks the register, the schema, and that `build/check.json` records a clean check of exactly the committed files.

Nothing reads these files yet. The read gate's use of them (rule approved December 7, 2026) comes in its own pull request.
