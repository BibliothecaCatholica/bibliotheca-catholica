# Cavalca, Disciplina degli spirituali (Milan, 1838): restoration and English, December 30, 2026

Scan: Internet Archive `disciplinadeglis00cava` (Milan: G. Silvestri, 1838; leaf = printed page + 28).

## What happened
- The first read (home PC, Dec 24) kept 50,056 words; a count of ten random pages found only 77.4% of their words. Large parts were missing or out of order.
- Dec 30: model readers (Claude Sonnet 5.5 and Fable 5.2) re-read from the page images: the prologue and first chapters (pages 1 to 21), eight lost pages (27, 33, 39, 75, 97, 120, 127, 159), the end of page 31 with page 32, the whole Trattato (171 to 225, rebuilt in order) and the thirty sonnets (226 to 255). The rest of the Italian is the first read. The result is about 56,200 words (English about 64,400).
- Comparison with the archive's own text: a scripted word comparison of all model-read pages; 89 places where the archive had a real word that differed from our reading were settled on the page images (all matched our readings except two on page 206, fixed). Where the archive's word was not a word, the difference was not looked at one by one. A trigram gap check of the whole archive text against ours lists every stretch of 18 words or more that we lack: they are all Bottari's dedication and letter, footnotes, and the advertisements at the back, except one body passage (end of page 31 and page 32) that was found this way and restored.
- Page sample: nine random pages (70, 73, 82, 129, 130, 145, 146, 148, 151) read blind from the images and compared with the text: 2,309 words, 10 slips, 99.57%. The Trattato, sonnets and first 21 pages are outside that sample.
- Not included: printed footnotes of variant readings, Bottari's dedication and letter, the index and advertisements. The printing's twentieth folly is headed XXI by a slip; here XX.
- English: first draft of the 340 blocks the first read kept (Dec 24), the rest translated Dec 30; translation checks 424/424 blocks, 37 flags cleared by class (translation-check-flags.json); a blind back-translation of four blocks (back-translation-4-blocks.json); a fresh Fable 5.2 reader compared 30 blocks, 0 serious and 12 minor notes, nine wording fixes applied (reader-check-30-blocks.json).
- No earlier English translation was found (Internet Archive and web); HathiTrust and WorldCat could not be searched from the cloud.

Working files (readings, scripts, final block list): `/mnt/project-files/translations/first-time-in-english/disciplina/restore-2026-12-30/`.

## Word-level pass (Dec 30, evening)
Every word difference between our model-read pages and the archive's text where both sides are real words (254), plus every word of ours found nowhere in the archive text (91), 344 items on 122 pages, were settled by a separate reader on the page images: 339 matched ours, two were fixed (ucciselo p184, ruggire p209), two were already right in the final text (conscienzia p98, vadia p158) and one was left (cale p232). About 25 pages were only partly re-inspected (the reader ran out of image views), and 'cale' on p232 is ambiguous in the worn type. 409 same-length differences where the archive's token is a non-word close to ours were counted, not looked at. Results: wordpass-results.json.
