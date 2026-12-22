# Sertillanges, La vie intellectuelle (ia-lavieintellectue00sert-ne): French read check, 22 December 2026

Scan lavieintellectue00sert, body leaves 10 to 255. Title page (leaf 8): A.-D. Sertillanges, La vie intellectuelle, son esprit, ses conditions, ses methodes, Editions de la Revue des Jeunes, Paris. No date on the title page; leaf 9 gives the imprimatur of 9 March 1921 and "Copyright by Revue des Jeunes 1921". Year 1921.

Read gate: 99.98% (60,008 words, 13 unread), above the 99.5% gate. The words come from the two OCR engines; no hosted model supplied any word.

What this pass did. The earlier build still had 403 places where the two engines disagreed and both readings were dictionary words, or only the second engine's reading was. For each of the 339 page lines involved, the local vision model (gemma4:12b, run on the home PC) read the cropped line image. A change was made only when the model's reading of the line matched the second engine's form better than the build's form. Result: 177 lines changed, for example Ton to l'on, Faction to l'action, Contrat to Contraint, besicles to bésicles, pardonnes to pardonnés, oeuvre to œuvre. Lines where the model did not favour the second engine, where the form was not unique in the line, or where only the build's form was a word were left as built. Running heads left in the body by the earlier build were dropped (about 190 lines). Footnote lines whose only difference was capital letters were left alone.

Not done: line-end hyphen fragments such as "ré pandre" were not rejoined beyond what the scorer already does, and a manual proofread has not been made; the hosted text says "Not a manual proofread".

Files: sertillanges-line-reads.json (the local model's line readings, key leaf:line), sertillanges-line-changes.json (build line and changed line).
