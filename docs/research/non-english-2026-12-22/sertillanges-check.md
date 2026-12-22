# Sertillanges, La vie intellectuelle: corrected read (ia-lavieintellectue00sert-ne-r2), 22 December 2026

Scan lavieintellectue00sert, body leaves 10 to 255. Title page (leaf 8): A.-D. Sertillanges, La vie intellectuelle, son esprit, ses conditions, ses methodes, Editions de la Revue des Jeunes, Paris; no date on the title page; imprimatur 9 March 1921 and "Copyright by Revue des Jeunes 1921" on leaf 9.

## Why the first version (-ne, 99.98%) overstated its quality
Two gaps in tools/transcribe_scan.py, both found on 22 December 2026:
1. Line-end hyphens were rejoined only when the joined word was in the English-based word list, and accents were stripped first. For French almost nothing rejoined: about 690 split words ("con-dense", "vé-rité") stayed hyphenated.
2. A word with a hyphen inside was never checked at all (the token pattern does not match it), so a misread split such as "Tindi-vidualisme" or "pos-jsible" counted as read.
The dictionary-valid-but-wrong words (Ton for l'on) were a third effect, found in the first line check.
Five words recorded as verified in the first version were forms that no longer appear in the text.

## What the corrected read changes
- Two opt-in spec keys in the scorer: rejoinLanguage (the language's dictionary decides the line-end rejoin, accents kept, elided l', d' prefix dropped) and checkHyphens (each part of a hyphenated word must be a known word, a word checked on the page or a word of the language). Both are off by default so pinned texts do not change.
- With them the honest first score was 99.84% (93 unread forms); after correcting the real misreads from the Tesseract French engine read on full-width line crops (for example Tindi- became l'indi-, grait became girait, itrécit became trécit, chevétrées became chevêtrées, acconmio- became accommo-, jsible became sible), the score is 99.98% with 12 unread forms.
- Remaining unread forms: sim-pKfier (page: plifier), poir, rafrai-chie (page: rafraîchie), ju-gez-en, -bilité, s'entrainer, Philosophica, ticipant, mai-trisée (page: maîtrisée), enti:•, Qu'oppo-serai-je, hu-miliez-vous. Several are real words the scorer cannot join; the accents are lost in the OCR layer.
- Known weaker spots the checks still pass, because both halves of a split word are words: about twenty splits such as labo-reuses, commer-cants (commerçants), réflé-r, for-cat, do-ant. Not corrected.

Earlier in the day: 177 lines were changed where the local vision model's reading of the line image matched the second engine's form (Ton to l'on, Faction to l'action, Contrat to Contraint and so on), and about 190 stray running heads were removed.

Not a manual proofread.
