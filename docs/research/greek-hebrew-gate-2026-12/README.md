# Greek and Hebrew in the read gate (December 11, 2026)

Owner decision: the 99.5% read gate must cover Greek, Hebrew and other scripturally relevant scripts, not only the Latin alphabet. Latin-language words already count because they use the Latin alphabet.

## What changed in the scorer

- `WORD` still matches only the Latin alphabet. New `SCRIPTS` patterns match Greek (monotonic and polytonic) and Hebrew (consonants with points and cantillation; the maqaf ends a word). Syriac and Coptic: **not added**. None appears in any hosted text (checked all 157 files in `data/texts`) or in any measured held text; a row in `SCRIPTS` adds one when a text needs it.
- Greek and Hebrew words are in `words` and, when unread, in `unknownWords` and `flagged`. `readGate.scripts` gives words, unread and rate for `latin`, `grc`, `heb`.
- A line of Greek or Hebrew is no longer dropped by `body()` as noise (it had no two Latin letters).
- Second-OCR line choice (`unread()`) counts unchecked Greek and Hebrew as unread, so an engine is not preferred for producing Greek it did not get checked.
- `python3 tools/transcribe_scan.py x --rescore` scores every hosted scan record again (CPU, no network); output in `rescore-hosted.jsonl`. `tests/test_transcribed_scans.py` now fails if any hosted record fails the new gate.

## Design choice for the owner: what the gate applies to

Recommended: **the whole text, and each script in it on its own** (`SCRIPT_GATE = 'each'`, the default in this PR); switch to `'overall'` with one constant. Why: Greek is a tiny share of a book. 200 Greek words, all misread, in a 100,000-word book score 99.80% overall and pass.

**Languages are reported, not gated.** French, German, Italian, Spanish, Portuguese and Latin use the Latin alphabet, so their words are already in the overall rate. The per-language table in `readGate.languages` rests on a guess from stopwords and spelling (`tools/read_languages.py`), which is wrong at the edges (a Latin name in an English page may be called Italian), so a gate on it would fail books for the guesser's mistakes. The gate stays on things that can be checked without a guess: the text, and its scripts.

## What the counting does (scorer version 2)

- **Scripts.** Greek (monotonic and polytonic) and Hebrew (pointed or not) are words. A line of Greek or Hebrew is print, not noise. Syriac and Coptic are not added: none is in any hosted text (all 157 files checked) or measured held text; one row in `SCRIPTS` adds either.
- **Accents.** Version 1 matched ASCII letters only, so "rémischen" was two fragments and "Maréchal" was never unread (the gap `docs/research/gate-damage-2026-11/` found). Now a Latin-alphabet word keeps é è ê ë à â ç î ï ô û ù œ ä ö ü ß ñ ã õ á í ó ú inside it. An accented word is read only if the proofread hosted texts use it, a person checked it on the image, or an approved list for its passage's language has it. German (ä ö ü ß), French (é è ç and the circumflexes), Italian (à è ì ò ù), Spanish (ñ, á é í ó ú) and Portuguese (ã õ ç) need this care; OCR often turns è into é and ò into ó, so a word list matters more than a sound-alike check.
- **Normalising.** Greek is compared as NFC (oxia becomes tonos), lower case, one sigma, with the OCR's variant letters ϑ ϐ ϰ ϕ ϱ ϖ mapped to θ β κ φ ρ π; Hebrew without cantillation (an unpointed reading finds a pointed word). Accents and vowel points are kept: a wrong accent is a misreading. This applies to the word lists too.
- **Languages.** `tools/read_languages.py` gives each word the language whose stopwords and spelling cues are densest within 4 words either side (en, fr, de, it, es, pt, la; at least 3 hits and more than English, else English). Dependency-free, same result in CI and locally. `lingua` is used only locally.
- **Lists.** `--lang-vocab DIR` (Greek, Hebrew, Latin and per-language lists) and `--hunspell DIR` (LibreOffice dictionaries through `spylls`) are optional; without them the scorer and CI behave as before. A list word counts as read only in a passage detected as its language, so a French word in an English page is still unread. A record names the lists used (`readGate.languageLists`).
- **Foreign-word samples** accept `spa`, `por`, `grc` and `heb` besides `lat`, `ita`, `fra`, `deu`.
- **Guard for engines that invent Greek.** A Tesseract `eng+grc` run reads English small capitals as Greek ("EPITOME" as ΕἸΡΙΤΟΜῈ). Any Greek an engine proposes counts as unread until checked or found in a list, and the second-OCR line choice does not prefer a line only because it reads as Greek (`unread()` counts it). The rule for a later PR that adds the Greek pass: take a Greek reading only where the eng-only run left junk at that spot or an in-repo guess (`read_languages`) and the list lookup agree; here the junk test is the existing archive.org word being unread.

