# The Sinner's Guide (sinnersguide00luis): page check notes

## Title page (leaf 7) and approbations (leaf 8)
- THE SINNER'S GUIDE. / BY / Ven. LOUIS OF GRANADA, O.P.
- A NEW AND REVISED TRANSLATION BY A FATHER OF THE SAME ORDER.
- BOSTON: / T. B. NOONAN & CO. / 1885.
- The printed year is 1885, not the catalogued 1886. The file header still says 1886 (not altered).
- No edition statement or printer line on leaf 7 or 8. Dominican arms (VERITAS; LAUDARE BENEDICERE ET PRAEDICARE).
- Vidimus et Approbavimus: Fr. C. H. McKenna, O.P., Fr. J. L. O'Neil, O.P., Revisores Deputati, Neo-Eboraci, 15 Nov. 1883.
- Imprimatur: Fr. M. D. Lilly, O.P., Prior Provincialis, Provinciae S. Joseph, 15 Nov. 1883.
- Imprimatur: John J. Williams, D.D., Archbishop of Boston, by his Vicar-General, Boston, 22 Nov. 1883.
- Copyright, 1883, by C. H. McKenna.

## Changes
ledger.csv: 1,371 rows (word 659, punctuation 315, other 251, split-word 75, heading 56, running-head 6, front-matter 5, stamp-removed 4). Some rows revise or revert earlier rows. Leaf numbers on rows filled late were located by matching against the second reading and may be off by a leaf. "other" includes footnote lines moved after the paragraph they split. File header, START and END lines unchanged.

Footnote marks: OCR letters (t, +, T to dagger; $, X, % to double dagger) were converted by pattern on footnote lines. Most, not every one, were then seen on the image. Those found on leaves with no image were reverted.

## Step D tally
All 84 crop sheets (1,004 places) viewed. No per-place tally was kept. Comparing each record's context with the final text: about 330 unchanged, about 670 changed, 4 not comparable. "Changed" includes later nearby punctuation fixes and footnote moves, so it overstates the places where the flagged word was wrong.

## Headings (step E)
- Chapters I-XLVIII are all present, in order, with numerals and titles.
- CHAPTER VI (leaf 78) not checked against an image. Openings on leaves 366 and 392 also have no image (headings present, unchecked).
- Missing: "Section IV. Confidence in God." in ch. XLII (leaf 440, no image).

## Step G error-rate sample (random.seed(1886)), counted after A-F and before fixing
| leaf | words | word | punct | other | slips |
|---|---|---|---|---|---|
| 24 | 283 | 0 | 0 | 0 | none |
| 104 | 238 | 0 | 1 | 1 | "kingdom," printed, period in text; spurious paragraph break |
| 135 | 285 | 0 | 0 | 1 | paragraph split by footnote |
| 164 | 242 | 0 | 0 | 1 | paragraph split by footnote |
| 202 | 281 | 0 | 1 | 1 | "Conf.,”" ; footnote split |
| 266 | 283 | 0 | 1 | 1 | "reproof.”" ; footnote split |
| 321 | 306 | 1 | 1 | 1 | "we would"; "at hand. He"; footnote split |
| 360 | 286 | 0 | 0 | 0 | none |
| 412 | 276 | 1 | 0 | 2 | "absentium"; body paragraph marked as a note, paragraph break lost |
| 489 | 281 | 1 | 1 | 1 | "people"; "armed to"; footnote split |
| total | 2,761 | 3 | 5 | 9 | |

17 differences = 6.2 per 1,000 words (word 1.1, punctuation 1.8, other 3.3). Without the six footnote splits: 4.0. Word counts are from the Tesseract reading. All sample slips are fixed. A later sweep fixed footnote splits and /' quote misreadings across the book; the rate was not re-measured, so it describes the text before that sweep.

## read_trust (step H)
Disagreements per 10,000 words: 40.6 (before 75.7); word-against-word 24.9 (before 43.0).

