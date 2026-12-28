# Apologetics reads from the home PC, December 28, 2026

Five finished reads (BC-A-002 Daniel, 003 Balmes, 004 Lessius Consultation, 005 Lessius Rawleigh, 027 Cusa). Raw material only: none of these is a hosted text and none has been checked against the page images.

Each folder holds:
- `measure-score.json`: the read gate's score detail (words, unread count, per-language rates, line choices, unread forms).
- `leaves/NNNN.djvu.txt`: the archive.org text of each scored leaf (line by line, as the scan's OCR gave it).
- `leaves/NNNN.ocr2-raw.txt`: Unlimited-OCR-2's raw reading of the leaf, where it was run (layout marks kept).
- `joined-raw.txt`: the leaves joined mechanically in order (OCR-2 where it exists, else archive.org text). Nothing edited or supplied; running heads and page numbers are still in. The tool's own cleaned text does not exist yet: the hosting step has not been run on any of these.
- `leaf-to-printed-page.json`: leaf index (0-based position in the archive djvu.xml, same as the cache file numbers) and the printed number found at the top or bottom of the leaf, with the most common leaf-minus-printed offsets. Detected by pattern only; not verified.

Scores (readGate.readRate, scorer version 2 of tool commit 584c53e227f, English-first vocabulary): Balmes 99.77% (CPU fast gate); Daniel 88.21%; Lessius Consultation 84.42%; Lessius Rawleigh 84.02%; Cusa 64.23%. Daniel, Lessius and Cusa are Latin or mixed, and the scorer then counted Latin as unread; a rescore with the newer scorer (PR 637) lifted Latin books by 11 to 14 points in tests.
The SUMMARY.md line for Daniel says 62.37%: that is wrong (it took the lowest score among measure files newer than a stamp, which was another book's). The measure file says 88.21%.

Page offsets (leaf minus printed page, most common): Daniel 15, Balmes 19, Lessius Consultation 21, Lessius Rawleigh 19 (folio numbering, scattered), Cusa unclear (folios).