## One table: sources, packs, licences, what each unlocks

Everything is already on the PC in `~/bibliotheca/downloads/lang/` (owner approved December 11; nothing fetched by this PR). "Committable" means a word list made from it may be committed to the site repository with attribution; the others stay outside it (CC BY-SA lists carry a share-alike obligation the owner must approve; Hunspell dictionaries are MPL/LGPL/GPL and are read in place). Coverage counts come from `coverage.json` here.

| Item | Licence | Size | Unlocks | Measured here | Repo |
|---|---|---|---|---|---|
| Tesseract `eng` `lat` `fra` `deu` `ita` (installed) | Apache-2.0 | 4.0, 3.1, 1.1, 1.5, 2.6 MB | the second OCR already in use | in use | n/a |
| Tesseract `grc` | Apache-2.0 | 7.1 MB | polytonic Greek OCR | the peer's trial read 109 Greek tokens on 40 Percival pages; false positives on small capitals | n/a (local data) |
| Tesseract `ell`, `heb` | Apache-2.0 | 7.2, 5.2 MB | modern Greek (not needed); Hebrew OCR | no Hebrew in any measured text | n/a |
| Tesseract `spa` `por` `frk` `syr` `gle` `enm` `frm` `ita_old` `spa_old` `nld` | Apache-2.0 | 15 to 23 MB each (`syr` 2.2, `gle` 4.5) | Spanish, Portuguese, Fraktur German, Syriac, Irish, Middle English, Middle French, old Italian and Spanish OCR | only `gle` and `frk` have a known use (Irish editions, Fraktur German citations); none of the others appears in a hosted or measured text | n/a |
| SBLGNT (`sblgnt`) | text CC BY 4.0 | 23,906 forms | Greek New Testament words | with the hosted texts: 120 of 1,044 OCR-2 Greek tokens read; with this list 445 alone | yes, with attribution |
| Swete's LXX (`lxx-swete`) | MIT; text public domain | 56,941 forms | Septuagint words | 419 alone; SBLGNT + LXX + hosted texts: 568 of 1,044 (54%) | yes |
| WLC Hebrew Bible (`morphhb`) | WLC public domain; tags CC BY 4.0 | 53,941 forms | Hebrew words, pointed and bare | no Hebrew in any text to test on | yes, with attribution |
| Clementine Vulgate (`vulgate`) | text public domain (repository unlicensed: text only) | 46,406 forms | Latin of Scripture and the liturgy | held: 10,908 unread forms match (upper bound); hosted: 5 | yes |
| Perseus Greek (`perseus-greek`) | CC BY-SA 4.0 | 512,773 forms | classical and patristic Greek | adds 181 more tokens beyond SBLGNT + LXX (749 of 1,044, 72%) | **no** (share-alike) |
| First1K Greek (`first1k-greek`) | CC BY-SA 4.0 | 974,838 forms | Church Fathers' Greek | adds 97 more (846 of 1,044, 81%) | **no** (share-alike) |
| Perseus Latin (`perseus-latin`) | CC BY-SA 4.0 | 351,181 forms | classical Latin | held 25,829 (upper bound); hosted 10 | **no** (share-alike) |
| LibreOffice Hunspell `fr` `de` `it` `es` `pt` | MPL / LGPL / GPL, per dictionary | 180 MB repository | real French, German, Italian, Spanish, Portuguese words with all their endings | hosted: 0 of 4,198 unread; held (upper bound): fr 1,683, de 982, it 3,761, es 2,429, pt 2,031 | **no** (never copied) |
| `he_IL`, `el_GR` Hunspell | per dictionary | in the same 180 MB | modern Hebrew and Greek | not used: no modern text | **no** |
| `wordfreq` | code Apache-2.0, data CC BY-SA 4.0 | in the 382 MB venv | none needed | not used | no |
| `lingua-language-detector` | Apache-2.0 | in the venv | check of the stopword language guess (local) | not run in this PR | no |
| `spylls` | MPL-2.0 | in the venv | reads Hunspell dictionaries | used for the figures above | no |

