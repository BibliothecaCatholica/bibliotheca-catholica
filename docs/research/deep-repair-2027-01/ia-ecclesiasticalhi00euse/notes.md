# Eusebius, Ecclesiastical History (Cruse, New York 1856): full read against the page images

January 2, 2027. New edition `ia-ecclesiasticalhi00euse-r3`, replacing `-r2` (PROJECT-RULES rule 1). Scan: `ecclesiasticalhi00euse` on the Internet Archive. No OCR was run.

## Method

The hosted text was cut into numbered blocks with an estimated leaf each. Eight readers (Claude Sonnet, two at a time, about seventy leaves each) compared every block with whole-page images (1,200 px) and zoomed bands, and wrote each change as one logged line: a replacement (old words, new words, leaf) or a footnote moved to the paragraph that calls it. A script applied a line only if its old words occurred exactly once. `readers-brief.txt` is the brief they worked from; `ledger-page-read.csv` holds all 2,056 changes. Words were decided on the page image only, never from memory or another edition. The printing's spelling is kept.

Afterwards Claude Fable read seven whole pages against the result (printed pages xiv, 44, 127, 146, 307, 322, 344; about 2,300 words): no slip found. Seven leftover marks found by a scan of the merged text were settled on the page in the same way.

All Greek and Hebrew words the read gate did not know (152 places, 139 forms) were then compared letter by letter with zoomed whole-line crops by two further readers (`greek-check-brief.txt`, `greek-check-1.tsv`, `greek-check-2.tsv`); nine fixes came of it.

## What changed

- Broken words, stray marks (`^`, `•`, `}`), running heads and page numbers inside the text, lost paragraph breaks.
- Footnotes gathered in `[Note: ...]` blocks after the paragraph that calls them.
- Greek that had been read as Latin-letter debris is now Greek, as printed. The printing sets most Greek without accents.
- Three chapter titles that the old text lacked are back (Book V ch. XI, Book VII ch. XIX and XXV); eleven chapter titles in the contents follow the corrected headings.

## Kept as printed (printer's slips)

"geneology", "Ecclesiactic", "archœology", "endeavourning", "had seen he Lord", "on acconnt", "sufciently", "Jerusalam", "Anxentius", "enduriug", "carniverous", "suscessor", "threatented", "midde", "ragarded", "experiened", "interpeter"; in Greek ομοδογουμενοι and αντιδεγομενοι (leaf 15, a delta-shaped letter where lambda belongs), κοθολικη (leaf 321), μαθηυα (leaf 562), φιλοπονημαπος.

## Doubts left open

- Leaf 15: νοθοι, the fourth letter may be printed as epsilon; too small to be sure, left.
- Leaf 301: Δαβιδ, the capital may be printed as Lambda or be a Delta whose base did not ink; left.
- Hebrew on leaves 421 (מחסה) and 450 (ומבחר): tiny type, one letter each not certain; left as read.
- Damaged type read from what is left of the letters: leaves 82 (full stop after "Syriac language"), 95, 116, 149-150, 163, 173 ("Peter,"), 241, 263, 270, 288, 336, 362, 375-380, 382, 429, 474, 478, 489, 495, 521.
- Readers A and F lost some page images from their working memory late in their stretch and did not take a second look at leaves 24-40 (footnote placement) and 386-424. The recheck pages xiv (leaf 30) and 344 (leaf 400) were chosen from those stretches and were clean.
- The scan photographs some pages twice; the text has each once.
