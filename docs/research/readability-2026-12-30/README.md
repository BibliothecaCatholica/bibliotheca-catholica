# Readability clean-up of hosted editions (from Dec 30 2026)

Research files only; nothing under `data/` yet.

- `hosted-readability-ranked.csv`: a script scan (`tools/scan.py`) of the 317 current English hosted editions for what makes a text hard to read: stray marks, scan stamps, split and doubled words, paragraphs broken mid-sentence, walls of capitals, title-page lines before the real start. Worst first.
- `batch1.json`: the first twenty to clean (the two layout-only books are left out).
- `tools/`: `fixpass.py` lines up every stray-mark place in a hosted text with the two saved page readings (Tesseract with word positions, and the second engine); `decide2.py` classifies them (both readings agree on a clean known word; lost footnote call; nothing there; held for a page look where a name, number, Scripture reference or "not" is touched); `apply.py` applies the safe classes and writes a ledger; `pass2.py` joins split words and closes spaces inside quotation marks; `rebuild2.py` rebuilds a book page by page from the second engine's saved reading and leaves out margin notes by page position.
- `ia-lifesaintfranci02bonagoog/`: Bonaventure's Life of Saint Francis (Temple Classics, J. M. Dent, 1904; translated by E. Gurney Salter). The hosted text had the printed margin notes woven into its sentences, so it was rebuilt from the second engine's reading with the margin notes left out, then checked against the page images: 302 logged corrections (among them 53 words the engine had modernised, such as "alway" and "Yea", put back as printed, and leaf 34, where the engine had looped, restored from the Tesseract reading). Final read of 10 random pages: 1 slip in 2,542 words. The edition note must say the margin notes are left out and name the translator; contents pages are left out.

No new OCR was run; all readings are the home PC's saved ones (branch `local/page-readings-2026-12-29`).