What the numbers say. The lists add **almost nothing to the hosted books**: of 4,198 unread words in the 26 hosted editions only 15 (all Latin) are found in any list; the rest are names, OCR garbage and Latin-alphabet junk that no dictionary has. Their real use is **held books** (43 editions, 61,335 unread forms; 29,236 match some list as an upper bound, mostly Latin from the big classical corpus, so the true gain is smaller and needs passage context), and **Greek**: with the lists, 81% of the Greek OCR-2 read is found; the other 19% includes real misreads (πειρονδῶς, ἀπψυχείσας), which is the check working. A list is a vocabulary check, not a page check: a misread that happens to be a real word still passes, so the sample rule (`foreignWords`) stays for languages.

Recommended keep: SBLGNT, Swete's LXX, WLC and the Vulgate word lists (all committable; about 180,000 forms, about 3 MB as text files) as the repository's script vocabulary; keep the CC BY-SA Greek and Latin lists and the Hunspell dictionaries local, as optional `--lang-vocab` and `--hunspell` inputs. The second PR would commit the four lists with attribution and add the builder run to the docs.

## Impact on hosted works (CPU re-score, scorer version 2)

Columns: recorded rate, rate with accented words and Greek or Hebrew counted, words with an accent that version 1 never checked, Greek, and the unread/total words in each non-English language the guess found (at least 5 words). Hosted status is unchanged.

| Edition | Recorded | Version 2 | Accented unread | Greek | Other languages (words/unread) | Passes |
|---|---|---|---|---|---|---|
| `ia-butler-1842-eulalia` | 100.00% | 100.00% | 0 | Greek 2 words, 0 unread |  | yes |
| `ia-cathencyc-1907-advent` | 100.00% | 99.93% | 1 |  |  | yes |
| `ia-cathencyc-1911-o-antiphons` | 100.00% | 99.87% | 1 |  |  | yes |
| `ia-doweagree0000gkch` | 99.99% | 99.99% | 0 |  |  | yes |
| `ia-generallyspeakin00ches-r2` | 99.61% | 99.61% | 0 |  |  | yes |
| `ia-generallyspeakin00ches` | 99.61% | 99.61% | 0 |  |  | yes |
| `ia-gkcasmcbeingcoll0000gkch` | 99.54% | 99.52% | 10 |  |  | yes |
| `ia-highpointsofmedi00wals-r2` | 99.64% | 99.63% | 13 |  | fr 18/2, la 12/0 | yes |
| `ia-highpointsofmedi00wals` | 99.64% | 99.63% | 13 |  | fr 18/2, la 12/0 | yes |
| `ia-jameslaynezjesui00fich` | 99.57% | 99.55% | 26 |  | es 105/40, fr 34/6, de 9/2, la 8/0 | yes |
| `ia-johnenglandameri00gran` | 99.66% | 99.58% | 46 |  |  | yes |
| `ia-moldersofmedieva00cass` | 99.59% | 99.57% | 7 |  | fr 36/5, de 7/2 | yes |
| `ia-mysteryofiniquit00furf` | 99.52% | 99.49% | 18 |  | fr 23/5, de 8/3, it 7/2, la 7/1 | **no** |
| `ia-outlineofsanity0000ches` | 99.89% | 99.89% | 0 |  |  | yes |
| `ia-prayer00moor` | 99.67% | 99.66% | 6 |  | fr 11/1, la 7/0 | yes |
| `ia-resurrectionofro0000gilb-r2` | 99.67% | 99.67% | 1 |  |  | yes |
| `ia-resurrectionofro0000gilb` | 99.67% | 99.67% | 1 |  |  | yes |
| `ia-rightswrongsinin00haas` | 99.62% | 99.62% | 1 |  |  | yes |
| `ia-robertlouisstev00nicogoog` | 99.94% | 99.94% | 0 |  |  | yes |
| `ia-samueljohnson00chesuoft` | 99.61% | 99.61% | 0 |  | fr 7/0 | yes |
| `ia-selectancientiri00meye` | 99.98% | 99.91% | 12 | Greek 2 words, 0 unread | de 26/0, fr 7/1, es 5/0 | yes |
| `ia-simplicitytolsto00chesuoft` | 99.86% | 99.86% | 0 |  |  | yes |
| `ia-superstitionsofs0000unse-q9f6` | 99.90% | 99.88% | 3 |  | la 94/12 | yes |
| `ia-thackeray-1890-eulalia` | 100.00% | 100.00% | 0 |  |  | yes |
| `ia-thingwhyiamcatho00ches-0-r2` | 99.74% | 99.74% | 4 |  | fr 5/1 | yes |
| `ia-thingwhyiamcatho00ches-0` | 99.74% | 99.74% | 4 |  | fr 5/1 | yes |

