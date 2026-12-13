# Re-transcribing the five Faded Page texts from their Internet Archive scans (H3)

Run records branch. No PR. The cloud side builds the one batched PR that retires the `fp-` editions. No Faded Page
notice is removed from any hosted file; these are new texts only.

| Faded Page edition | IA scan | Agreement now | New edition id | Leaves (0-based) | Printing on the scan |
|---|---|---|---|---|---|
| fp-20240310 The Jesuit Martyrs of Canada | jesuitmartyrsofc0000devi | 93.9% | ia-jesuitmartyrsofc0000devi | 6-272 | Third edition, Toronto, The Canadian Messenger, 1925 (colophon 31 Oct 1925). Same as the library note. |
| fp-20090501 Footsteps at the Lock (Knox) | dli.ernet.531861 | 93.2% | ia-dli-ernet-531861-footsteps | 1-254 | Methuen, first published 12 Apr 1928; imprint lists a Fourth Edition (Cheap Form) 1933. Matches the library's later-printing note. |
| fp-20200364 The Queen of Seven Swords | queenofsevenswor0000ches | 96.8% | ia-queenofsevenswor0000ches | 4-53 | Sheed & Ward, London and New York. **No printing year is printed in the scan** (a pencilled "1933" below the imprint; IA metadata says 1926). |
| fp-20241220 Essays and Addresses (von Hügel) | dli.ernet.476361 | 97.5% | ia-dli-ernet-476361-essays | 2-329 | J. M. Dent & Sons, London; E. P. Dutton, New York. The "last reprinted 1949" line has not been read yet. Leaves 320-329 are the index. |
| fp-20170322 The Coward | coward00bens_0 | 98.6% | ia-coward00bens-0 | 4-479 | B. Herder, St. Louis, 1912, copyright 1912. Matches. |

Printings were read with Tesseract 5.3.4 from the page images (the Queen leaf 7 image was also looked at). The edition ids
follow `ia-<identifier>` because the text now comes from an Internet Archive scan; the Digital Library of India items use a
readable stem instead of the dotted identifier. Say if "-r2" is wanted instead.

## Tool change needed

The two Digital Library of India items name their files `<catalog number>-<title>_djvu.xml`, not `<identifier>_djvu.xml`.
`tools/transcribe_scan.py` on `origin/feat/transcribe-dli-file-stems` (commit ce85635) finds that stem. The jobs run with
`-Ref origin/feat/transcribe-dli-file-stems`.

## Jobs queued (2026-12-11), all `gpu-measure` (OCR-2), measure_dir `measure/gpu-fp`

`gpu-fp-jesuitmartyrsofc0000devi`, `gpu-fp-dli-ernet-531861-footsteps`, `gpu-fp-queenofsevenswor0000ches`,
`gpu-fp-dli-ernet-476361-essays`, `gpu-fp-coward00bens-0`. Specs: the `spec-*.json` files here (same as `~/bibliotheca/specs/`).

## Still to do (after the jobs land)

Hand pass to the 99.5% gate on CPU: ask-local (gemma4-agent) for suggestions, the vision pair for doubtful words, crop
check as review; no frontier text. One run record per title goes here.

## Added 2026-12-11 (owner approved): three more texts

