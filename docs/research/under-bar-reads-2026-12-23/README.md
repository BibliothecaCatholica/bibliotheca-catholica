# Finished reads under the 99.5% bar (Dec 23, 2026)

65 reads that finished on the home PC with a read rate under 99.5%. The texts are exactly as the scorer wrote them (nothing hand-fixed, nothing hosted):
`texts/<edition>.txt`, with the source record in `sources/<edition>.json` (method, scores, flagged blocks) and every unread form with its count in `unread-words/<edition>.json`.

`score-detail.csv` has one row per book: words, unread words, and how many of the unread words are
- capitalised forms (mostly personal and place names the scorer's vocabulary does not know),
- words that a Latin, French, Italian, German or Spanish word list reads (real foreign words in English books),
- other (the likeliest misreads and old spellings).
The split is a rough sort, not a hand check.

Rebuilt Dec 23 from the cached OCR with the current scorer, so a few rates differ slightly from the first runs. The OCR-2 server was off; cached OCR-2 pages were used. No pull request.
