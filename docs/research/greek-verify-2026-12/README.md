# Greek words checked against the page images, December 2026

Branch `local/greek-verify-2026-12`, from `origin/main` at `9d961b46bed`. Scored on the CPU with scorer v2 and the #262 word lists
(`tools/lang`). The hosted TXT bytes and their sha256 are unchanged; only the source records changed
(`verifiedWords`, the flagged lists, `readGate`). Every reading below is the output of the local vision pair
(`lfm3-vision`, then `local-uncensored`) run through the queue; no frontier model supplied any text.
A word is kept only where both models read the same letters and accents and the OCR agrees. Full readings: `readings.json`.
Proposed `-r2` fixes and open questions: `proposed-handfixes.json`.

| Book | Before (v2) | After (v2) | Greek | Passes |
|---|---|---|---|---|
| Gregory, Dialogues | 99.57% | 99.58% | 1 of 1 read (100%) | yes (was failing on Greek) |
| Irenaeus, Against Heresies | 99.52% | 99.52% | 12 of 16 read (75%) | no, Greek |
| Furfey, Mystery of Iniquity | 99.49% | 99.87% | no Greek script words | yes |
| Priesthood (checked, not changed) | 99.96% | 99.96% | 1 of 1 | yes |

## What went in verifiedWords
- Gregory: `Γαλάτων` (both models and the OCR agree).
- Irenaeus: `φυραθέντες` (both models agree; they differ only in the footnote superscript). The other four unread Greek words
  have no agreed reading, so none was added.
- Furfey: 217 words and names (the queue's accept stage: both models, archive.org OCR and Tesseract agree), such as
  contraceptive, psychiatrist, enrollment, supervisor, Husslein, Vermeersch, Téqui. Their records leave the flagged lists, and
  `unknownWords` is now the sum of what is still listed (65). Three flagged blocks list only the first 8 words, so a verified
  word hidden past the eighth may still be counted: the figure can only be too high, never too low.

## Irenaeus: four Greek words without an agreed reading (owner decides)
| Place | OCR text | lfm3-vision | local-uncensored |
|---|---|---|---|
| first Greek word, page 62 | Αβήρπος | Αρπητος | Ἄρρητος |
| second Greek word, page 62 | σειγὴ | σευγη | σειγὴ |
| Greek word in the footnote, page 62 | χρειστὸς | χρειστός | χρεισòs |
| Greek word in the footnote, page 248 | εὐαγγελῶν | εἴαγελιωπ | εὐαγγελίων |
Until these are settled the book stays under the Greek gate. A correction is a new `-r2` edition with the old one retired.

## Furfey: Greek printed as Latin letters (the OCR misreads)
Agreed by both models, so proposed as handFixes for an `-r2`: `pvornpioy` to `μυστήριον` (leaf 183), `zAovovos` to `πλούσιος`
and `zévytes` to `πένητες` (leaf 89). Not agreed (flagged): `yvxwós dv0pozos` (the models differ on one accent, `ψυχικδς` against
`ψυχικὸς`), `zoAírevua` (`πολίτημε` against `πολίτευμα`), `rrovovor` and `wAovo1ww` (`πλονύσιον`/`πλονσιον` against
`πλοῦσιοι`/`πλούσιοι`). These eight tokens stay counted as unread. Furfey's own spec in `docs/research` no longer rebuilds with
the current tool (hand fix on leaf 69 finds no match), so an `-r2` needs the spec sorted out first.

## Test change
`BELOW_GATE_V2` in `tests/test_transcribed_scans.py` now lists only Irenaeus; the test requires each listed book to fail and
every other book to pass, and Gregory and Furfey now pass. `tests/test_transcribed_scans.py` passes (72 tests).

## Jobs
`a1-vision-greek-greg`, `a1-vision-greek-iren`, `a0-vision-greek-iren2` (single-word crops) and `a1-vision-greek-furf`, all
vision-readings jobs on the GPU runner (peak 7.6 to 15.4 GB). The Furfey job's proof-image step failed on a missing `span`
key after its accept stage had written `accepted.json`; the readings and accepted list are complete.

## Irenaeus, second pass: a third reader, then footnotes (December 16, 2026)
Readers available on the CPU: OCR-2 (its reading is in the text), the two vision models, Kraken (CATMuS Print, the only model
here; its alphabet has Greek letters but it returned nothing usable on the italic Greek crops) and Tesseract. This machine's
Tesseract has no Greek data (`deu eng fra ita lat osd`), so no Tesseract grc reading exists; getting `grc.traineddata` is a
download the owner would have to approve. So the 2-of-3 check was OCR-2, `lfm3-vision` and `local-uncensored`.

| Word | OCR-2 | lfm3-vision | local-uncensored | 2 of 3 exactly |
|---|---|---|---|---|
| σειγὴ (page 62) | σειγὴ | σευγη | σειγὴ | yes: OCR-2 and local-uncensored |
| Αβήρπος | Αβήρπος | Aρρητος | Aῤῥήτος | no |
| χρειστὸς | χρειστὸς | χρειστός | χρειστòs | no |
| εὐαγγελῶν | εὐαγγελῶν | εὐαγγελίων\* | εὐαγγελίων | no (lfm3-vision read `εὐαγηελίων` on the line crop, `εἴαγελιωπ` on the word crop; local-uncensored read `εὐαγγελίων` both times) |

`σειγὴ` is already printed that way in the text, so it needed no fix and went into `verifiedWords`. Greek is now 13 of 16
read (81%). The other three have no 2-of-3 reading and no proposed handFix. A draft editor's note for each, worded as asked and
quoting the models exactly, is in `disclosed-uncertain-drafts.json` (the spec has no footnote key yet, so it is only a draft).
\*the exact `lfm3-vision` token on the line crop was `εὐαγηελίων`; the note quotes that.

### How the gate scores footnoted words (nothing changed)
I scored the hosted text with the three notes inserted, on the CPU. A footnote does not help: the gate counts every Greek word
in the text, and the three words stay unread (Greek 13 of 16 with or without a note). A note that quotes the two readings makes it
worse, because the quoted readings are Greek words too and none is checked: Greek went to 22 words with 9 unread (59%).
A note worded without Greek letters leaves the count at 3 unread.

To accept footnoted words as "disclosed uncertain" the scorer would need two changes, which are the owner's to make:
1. a way to mark a word as disclosed (an editor's-note marker right after it, or a `disclosedWords` list in the spec), counted
   read or left out of the Greek total in `script_report`; and
2. editor's-note text left out of the count, so the quoted readings are not scored as unread Greek.
The rule question is whether a disclosed word counts as read. Today the gate says unread words "stay flagged", and these would be.

### Disclosed-uncertain drafts (owner approval, December 16, 2026)
The owner approved counting a word as read when the edition prints a footnote quoting the differing readings. The scorer rule is
on branch `feat/gate-disclosed-uncertain`, separate from this one. `disclosed-uncertain-drafts.json` holds the `disclosedUncertain`
entries and the exact note to print for Irenaeus's three words (ids d1 to d3) and Furfey's five unagreed tokens (d1 to d5), for the
`-r2` specs. The old `irenaeus-r2-footnotes.json` (notes without ids) is replaced by it. Nothing is built, so this branch's
records have no `disclosedUncertain` field yet.
