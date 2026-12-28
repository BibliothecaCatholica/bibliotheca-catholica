# Click-to-match (Academic view)

In the Academic view of a paired text the Latin stands beside the English. Click or tap a sentence and the sentence that
matches it on the other side lights up. A pale, dashed highlight means the match is less sure. Double-click a Latin word
(press and hold on a phone) for its meaning. The hosted texts are never changed: sentences are wrapped in `<span class="cm">`
at character offsets, and the text stays exactly as hosted.

First book: Augustine, *Confessions* (`pg-3296`, Pusey's English beside our Latin of the 1838 Oxford printing).

## Files

| File | What it is |
| --- | --- |
| `tools/align_sentences.py` | Cuts the paired passages into sentences, embeds them, aligns them, writes `data/parallel/sentences/<edition>.json` (offsets only, no body text). `--check` runs in `npm run build`: it fails when a hosted text changed after the alignment was made. |
| `tools/latin_words.py` | Lists the Latin word forms in a text and what each can be, with William Whitaker's short meanings: `data/latin-words/<edition>.json`. |
| `scripts/click-match.js` | The reader side. `scripts/library.js` calls `BCClickMatch.after(article, layer, edition)` after each paint of the Academic view. Nothing is stored or sent. |
| `tests/click-match.test.js`, `tests/test_align_sentences.py` | Pure parts: offset mapping, word under the pointer, sentence cutting, alignment. |

## How the matching works

1. Each paired passage (the groups already in `data/parallel/<edition>.json`) is cut into sentences at `.` `?` `!`
   (not after numbers, abbreviations or initials). Cutting at `;` and `:` as well was tried and matched worse, because the
   translator's clauses and the Latin's rarely end together (`--clauses` keeps it for experiments).
2. Every sentence is embedded with BGE-M3 (int8 ONNX, MIT licence, `Xenova/bge-m3` on Hugging Face: `onnx/model_int8.onnx` and
   `tokenizer.json`; pass the folder with `--models`). The two models first suggested for this, paraphrase-multilingual-MiniLM-L12-v2
   and potion-multilingual-128M, do not handle Latin: on 300 Wisdom verses (a known answer) the right Latin verse was the
   top match for the English 7% and 39% of the time. BGE-M3 got 98%.
3. Inside each passage the cheapest monotone alignment is found by dynamic programming (moves 1-1, 1-2, 2-1, 2-2, 1-3, 3-1
   and skips), cost = 1 minus cosine, scaled by the size of the link, plus a small penalty when the lengths do not fit.
4. A link is "sure" when its cosine reaches 0.62 (0.66 for links that join several sentences), otherwise "unsure" and shown pale.
   Nothing is hidden.

## How good is it (Confessions, Dec 28 2026)

2,359 links join 3,321 of 3,322 English sentences to 3,286 of 3,289 Latin ones. 2,323 links are sure and 36 are pale.

Hand check by reading the Latin and the English (not by score): 111 sure links, none wrong (66 read at both ends, 45 by their
openings). All 36 pale links were read: 19 right, 2 partly right, 15 wrong. Most of the 15 sit where the passage pairing
the links start from already puts the wrong English against the Latin, so pale links also work as a list of places to
re-check that pairing. About half of the links join more than one sentence on a side (translator and Latin cut
sentences differently); those are shown as one unit, not guessed apart.

### Proslogion group and Consolation (Dec 28)

- *Cur Deus Homo* (`ia-stanselmeproslog00anseuoft-r2`, the paired part of the Anselm edition): 1,088 links, 1,081 sure, 7 pale. 50 sure links read at both ends: 50 right (18 of them are the speaker labels "Boso." and "Anselm."). The 7 pale: 3 right, 4 wrong. The English edition still carries OCR hyphen splits ("com comparison", "un understood"); that is in the hosted text, not the matching.
- *Consolation of Philosophy* (`pg-14328-r2`): 954 links, 829 sure, 125 pale. 50 sure links read: 50 right. 25 pale links read: 24 right, 1 partly right. Pale here is mostly the verse songs, where the English is a rhymed paraphrase and the similarity is lower though the match is right.

### Bernard and the Schroeder councils (Dec 28)

- *On Loving God* (`ia-saintbernardlove00bernuoft-r2`): 197 links, 153 sure, 44 pale. The English is a free rendering, so links are right in substance but about 1 in 10 of the 40 sure links I read was off by a sentence at one edge (the Latin carries Scripture citations the English leaves out, and the reverse). Pale links: about half wrong. Usable, weaker than the other books.
- Schroeder, *Disciplinary Decrees of the General Councils* (`ia-disciplinarycouncils`): 945 links, 907 sure, 38 pale. 50 sure links read: 48 right, 2 doubtful (a Latin citation opening one link). Pale: about 60% right.
- Scripture abbreviations ("Psal.", "Matth.") no longer end a sentence; the Confessions, Cur Deus Homo and the Consolation were realigned with the same result (the counts did not change).

## Keyboard and size

One tab stop on the first sentence; arrows step through sentences and show each match; Enter or Space shows it again; Shift+W steps through the words of a Latin sentence and shows each meaning; Escape clears. Extra download when Academic opens: about 48 KB gzipped for the Confessions' sentence file plus 6 KB of script; the word list (about 380 KB gzipped for the Confessions) loads only on the first word lookup.

## Word meanings

Whitaker's WORDS data (`DICTLINE.GEN`, `INFLECTS.LAT`; "freely available to anyone who wishes to use them, for whatever
purpose", github.com/mk270/whitakers-words). The builder matches each form as stem plus ending by Whitaker's own rules, and
writes the forms of *sum* by hand (his program builds them in code). 94.5% of the 16,303 forms in the Confessions get a
meaning; the rest are names, Greek or Hebrew words, and printing errors. A form can be several words (*inquietum* is
*inquietus* far more often than *inquies*), and the card lists the dictionary's candidates without looking at the sentence.
Wiktionary (kaikki.org) would add more but was not reachable from the build machine.

## Adding a book

1. `python3 tools/align_sentences.py EDITION --models DIR` (about 2 minutes for a book the size of the Confessions, 4 CPU cores).
2. `python3 tools/latin_words.py EDITION --whitaker DIR` (DIR holds Whitaker's three data files).
3. Read 50 links, both ends. Fix the cutting rules or the paired passages, not single links.
4. `npm run build` runs `--check`.

The reader picks the files up by edition id; a book without them keeps the plain Academic view.
