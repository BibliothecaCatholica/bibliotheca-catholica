# Vie de saint Raymond de Pennafort (ia-viedesaintraymon0000cons-ne), 23 December 2026

Scan viedesaintraymon0000cons, leaves 6 to 85 (title page, publishers' notice, three chapters, closing note; leaf 86 is the table of contents and leaves 88 onward are the publisher's catalogue). Title page (leaf 6): Vie de saint Raymond de Pennafort, troisième général de l'Ordre de Saint-Dominique, par le R. P. Constant des Frères Prêcheurs, docteur en théologie et en droit canon, Paris, Gaume et Cie, éditeurs, 3 rue de l'Abbaye, 1888. The publishers' notice says the life is taken from the Année Dominicaine.

## How the hosted text was produced
1. The home PC built the read from the Internet Archive OCR, with a second OCR (tesseract, fra+lat) chosen per line where it read more words, and a third (Unlimited-OCR-2) for 18 blocks the archive OCR skipped. 205 misreadings were corrected from page images by two readers (handFixes in the source record). Read rate 99.59% (69 unread of 16,800 words) against the French Hunspell gate of 99.5%. The PC's text is `text.txt` here (commit 89ea1fdd, sha256 dd6249cd9cee9e60bbfe495f656edc38f1d2184794051163bd7bd345fa6e6522); its notes are in `README.md`, with `ia-viedesaintraymon0000cons-ne.spec.json` (the PC's `spec.json`, named by edition like the Regole spec), `drop.json`, `subs.json` and `unmatched-fixes.txt`.
2. On December 23 a page-spot pass settled places that no reader had seen whole: each was read from the page image by two independent readers who had not seen the OCR, and the hosted text takes only the readings on which they agreed (December 22 owner decision, rule 12). 33 changes are listed in `page-spot-log.json` and in the source record under `pageSpotFixes`, by leaf, old wording, new wording and reason:
   - the title page (PARIS restored, "Ci" read "Cie");
   - leaf 34 (Pierre II, Innocent III, "plus d'un combat", "encore portée", "malheureux prince", "cause excommuniée");
   - leaf 55 and 56 ("frères et des frères mineurs", "Grégoire s'était empressé");
   - leaves 81 and 82 ("stupéfait", "et n'ose", "se lève");
   - leaf 63 (n'avait), leaf 22 (a doubled opening removed), leaf 64 (a running head glued to "assu-" removed and the word joined);
   - the headings of chapters I, II and III and the two epigraph references on leaves 12 and 30 ("Sagesse, c. I, v. 1"; "S. Luc, c. XVII, v. 9");
   - noise removed where the page has no note (leaves 30, 40, two noise blocks, one noise fragment, one stray running head of p. 73);
   - eight words or paragraphs split at a page turn joined (the page-turn entries), with the page number "VI" removed from the notice;
   - one typo of the PC text ("dévait" to "devait"), flagged for the next page check.
3. The hosted bytes are the PC's text with those changes and one header sentence updated to say that a further group of places and headings was corrected by two independent readers on whole pages. sha256 of the hosted file e86bc8e347752cdec8737ed025573e1fcb50a7f99ebad2f63318d53eb8305caf.
4. The read gate (99.59%) was measured on the PC's text and was not measured again on the hosted text. The record keeps readGate as measured and says so.

## Known limits
- Not a manual proofread. Residual OCR slips that no page reader has yet seen remain: "Éipiphanie" (last paragraph), "Innocent LIT", "Phumble" (for l'humble), "1e il est vrai", and others; the header says 47 paragraphs keep a word the tool could not read.
- Footnotes are fused into the text where the OCR set them: a note on Raymond's kinship with the counts of Barcelona runs over a page turn into the body (hosted blocks 31 to 33), the "Crevit mecum miseratio" note sits inside a sentence (69 and 70), a note on the first Redeemers sits in a sentence (77), and another is split by a page turn (142 and 143). Moving them needs the hosted layout; the English follows the French order.
- Words lost at page turns inside a sentence ("arro-", "it 4 1e", "EPA") are left marked, and a syllable may be missing.
- Latin quotations (Diligite justitiam, Qui se humiliat exaltabitur, Justum deduxit, Funiculus triplex) are as the scan prints them and were not checked word by word.
- The French gives some dates that differ from the usual ones (Jordan of Saxony died 1237, Valencia fell 1238); the book is hosted as printed.

## English translation (ia-viedesaintraymon0000cons-ne-en)
Claude Fable 5.2 drafted it in eight batches of whole blocks and read it through a second time (59 blocks changed); 166 blocks, one for each French block, in order. Checks run with `tools/translation_checks.py`; the flags that remain after the names map are numerals that are OCR debris in the French and capitalised French words that are not names, each listed with its reason in the translation's source record. Back-translation of eight blocks and a read of ten more are logged there. No full English translation of Constant's life was found; Dyson, Stars in Saint Dominic's Crown (1897), is a shorter English life and was not consulted. The English is labeled machine-assisted and not human-reviewed.
