# Footnote restore: Summa Contra Gentiles, First Book

Repaired: corrected-text.txt. Backup: pre-footnote-restore.txt. 19 blocks changed (of 193), logged in ledger.csv as footnote-restored-from-reading.

## Counts (individual notes; each counted once, in the order tried)
- total: 714
- confirmed by Tesseract: 508
- confirmed by uocr (not by Tesseract): 179
- identical to the original reading only: 8
- restored from the reading: 19
- taken from the second engine: 0
- removed: 0
- duplicates removed in this pass: 0

## Restored notes (leaf: re-typed -> original reading)
- 17: `1 2 Top. i. 5.` -> `1 2 Top. 1. 5.`
- 45: `1 8 Phys., l.c.` -> `1 8 Phys., I.e.`
- 62: `3 Timæus xli.` -> `3 Thua-us xli.`
- 89: `1 Cœl. Hier. ii. 3.` -> `Cel. Hier. ii. 3.`
- 98: `4 l.c.` -> `* I.e.`
- 102: `2 1, i. 5.` -> `2 i, i. 5.`
- 103: `6 1a Metaph. i. 5.` -> `6 ia Metaph. i. 5.`
- 110: `1 1 Phys. ii. 10.` -> `1 i Phys. ii. 10.`
- 116: `4 3 De Anima viii. 1.` -> `4 3 De Anima viii. i.`
- 129: `1 Phædo xlviii., xlix.: Timæus (D., p. 204).` -> `1 Phædo xlviii., xlix.: Timeus (D., p. 204).`
- 144: `4 Rom. iii. 4; cf. Ps. l. 6.` -> `4 Rom. iii. 4; cf. Ps. 1. 6.`
- 147: `1 Ch. l.: In evidence . . . p. 109; Sum. Th. P. I., Q. xiii., A. 8.` -> `1 Ch. 1.: In evidence... p. 109; Sum. Th. P. I., Q. xiii., A. 8.`
- 154: `2 Cf. ch. l.` -> `3 Cf. ch. I. *`
- 162: `1 Chs. xlix., l.` -> `1 Chs. xlix., 1.`
- 167: `5 1 Phys., l.c.` -> `5 1 Phys., I.e.`
- 171: `4 Ch. l.` -> `* Ch. 1.`
- 172: `2 Ch. l.` -> `2 Ch. 1.`
- 210: `2 Ps. xv. 11.` -> `2 Ps. xv. n.`
- 224: `4 Sum. Th. P. I., Q. x., A. 1.` -> `« Sum. Th. P. I., Q. x., A. I.`

Leaves with unconfirmed notes: 17, 45, 62, 89, 98, 102, 103, 110, 116, 129, 144, 147, 154, 162, 167, 171, 172, 210, 224. Missing footnotes: none found among the re-typed notes.

Several restored notes now show OCR errors again (I.e. for l.c., 1 for l, n for 11, Thua-us, stray * and « markers, lost note number on leaf 89). That is what the method requires.

## Candidates for a single correction (not applied)
- leaf 62: both engines read `Timeus xli.`; the reading has `Thua-us xli.`
- leaf 45: Tesseract `8 Phys., lc.`, uocr `18 Phys., l.c.`; reading `I.e.`
- leaf 98: Tesseract `Lc.`, uocr `I.c.`; reading `I.e.`

## Greek
Leaf 174 footnote `τῷ ἐναντίῳ`: kept; uocr has the same letters and accents. Tesseract reads `r@ évavrío`. No footnote listed as Greek unclear.
Leaf 117: the earlier notes mention Greek typed from the image there. It is body text (Θεὸς, θεᾶσθαι), not a footnote, so nothing was changed; uocr for leaf 117 reads the same Greek.

## Uncertainty
- Matching ignores punctuation and case, so punctuation, capitals and spacing inside kept notes are not engine-verified.
- Short notes (`Ch. xiii.`, `Ibid.`) are matched anywhere on the leaf, so the match shows the words are on the page, not that they are at that note's position.
- Note splitting and the pairing with the original were done by script and then by hand for the restored notes. Leaf 221 (first note printed without a number) was split by hand.
- "Identical to original only": leaf 11 `1 A few examples will suffice to illustrate to wha`; leaf 99 `6 Ps. lxxii. 1.`; leaf 149 `4 Cf. ch. lxvii.`; leaf 185 `3 x. 1.`; leaf 211 `2 Sum. Th. P. I., Q. xxi., A. 3; I.-II., Q. xxx., `; leaf 215 `5 Ch. lxxxii.`; leaf 215 `6 iv.; v. 4.`; leaf 226 `4 Chs. lxxxi., lxxxii.`.
- Removals of original footnote pieces made during the earlier check (including duplicates) were not re-audited.

## Byte-identity check
Outside [Note: ...] lines, corrected-text.txt is byte-identical to pre-footnote-restore.txt.