**Only one book changes status: Furfey, *The Mystery of Iniquity*, 99.52% to 99.49%.** Its accented unread words are zévytes, yvxwós (Greek read as accented Latin letters), Kraków, Ouvriére and others. Everything else stays at or above 99.5%; the closest are `ia-gkcasmcbeingcoll0000gkch` (99.52%) and Fichter (99.55%). `tests/test_transcribed_scans.py` lists Furfey in `BELOW_GATE_V2`; the list must stay true. The earlier proposal for note marks, symbols and glued digits (`gate-damage-2026-11`) is separate and still the owner's to decide.

For the other scans the Greek exposure is unknown from the CPU: only Furfey (11 Greek words, leaves 90, 91, 176, 184, 187, 189) and the councils have OCR-2 output. The full sweep is a GPU job for the runner.

## OCR engines

- Archive.org's OCR outputs no Greek letters (Percival's djvu has 0). Tesseract here has `deu eng fra ita lat osd`; the downloaded packs add `grc`, `heb` and the rest above.
- OCR-2 reads polytonic Greek (cached: Percival 142 pages, 1,044 Greek tokens over all cached books; Furfey 11 words, leaf 176 checked against the image). The peer's Tesseract `eng+grc` trial read 109 Greek tokens on 40 Percival pages.
- Whichever engine reads Greek, its Greek counts as unread until checked or found in a list.

## Method for the councils-hosting session

Take the Greek from OCR-2 or Tesseract `grc` for the note lines, list the distinct forms, draw the `foreignWords` `grc` sample with `--sample`, check it on the page images, and record any wrong form. The score reports Greek separately in `readGate.scripts.grc`; run with `--lang-vocab` to let SBLGNT, LXX and the other lists read the common words first.

## Second PR: the four committed lists (owner decision, December 11, 2026)

`tools/lang/` holds `grc-sblgnt.txt`, `grc-lxx-swete.txt`, `heb-wlc.txt` and `la-vulgate.txt` (about 181,000 forms, 2.9 MB), with `SOURCES.md` (source, commit, licence and attribution of each) and `manifest.json`. `vocabulary()` loads them, so CI and every local run use them; Perseus, First1K and the Hunspell dictionaries are not committed and enter only through `--lang-vocab` and `--hunspell`. `tools` is repo-only (not deployed). Tests check that exactly these four files exist, each is in `SOURCES.md` and the manifest, and every word is in the comparison form.

**Effect on hosted books: none.** Re-scoring the 26 hosted records with the lists gives the same figures as without them (the lists find Greek and Hebrew words only where a scan has Scripture Greek or Hebrew, and the hosted texts have none unchecked). Their value is for the next books: Percival's Greek (54% of the Greek OCR-2 read is found in SBLGNT, LXX and the hosted texts together), Hebrew citations and Latin Scripture.

**Furfey and PR #257.** #257 adds verified words to the Furfey spec and run record under `docs/research/`; it does not change the hosted `data/sources/ia-mysteryofiniquit00furf.json` or its text. So merging #257 first leaves `BELOW_GATE_V2` true: hosted Furfey is still 99.49% under this scorer (checked by merging the branches). None of the 18 accented unread forms in the hosted text (Ouvriére, Probléme, Schóningh, yvxwós and others, mostly accent misreads) is in #257's verified words, because it verified the page readings, not these OCR forms. Whether a new `-r2` Furfey edition built from #257's spec passes under this scorer has to be measured; the likely answer is yes, since those forms are exactly the misreads a page check corrects, but it is not measured here. When an `-r2` edition passes, remove Furfey from `BELOW_GATE_V2` in the same PR as its hosting.

Note: `tools/lexicon` (the verified-readings lexicon) is separate and unchanged by this PR.

## Added December 12: books hosted after this was first measured

Re-scored after merging `main`. These pass as a whole and fail the per-script rule on Greek nobody has checked on the page image:

| Book | Overall | Greek words | Unread |
|---|---|---|---|
| `ia-dialoguesofsaint00greg` (Gregory, Dialogues) | 99.57% | 1 | 1 |
| `ia-OnThePriesthood` (Chrysostom) | 99.96% | 1 | 1 |
| `ia-fivebooksofsiren42iren` (Irenaeus) | 99.51% | 16 | 13 |

Hosted status is unchanged; the owner decides. Checking those 15 words against the page images would bring all three back over the gate.

Re-scored with the four committed lists on December 13, 2026: `ia-OnThePriesthood` (Chrysostom) now passes the gate, so it is removed from `BELOW_GATE_V2`. Its status as hosted is unchanged. Gregory and Irenaeus stay on the list.
