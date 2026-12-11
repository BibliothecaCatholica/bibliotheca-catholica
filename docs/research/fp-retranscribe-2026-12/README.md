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
