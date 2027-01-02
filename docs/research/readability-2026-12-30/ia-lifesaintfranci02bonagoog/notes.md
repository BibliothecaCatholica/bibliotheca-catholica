# Page check: St Bonaventure, The Life of Saint Francis (lifesaintfranci02bonagoog)

Files: `corrected-text.txt` (checked), `original.txt` (as received), `ledger.csv` (every change, with leaf).

## Serious defect found and repaired
- Leaf 34: the uocr reading fell into a repetition loop. "He re- mouth him that had been fain to kiss his feet." stood about 529 times and replaced almost the whole page (paragraphs 6 end, 7 and 8 of chapter II). Removed, and the page restored by script from the Tesseract reading of that leaf, with two single corrections.
- The book is therefore about 58,600 words with header (was 64,933), not 65,000.
- Any other book rebuilt from uocr readings should be checked for the same loop.

## 1. Title page facts
- Leaf 11, title page: "The LIFE of SAINT FRANCIS BY SAINT BONAVENTURA"; "MDCCCCIV. PUBLISHED BY J. M. DENT AND CO: ALDINE HOUSE. LONDON. W.C".
- Leaf 5: "THE TEMPLE CLASSICS / THE LIFE OF SAINT FRANCIS BY SAINT BONAVENTURA".
- Leaf 6: "Published under the Auspices of The International Society of Franciscan Studies (British Branch)".
- Leaf 231: the translation made "by Miss E. Gurney Salter", who "has added the marginalia and the Note which follows. September, 1904. Bedford Street, London." The note is signed "E. G. S." (leaf 233).
- No printer's name seen on leaves 1-14 or 226-233.
- Header (untouched): "By Bonaventure", "First published 1263", "J. M. Dent, 1904"; names no translator or series. It also says 86 paragraphs keep an unread word and 22 misreadings were corrected by hand; that describes the earlier pipeline and does not match this text. The edition note should be rewritten (translator, margin notes left out).

## 2. Changes by kind (302 ledger rows)
| kind | rows |
|---|---|
| margin-note words left out (leftovers removed) | 178 |
| word | 53 |
| hyphen | 24 |
| numeral | 17 |
| running head or signature | 7 |
| paragraph break | 7 |
| lost body words restored | 6 |
| punctuation | 4 |
| text from engine | 3 |
| footnote placement | 3 |

Archaic forms the engine had changed: Oftimes to Ofttimes, astonished to astonied, behaved to behoved, always to alway, Yes to Yea, forgot to forgat, innocence to innocency, illuminating to illumining, importantly to importunately, contenned to contemned.

Method: all 17 sheets (196 flags) viewed. The whole text was also aligned by script with the Tesseract reading of every leaf, and the disagreements reviewed; doubtful ones were checked on page crops. Not every Tesseract disagreement was checked on the image: most were plain engine noise.

## 3. Margin notes
- (a) Six REVIEW rows: all correctly kept. Five are the contents pages (leaves 13-14), which the transcription does not include; leaf 183 "a Canon of the Cathedral Church" is body text and is in place.
- (b) 40 rows, random.seed(7): 39 right, 1 partly wrong (leaf 140 "preaching as": "as" was a body word; restored).
- Other body words lost in the rebuild, found by alignment and restored: leaf 198 "this Nicholas had cried with a loud voice, so soon as"; leaf 220 "Christ also made whole a woman in Sicily that"; leaf 211 "she"; leaf 231 "September, 1904."; leaf 233 "E. G. S.". Also leaf 212, the opening words of Miracles VII.1, and the leaf 229 footnote.
- (c) Leftover margin words were very common (178 rows). All found were removed.
- Limit: a body word that the removal took and Tesseract also missed would not show in the alignment.

## 4. Structure
- PROLOGUE, CHAPTER I-XV with titles, Miracles I-X, the HERE BEGINNETH / HERE ENDETH lines and TRANSLATOR'S NOTE are present and in order.
- Restored section numbers that were missing or read as "I.", "II.", "s.".
- One gap remains: chapter V has no "8." (leaf 65, number under an ink blot; left as read).
- Running heads inside the text removed (leaves 36, 95, 150, 163, 175, 215). Page-turn paragraph breaks checked against line indentation.
- Three footnotes that split paragraphs (leaves 43, 55, 155) moved after their paragraph; leaf 229 footnote added.

## 5. Final sample (random.seed(1904), one leaf from each tenth of 21-230)
Reader for all ten: Claude, from the whole page image against the text, after all other work. No sweep afterwards.

| leaf | words | word | punct | other | slips |
|---|---|---|---|---|---|
| 36 | 95 | 0 | 0 | 0 | |
| 55 | 270 | 0 | 0 | 0 | |
| 67 | 298 | 0 | 0 | 0 | |
| 104 | 303 | 0 | 1 | 0 | "as though: divinely" (page: ink speck, no colon); fixed |
| 110 | 297 | 0 | 0 | 0 | |
| 135 | 294 | 0 | 0 | 0 | |
| 151 | 233 | 0 | 0 | 0 | |
| 169 | 219 | 0 | 0 | 0 | |
| 207 | 271 | 0 | 0 | 0 | |
| 230 | 262 | 0 | 0 | 0 | |
| total | 2,542 | 0 | 1 | 0 | 0.39 per 1,000 words |

One reader on ten pages: the true rate is probably low but may be above this figure.

## Printed oddities kept
- Leaf 120: "all things whatsoever that has decreed to inflict upon me".
- Leaf 219: "for that hitherto thou has wrought".
- Leaf 138: "showed" (the book usually prints "shewed").
- Leaf 116: no closing quotation mark after "worthy of being held."
- Leaf 61: "Sartianò".

## Unclear places left
- Leaf 65: section number "8." blotted.
- Leaf 223: no stop visible after "restored his speech" at the foot of the page.
- Leaf 96: the mark after "failed him" may be a comma or semicolon (left as "him,").

## Cosmetic, not changed
Straight and curly double quotes are mixed through the text.
