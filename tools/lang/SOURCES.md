# Word lists the read gate uses (committed; CI uses only these)

Each file is a list of distinct word forms, one a line, in the form `tools/transcribe_scan.py` compares (`norm_word()` for Greek and Hebrew, `fold_word()` for Latin). Only isolated word forms are kept: no sentences, verses, tags or morphology. They let a Greek, Hebrew or Latin word of Scripture count as read when the scan's OCR spells it as the text does; they never check a page, so the page-image checks (`verifiedWords`, `foreignWords` samples) stay. Rebuilt with `python3 tools/build_lang_vocab.py --src <downloads/lang> --out tools/lang --only sblgnt,lxx-swete,wlc,vulgate`. `manifest.json` has the counts and source commits. Owner approval: December 11, 2026.

| File | Forms | Source | Licence and attribution |
|---|---|---|---|
| `grc-sblgnt.txt` | 23,906 | The SBL Greek New Testament, via MorphGNT (https://github.com/morphgnt/sblgnt, commit aaed91e) | SBLGNT text © 2010 Society of Biblical Literature and Logos Bible Software, licensed CC BY 4.0 (https://sblgnt.com). Only the word forms are kept, not MorphGNT's tags (CC BY-SA). |
| `grc-lxx-swete.txt` | 56,941 | Swete's Septuagint, "The Old Testament in Greek" (https://github.com/nathans/lxx-swete, commit 26bad3e) | The repository is MIT-licensed; Swete's text is in the public domain. |
| `heb-wlc.txt` | 53,941 | The Westminster Leningrad Codex as the OpenScriptures Hebrew Bible (https://github.com/openscriptures/morphhb, commit db6c5c9) | WLC text public domain; OpenScriptures morphology CC BY 4.0 (not kept). Cantillation marks are dropped; vowel points are kept. |
| `la-vulgate.txt` | 46,406 | The Clementine Vulgate (https://github.com/theunpleasantowl/vul-complete, commit 0eb32a6) | The Clementine text is in the public domain. The repository has no licence, so only the public-domain text's word forms are used. |

Not committed, by the owner's decision: Perseus and First1K Greek and Perseus Latin (CC BY-SA 4.0, share-alike) and the Hunspell dictionaries (MPL/LGPL/GPL). They stay on the owner's PC and enter only through the optional `--lang-vocab` and `--hunspell` flags, never in CI.