## Unclear or unchecked places left as they were (no image)
- leaf 25: the same sentiment. f Therefore; footnote "t 3 Kings xix. 13."
- leaf 78: CHAPTER VI opening garbled: "rated we must add that of election, or prerated we must add that of election, or predestination" (first words of the chapter are missing or doubled)
- leaf 108: "+ 2 Kings vii."; "My mercies from it.”f"
- leaf 179: "a good conscience/’ If pagan"
- leaf 198: "oppressors/’ f"; "T Isaias xiv. 2."
- leaf 229: footnote "Ps. xxxvi. 25.." (leaf approximate)
- leaf 260: "us: **If a man ask"
- leaf 271: "not to obtain mercy/’ *"
- leaf 304: footnote "t Baruch iii. 16-20." (leaf approximate)
- leaf 324: "knoweth Me.”f"; "t Jer. ix. 23, 24."
- leaf 351: "wages, f Do"; "+ Tobias iv. 15."
- leaf 419: "immortality* Such"
- leaf 428: "thy steps/’*"
- leaf 440: heading "Section IV. / Confidence in God." absent from the text; not supplied
- leaf 449: "canst not have/’"
- leaf 456: "are you called, f Remember"
- leaf 464: "t Osee vi. 6."
- leaf 465: "of words/’ says Solomon"; "not want sin.^*" (leaf 401 or 465)
- leaf 470: "holy Fathers/’"; "virtue*." 

## Body leaves (21-494) with no image (98)
22, 25, 31, 32, 39, 47, 63, 66, 67, 73, 78, 87, 88, 103, 108, 110, 124, 125, 136, 167, 179, 191, 192, 198, 199, 206, 231, 238, 240, 242, 243, 254, 258, 260, 264, 265, 271, 274, 283, 294, 295, 304, 307, 315, 317, 320, 322, 324, 325, 328, 338, 344, 345, 349, 351, 354, 356, 359, 363, 366, 368, 369, 371, 372, 374, 377, 380, 381, 390, 392, 395, 398, 401, 407, 409, 414, 419, 421, 423, 424, 425, 428, 434, 436, 440, 445, 448, 449, 456, 464, 465, 469, 470, 476, 483, 488, 490, 492

These pages were not proofread; they had no doubtful place but residue is visible on some (list above). Footnote moves and a few split-word joins were also applied on them without an image.

## Fitness
- Fix before publishing: ch. VI opening (leaf 78) and the missing Section IV heading (leaf 440). Both need those two page images.
- The catalogue year should be 1885.
- Footnote marks and inline footnote references are only partly regular ([Note: ...] blocks and bare lines).

## Added after the helper's pass (checked on page images of leaves 78, 366, 392, 440)

- Leaf 78: the opening of Chapter VI was garbled around the drop capital; restored from the page: "TO all the benefits which we have just enumerated we must add that of election, or predestination,".
- Leaf 440: "Section IV." restored above "Confidence in God."
- Leaves 366 and 392 (chapter openings XXXV/XXXVIII area) looked at; headings agree with the print. Chapters I to XLVIII all open with their printed first words.
- Full-page sample: 10 leaves, 2,761 words, 3 word slips, 5 punctuation, 9 other (six of them paragraphs split by a footnote) = 6.2 per 1,000, so 99.38% (words alone 99.89%). Counted before those slips and a later book-wide sweep of footnote splits were fixed.
- For the hosting record: the title page is dated 1885 (Boston: T. B. Noonan & Co.), not 1886 as catalogued; copyright 1883 by C. H. McKenna; "A new and revised translation by a Father of the same Order"; imprimatur of Archbishop Williams of Boston, 22 Nov. 1883. The file header still says 1886 and needs correcting at hosting.
- About 20 footnote marks on pages with no image are still misread (listed above), and 94 body pages with no flagged place were not looked at.
