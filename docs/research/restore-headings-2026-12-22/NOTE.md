# Restored headings, December 22, 2026

Two texts from the batch 3 branch (antigravity/host-batch-3, head c5eddc6a647) were rebuilt from the scan with their headings put back. Nothing else was changed in the two specs except the hand fixes below, and the scorer is the one in main.

Why the headings were gone: transcribe_scan drops a line that repeats on three or more pages as a running head or library stamp. A chapter or session heading repeats (CHAPTER I. in each of the three parts of The Coward, SESSION THE ... under a running head SESSION VI.), so it was taken out. The fix is a hand fix that keeps the line as a heading (`heading: true`, reading equal to the scan line) and the spec key keepRepeatedCapitals, so the heading is not removed as a stamp.

The Coward (ia-coward00bens-0): 26 chapter headings put back, Part I chapters I to VIII, Part II I to IX, Part III I to IX, each as "CHAPTER N." before its first paragraph. Score 99.98%, as before; 46 words added (the headings).

Trent, Dolman 1848 (ia-thecanonsanddecrees-trent-dolman): the 8 missing session headings put back (SESSION THE SIXTH, TENTH, THIRTEENTH, FOURTEENTH, SIXTEENTH, SEVENTEENTH, TWENTY-FIRST, TWENTY-FOURTH), so the Bull of Indiction and Sessions I to XXV are all there (26 units). No session text was lost with them: the lines after each heading ("Celebrated on ...") were already in the text. Checking the scan, the same filter had also removed every decree chapter heading ("CHAPTER III."): 197 of them are put back as headings, and one lost summary line on leaf 449 ("Bishops, except in case of illness, shall confer Orders in person.").

Known gap in Trent: the scan's line list has no clean "CHAPTER N." line for about 40 chapter numbers (for example the VII between VI and VIII on leaf 303 to 306, the IV between III and V on leaves 322 and 323), because the OCR misread or merged them. Those are not put back; they need a look at the page images. Session text is complete; only those chapter numerals are missing.

Other lines in the text differ slightly from the batch 3 version (a few OCR forms such as "attempt" for "dttempt", "Rem esse" for "Uem esse"); these come from rebuilding without the third OCR engine, and each is a better reading.