| Hosted edition | Scan | New edition id | Leaves (0-based) | Notes |
|---|---|---|---|---|
| peo-trent-1848-r2 | cu31924029369760 (Burns and Oates issue of Waterworth's translation) | ia-cu31924029369760-trent | 274-562 | Bull of Indiction to the Confirmation. Historical essays (leaves 18-270) and the list of prelates and index (563-599) left out. English only; the scan's 1848 page numbers print at the head of each page. Printing year to be read from the title page by the vision pair. |
| ccel-npnf102-doctrine | selectlibraryofn0002unse (Christian Literature Co., Buffalo, 1887) | ia-selectlibraryofn0002unse-doctrine | 532-616 | On Christian Doctrine only (the City of God is not included); printed pp. about 515-597. Copyright page 1887 seen at leaf 5. |
| cc-pl24-1845-isaiah-prologue | IA `PatrologiaLatina`, "Patrologia Latina Vol. 24.pdf" (62 MB), PDF pages 13-15 | not queued | - | The tool has no PDF path, and fetching the 62 MB file needs the owner's OK. Needs a small page-render step, then three reads (Tesseract lat, OCR-2, Kraken tuned-05) compared. |

Jobs were queued in the order: Trent, On Christian Doctrine, Jesuit Martyrs, Queen of Seven Swords, The Coward, Footsteps,
Essays (queue files `a1-` to `a7-`, which the runner takes in name order, ahead of the older `gpu-b` jobs).

## Isaiah prologue (cc-pl24-1845-isaiah-prologue): Latin OCR comparison, 2026-12-11

Source: `Patrologia Latina Vol. 24.pdf` (archive.org item PatrologiaLatina, 62 MB, kept outside the repo at
`Documents\Bibliotheca\pl24-source\` and in `~/bibliotheca/cache/pl24/`; never committed). PDF pages 13 to 15 (columns 17-22) were
rendered with Windows' built-in PDF engine (the scan is JBIG2) to 3000 px, then 2200 px JPEGs. The three pages hold the
prologue plus the editor's footnotes and the end of the preceding preface.

Scored against the hosted collated text (the 965 words after the START marker; the hosted text leaves out the footnotes),
normalised (lowercase, ae/oe ligatures expanded, j to i, v to u, accents and punctuation dropped). "Bag-of-words recall" is the share
of the hosted words found anywhere in the reader's output (order does not matter, so two-column reading order cannot hurt it).
Line-end hyphen splits are not rejoined, so every reader is a little low.

| Reader | Where | Bag-of-words recall |
|---|---|---|
| Tesseract lat (5.3.4, psm 3) | CPU | 82.5% |
| Kraken tuned-05 (English-trained, fine-tuned) | CPU | 81.4% |
| Kraken base `catmus-print-fondue-large` | CPU | 87.6% |
| OCR-2 | GPU job `gpu-a8-pl24-isaiah` | queued, not run yet |

None reaches the 99.5% gate on its own. The hosted text was collated word for word against this scan, so it is the reference,
and the page needs a hand pass whichever reader is used. Kraken base is ahead of Tesseract lat here, and the English-tuned model
does not beat the base model for Latin. The OCR-2 job uses a synthetic cache item (`pl24-isaiah-prologue`: the three page images
plus a djvu-style text layer built from Tesseract lat), so its measure line will compare against Tesseract; the OCR-2 page text
in `~/bibliotheca/cache/uocr/pl24-isaiah-prologue/` is what gets scored here.

## The Queen of Seven Swords: printing decision (owner, 2026-12-11: "Yes, credit 1933")

The scan `queenofsevenswor0000ches` is the **1933 printing (MCMXXXIII)** by Sheed & Ward, London and New York (title page leaf 6,
read by both vision models and confirmed on the image). The work was **first published in 1926**. The re-transcription is
credited to the 1933 printing; the rights basis stays `pd-date`, from the 1926 first publication. The spec now has
`year` 1933 and `firstPublished` "1926".

Still to do, after the OCR-2 job `a4-queen` lands: compare the scan with the hosted fp-20200364 text, and list in the
residuals anything the 1933 printing adds or changes (a preface, a revised poem) so the owner can see it. This has not been
checked yet; no difference between the two printings is known.

## Run records, 2026-12-12: six of the seven passed the word gate; one of them is not complete

OCR-2 jobs ran overnight. The tool's read rate (the word gate) is below, then a comparison of the new text with the hosted
one. The new text was rebuilt on the CPU from the cached OCR (same specs, OCR-2 pages read from the cache), without any
hand fix yet. Per-book numbers, the unread-word paragraphs ("flagged", the residual list) and every difference of 12 words or
more are in `records/compare-*.json`; passages of 20 words or more that the new text lacks are in `records/missing-*.json`.

*Agreement* is the share of the hosted words matched in order. *Found* is the share of hosted words covered by some run of 4
words that also appears in the new text (order-independent, so moved footnotes do not count as lost). Front matter and Faded
Page notices are included in the hosted count, so neither figure reaches 100%.

| Book | Gate rate | Unread words / flagged paragraphs | Agreement | Found | What differs |
|---|---|---|---|---|---|
| Queen of Seven Swords (1933) | 99.99% | 1 / 1 | 96.69% | 97.11% | Front matter only (title page reads MCMXXXIII and a Sheed & Ward printers' line) and one footnote placed differently. **No added or changed poem or preface found.** |
| On Christian Doctrine | 99.81% | 136 / 70 | 99.22% (see note) | 99.28% | The new text also carries the NPNF page footnotes and each book's argument summary (about 5,500 words the hosted body does not have). |
| Jesuit Martyrs | 99.90% | 59 / 46 | 95.91% | 98.54% | Footnotes are placed at the page foot as `[Note: ...]`, the hosted text moves them to the chapter ends. |
| The Coward | 99.99% | 7 / 7 | 99.50% | 99.54% | Transcriber's notes and Faded Page front matter. One 21-word block at a chapter opening does not match in order; check it in the hand pass. |
| Footsteps at the Lock | 99.84% | 105 / 63 | 94.66% | 94.89% | **Not complete: about 1,400 words are missing (see below).** |
| Essays and Addresses | 99.97% | 35 / 30 | 98.34% | 98.85% | No missing passage of 20 words or more. |

**Christian Doctrine note.** The first comparison said 79.23%. The cause was not the page range (leaves 532-616 are the
work's own half-title to the end of Book IV). The hosted CCEL file carries, after Book IV, the City of God index of subjects and
texts and numbered footnote blocks; cut before "THE CITY OF GOD. INDEX OF SUBJECTS" and with those note blocks and numbers
removed, agreement is 99.22%.

**Footsteps: the word gate passed a text with holes.** Archive.org's OCR layer for `dli.ernet.531861` misses regions of 29
pages (mostly odd image numbers 0047-0089; list in `records/missing-pages-footsteps.json`), and the tool only reads the lines
that layer found. OCR-2 did read the missing text (1,309 of about 1,412 missing words were found on its cached pages), so it can
be recovered, but the tool needs to take OCR-2 lines that have no archive.org line, or the pages need a second layout source.
The gate only scores the words that are present, so 99.84% says nothing about completeness. **Do not host this one as it is.**
The same check found no missing passage in the other five.

**Trent** failed on a runner-side edit, was requeued (`a1-trent`) and is not in this table.

## Isaiah prologue: OCR-2 added

| Reader | Bag-of-words recall | Tool read rate |
|---|---|---|
| OCR-2 (job `gpu-a8-pl24-isaiah`) | **91.6%** | 85.49% |
| Kraken base | 87.6% | - |
| Tesseract lat | 82.5% | - |
| Kraken tuned-05 | 81.4% | - |

The 85.49% is the tool's read rate (share of words the library vocabulary knows), a different measure from the recall column,
so it cannot be set beside the other three. On the same measure OCR-2 is the best reader, ahead of Kraken base. A vision pass
is queued (`vision-pl24-isaiah-prologue-test-20261212-0924`), which starts from the tool's text with OCR-2's lines.

## Trent (Waterworth 1848): run record, 2026-12-12

Job `gpu-h3-cu31924029369760-trent` (rerun) finished at 09:34. Rebuilt on the CPU from the cached OCR-2 pages, English only,
leaves 274-562. Numbers in `records/compare-ia-cu31924029369760-trent.json`.

**The scan is missing a printed page, so this text cannot replace `peo-trent-1848-r2` as it stands.** Image 0544 (between
printed pp. 269 and 271) is a placeholder that says "Missing Page"; printed page 270, in Session XXV on Reformation, is not in
`cu31924029369760`. The new text lacks 319 words there (the hosted text has them). That page needs another scan of the same
printing. The word gate (99.84%) cannot see this.

| Measure | Result |
|---|---|
| Gate read rate | 99.84% |
| Unread words / flagged paragraphs | 151 / 90 (the residual list, in the record) |
| Agreement with hosted, from the Bull of Indiction on | 97.84% (96.66% counting the hosted front matter) |
| Hosted words found anywhere in the new text (4-word runs) | 98.23% |
| Completeness: OCR-2 body-text words that are in the output | 99.62% of 92,085; the one run left over is margin citations |

So, unlike Footsteps, the tool did not drop text that OCR-2 read on the pages that exist.

Other differences to deal with in the hand pass:
- The page-foot footnotes and margin citations are in the new text (as runs beginning "note ..."); the hosted text omits them.
- **The hosted text includes Waterworth's Preface (printed pp. v-viii, scan leaves 10-13). The spec's leaf range starts at
  the Bull (leaf 274), so the preface is not in the new text.** Adding it needs `leafRanges` (in the tool change on PR #261,
  not yet on main).
- The hosted file's transcriber notes are Hanover's and are not meant to carry over.

### Trent: page 270 supplied from a second scan, 2026-12-12

**Supplied leaf: printed page 270, from archive.org `thecanonsanddecr00unknuoft`** (University of Toronto copy), djvu leaf 537,
image 0538. It goes between images 0542 (p. 269) and 0543 (p. 271) of `cu31924029369760`, in place of the "Missing Page"
image 0544 (the placeholder sits after p. 271 in the file order; it stands for p. 270).

Same printing, checked on the CPU:
- Both title pages read "London: Burns and Oates, Ld. New York: Catholic Publication Society Company", no year.
- Pages 268, 269, 271 and 272 match leaf for leaf in the archive.org layers (word ratio 0.98-1.00, same line counts except
  where one scan has noise lines).
- Tesseract on both images: pp. 269 and 271 match at 0.98 and 1.00; pp. 268 and 272 at 0.84 and 0.93 with extra noise lines
  on one side. The sense runs on from p. 269 to p. 270 to p. 271.

The page was read by OCR-2 (job `gpu-h3-trent-p270`, about 1 minute, peak 13.2 GiB; spec `spec-h3-trent-p270.json`). Its text,
unedited, is in `records/supplied-leaf-trent-p270-ocr2.txt`. Its 319 body words match the hosted text's missing passage word
for word, and it agrees with the page image. The "Missing Page" gap can be filled by putting this leaf in; the page text is
not yet spliced into any built edition, and the tool has no supplied-leaf option.

**Printing note for the record:** both scans are the later Burns and Oates, Ld. issue, not C. Dolman's of 1848, although
archive.org dates them 1848. A source note for `-r2` should name the Burns and Oates printing. (`TheCanonsAndDecrees`, also on
archive.org, is catalogued as Dolman; it was not needed.)

**Preface (pp. v-viii):** waiting for `leafRanges` from the tool change on PR #261; nothing cherry-picked.

## Footsteps at the Lock: rebuilt with keepOcr2Only, 2026-12-12

**The tool came from branch `fix/keep-ocr2-only-lines` (head `595d368b9fc`), not from main. Rerun this on main after that
change merges.** Same spec plus `"keepOcr2Only": true`, run on the CPU from the cached OCR-2 pages. Numbers in
`records/keeponly-ia-dli-ernet-531861-footsteps.json`.

| Measure | Before (main) | With keepOcr2Only |
|---|---|---|
| Gate read rate | 99.84% | 99.96% |
| Unread words / flagged paragraphs | 105 / 63 | 27 / 23 |
| Words in the text | 65,265 | 66,993 |
| Agreement with hosted | 94.66% | 98.18% |
| Hosted words found anywhere (4-word runs) | 94.89% | 98.27% |
| Missing passages of 20+ words (hosted side) | 43 (1,412 words) | 5 (189 words) |

The tool kept 116 OCR-2 blocks, replacing 643 archive.org lines (a net 1,747 words). Of the five passages left, four are Faded
Page notes, the list of other books and the printing history. One is real text.

**Still missing, although OCR-2 read it** (checked: not in the output):
- image 0081: "apollos really so irrevocable they record moments and moments are always irrevocable"
- image 0083: the block beginning "at the junction i found the thing lying half hidden in the grass ... so naturally it
  occurred to me that the films might be yours"
- image 0107: "... leyland that gives him an hour to hurry along the tow path do what he came to do and get back" (21 words in the hosted text)

The completeness warning did **not** fire: output 66,993 words against 66,426 read by OCR-2 (ratio 1.0085), no short leaf. So a
text can pass it and still lack a few sentences. 98.81% of OCR-2's text-block words are in the output.

**Not ready to host yet:** those gaps need a hand pass, or a further tool change.

## Trent from C. Dolman's 1848 printing (the base text), 2026-12-12

**Use this one for `-r2`.** archive.org `TheCanonsAndDecrees`: the title page reads "London: C. Dolman, 61, New Bond Street.
MDCCCXLVIII." Page 270 is there and no page is a "Missing Page" placeholder. Its canons (djvu leaves 271-559) match the Burns
and Oates scan leaf for leaf, with one more leaf for p. 270. It is a different setting of type, with small differences of
punctuation and footnote marks. Spec `spec-h3-trent-dolman.json`; job `a0-trent-dolman` (19 min, peak 13.4 GiB); rebuilt on
the CPU from the cached OCR-2 pages. Numbers in `records/compare-ia-thecanonsanddecrees-trent-dolman.json`. The Burns and
Oates text above, with its supplied p. 270, is kept as the cross-check witness.

| Measure | Result |
|---|---|
| Gate read rate | 99.78% |
| Words | 95,020 |
| Unread words / flagged paragraphs | 209 / 140 (the residual list, in the record) |
| Agreement with hosted `peo-trent-1848-r2`, from the Bull on | 98.63% (97.43% counting the hosted front matter) |
| Hosted words found anywhere (4-word runs) | 98.93%; no missing passage of 20+ words |
| Completeness: OCR-2 body-text words in the output | 98.91% of 93,480; the one run left over is margin citations |
| Against the Burns and Oates witness | 96.86% in order; 97.93% of the witness is found here. What differs is p. 270 (absent there) and margin-note clumps |

**Must be fixed before hosting:**
- **The scan's "Digitized by Google" stamp is in the text** (about 69 places, some garbled), inside running sentences. The tool
  has no rule for it; it needs a tool change or hand fixes, checked against the page. It also raises the unread and flagged counts.
- Page-foot footnotes and margin citations are in the text (runs beginning "note ..."), as in the other Trent build.
- The Preface (pp. v-viii) is not included: waiting for `leafRanges` from the tool change on PR #261.
- Then the hand pass over the flagged paragraphs.

## Footsteps and Trent (Dolman) rerun on main, 2026-12-12

**Tool: `origin/main` at `8ec6ccb73a` (merge of #283).** These numbers replace the branch-tool Footsteps run and the earlier
Dolman run above. CPU, cached OCR-2 pages. Numbers in `records/main-*.json`.

| Measure | Footsteps, `keepOcr2Only` | Trent (Dolman), `dropScanStamps` |
|---|---|---|
| Gate read rate | 99.96% | 99.83% (was 99.78%) |
| Words | 67,068 | 94,779 (was 95,020) |
| Unread words / flagged paragraphs | 28 / 24 | 157 / 100 (was 209 / 140) |
| Agreement with hosted | 98.29% | 98.63% from the Bull on |
| Hosted words found anywhere | 98.36% | 98.93% |
| Missing passages of 20+ words | 4 (168 words), all Faded Page notes or front matter | 0 |
| Completeness warning | none (ratio 1.0097, no short leaf, no missing run) | none (ratio 0.9945, no short leaf, no missing run) |
| Scan stamps left in the text | 0 (none in this scan) | 0 (321 stamp lines dropped) |

- **Footsteps:** the gaps on images 0081, 0083 and 0107 are filled. **Two short passages that OCR-2 read are still absent:**
  image 0051, "Well, you see, sir, we don't take much stock of boats ..." and image 0201, "Oh, the footsteps were photographed
  in the morning right enough." Both are under the warning's 20-word limit. Fix them in the hand pass.
- **Trent: `dropScanStamps` also changes which page-foot notes survive.** Compared with the same build without the flag, about
  160 words of foot notes and glosses are gone besides the stamps (for example "(a) Insigne, excellent", "Alere, to feed",
  "Note, November 14th"). None of them is in the hosted body, and agreement with it is unchanged. The likely cause, not
  checked in the code, is that once the stamp is gone the note is the bottom line of the page and is dropped as a page-number
  line. Decide whether `-r2` should carry the foot notes; if it should, the tool needs another change.
- Still open for Trent: the Preface (`leafRanges`, #261) and the hand pass.

## Footsteps: three hand fixes, 2026-12-12

Tool: `origin/main` at `8ec6ccb73a`, `keepOcr2Only` on, plus three `handFixes` (now in `spec-fp-dli-ernet-531861-footsteps.json`).
Numbers in `records/handfix-ia-dli-ernet-531861-footsteps.json`.

**Readings.** Job `a1-vision-footsteps-passages` (vision-readings, peak 8.0 GiB) read one crop per printed line with
`lfm3-vision` and `local-uncensored`, neither shown any text. It was queued with a hand-made forms file listing just these
three lines (`forms_dir`); its own "0 words accepted" means nothing, as it only scores unread words.

| Image / printed page | Kept reading (OCR-2's) | Model agreement |
|---|---|---|
| 0051 / 45 | 'Well, you see, sir, we don't take much stock of | both, every word |
| 0201 / 195 | 'Oh, the footsteps were photographed in the | both, every word; `local-uncensored` then ran on into the next line with wrong words, ignored |
| 0201 / 195 | morning right enough. Otherwise the steps would | both, every word |

Quote marks follow OCR-2's straight form; the models differ from it only in the shape of the quote and apostrophe.

**Image 0051 was a tool bug, not a bad scan.** archive.org had that line (garbled). `keepOcr2Only` swapped in the OCR-2 block
above ("Looked sound enough ... through the lock?"), whose box overlaps the next line, and removed it; the block holding the
removed line was not flagged as missing. The fix re-inserts the line after "through the lock?'". The new paragraph the page
starts there is not restored (hand pass).

| After the fixes | |
|---|---|
| Gate read rate | 99.96% (28 unread words, 24 flagged paragraphs) |
| Words | 67,081 |
| Agreement with hosted / hosted words found | 98.31% / 98.39% |
| Missing passages of 20+ words | only Faded Page header, notes, book list and printing history |
| Completeness warning | none |

## Queen of Seven Swords rerun on main, 2026-12-12

Tool: `origin/main` at `e03f2366e6` (merge of #284, `pd-date` through `firstPublished`). CPU, cached OCR-2 pages. **The tool
accepts the spec** with `year` 1933, `firstPublished` "1926" and a note that the 1933 printing adds no new text. The source
record reads: "Public domain in the USA. First published 1926; the scanned printing is of 1933." This replaces the earlier
caveat that the tool refused a 1933 year. Numbers in `records/main-ia-queenofsevenswor0000ches.json`.

| Measure | Result |
|---|---|
| Gate read rate | 99.99% (1 unread word, 1 flagged paragraph) |
| Words | 6,930 |
| Agreement with hosted / hosted words found | 96.69% / 97.11% (the difference is front matter and one footnote's place) |
| Completeness warning | none (ratio 0.9988) |

## Trent and Footsteps rerun on main after #285, 2026-12-13

Tool: `origin/main` at `03af3644b1` (merge of #285). CPU, cached OCR-2 pages. Numbers in `records/main285-*.json`. These
replace the earlier runs of both books.

| Measure | Trent (Dolman), `dropScanStamps` | Footsteps, `keepOcr2Only` + 3 hand fixes |
|---|---|---|
| Gate read rate | 99.82% | 99.96% |
| Words | 94,907 | 67,084 |
| Unread words / flagged paragraphs | 174 / 114 | 29 / 25 |
| Agreement with hosted / hosted words found | 98.64% / 98.94% | 98.31% / 98.39% |
| Missing passages of 20+ words | 0 | only Faded Page notes, book list and printing history |
| Scan stamps left | 0 (321 stamp lines dropped) | none in this scan |

- **Trent's page-foot notes are back.** Compared with the same build without `dropScanStamps`, the flag now removes only the
  stamp words, apart from five "Note" markers the tool itself adds; no printed footnote word is lost.
- **Trent, new completeness warning on leaves 310 and 311.** On image 0311 the chapter heading "CHAPTER XIV. / On the fallen,
  and their restoration." is missing from the text (OCR-2 has it). Nothing of 6 words or more was found missing on leaf 310.
  For the `-r2` hand pass; not fixed here.
- **Footsteps hand fix changed.** The tool no longer removes the line on image 0051, so the earlier fix that inserted it now
  doubled it. It now replaces archive.org's garbled line with the same agreed reading. No completeness warning.
