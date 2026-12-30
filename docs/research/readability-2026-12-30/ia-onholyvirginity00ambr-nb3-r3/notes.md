# On Holy Virginity (scan onholyvirginity00ambr): readability clean-up

## Title page as printed
ON / Holy Virginity: / WITH / A BRIEF ACCOUNT OF THE LIFE / OF / St. Ambrose; / (FROM WHOM THE TRACT IS DERIVED.) / BY ALBANY J. CHRISTIE, M.A., / FELLOW OF ORIEL COLL., OXFORD. / OXFORD: / JOHN HENRY PARKER. / MDCCCXLIII.
Verso: OXFORD: PRINTED BY I. SHRIMPTON.

## Corrections (ledger-reader.csv, 620 rows)
footnote calls 241; garbled note or running-head paragraphs removed 103; word/character replacements 74; text taken by script from engine readings 73; punctuation 63; paragraph joins and breaks 60; front matter removed 4; title block 1; heading order 1 (CHAP. XIII. had landed after its chapter's opening).
Some rows bundle several small fixes; the kinds are assigned by script and are approximate. Leaf numbers on removed-paragraph rows were located by script.
All 39 judge places and 11 unlocated flags were resolved (lost footnote letters or note junk).

## Opening and end
- Title block rebuilt and reordered; "ON HOLY VIRGINITY: WITH A BRIEF ACCOUNT OF THE LIFE OF" completed, dedication initials "A. J. C." restored, Latin of the dedication and epigraph corrected.
- Kept: imprint, dedication, epigraph, Life of St. Ambrose, Preface, Contents (rebuilt from engine reading, corrected), the work, and the closing statement about the profits of the edition.
- Removed: the Bookkeeper deacidification notice at the end (leaf 116). Library stamps and pencil shelfmark are not in the text.

## Footnotes
The printing uses letters, running on from page to page; written as [a] after the word. One "[Note: ...]" paragraph per printed page (71), placed after the body paragraph holding that page's last call. Note text comes by script from the engine readings (second engine, with Tesseract for a few lines), single corrections from the page.
244 calls, 243 note entries. The one difference is printed: page 39 (leaf 83) calls "t" twice for one note. No note lacks a call.

## Final measure (random.seed(1843), one leaf from each tenth of leaves 45-108)
Counted before fixing. Words are approximate (engine token count of the page, notes included). Not independent: the same reader made the corrections; pages were read at half size.

| leaf | page | words | word | punct | call | note | other |
|---|---|---|---|---|---|---|---|
| 48 | 4 | 260 | 0 | 0 | 0 | 0 | 0 |
| 52 | 8 | 268 | 0 | 0 | 0 | 0 | 0 |
| 63 | 19 | 277 | 0 | 0 | 0 | 0 | 0 |
| 69 | 25 | 290 | 0 | 0 | 0 | 0 | 1 |
| 76 | 32 | 274 | 0 | 0 | 0 | 0 | 0 |
| 78 | 34 | 263 | 0 | 0 | 0 | 0 | 0 |
| 87 | 43 | 245 | 0 | 0 | 0 | 0 | 0 |
| 93 | 49 | 232 | 0 | 0 | 0 | 0 | 0 |
| 101 | 57 | 243 | 0 | 0 | 0 | 0 | 0 |
| 107 | 63 | 269 | 0 | 0 | 0 | 0 | 0 |
| total | | 2621 | 0 | 0 | 0 | 0 | 1 |

Slip (leaf 69): false paragraph break between "with a blessing." and "The soul is still thrilling". Fixed afterwards.
Rate: 1 in 2621 words = 0.38 per 1,000.
The sample covers the work proper only, not the Life or Preface, where the footnotes are much denser.

## Printed oddities kept
"for I man a sinful man"; "analagous"; "Revelations"; "recal"; "groveling"; "cypher"; call "t" twice on page 39; note "Matt. xi. 28." without "St."; note t on leaf 22 opens a parenthesis it never closes; "St. Peter i. 17—19".

## Unclear / unconfirmed
- Leaf 27, note g: "Ep. 42, § 13" (the mark after 42 may be a comma or a speck).
- Greek: none found in the text.

## Still possibly wrong
- Note numerals were checked by eye against the page images while working, not in a separate second pass.
- Italics are not marked.
- No sweep was run after the sample fix.
