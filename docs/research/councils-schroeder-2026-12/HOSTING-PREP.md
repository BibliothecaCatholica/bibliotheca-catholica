# Schroeder hosting: prepared December 19, 2026

`spec-host.json` is `spec-canons.json` folded into one edition, `ia-disciplinarycouncils`, one work with the eleven councils as parts (as Percival is): the `leafRanges` and every `canonsOnly` region of the eleven specs, in order. It is **untested**: the scan is not reachable from the cloud, so no run was made. When the home PC's Unlimited-OCR-2 cache and verified-word pass land, run the command in the Percival hosting README with this spec, then add hand fixes from the local-model pass for Lateran IV, Vienne, Basel/Florence and Lateran V. Then structure, chapter map, EPUB, PDF, and set `work` for councils 8 to 18 in `data/councils.json`. Latin (leaves 518 to 656) is job S2 and joins as a facing text afterwards.

Credit line: "Bibliotheca Catholica edition, transcribed from H. J. Schroeder, *Disciplinary Decrees of the General Councils* (St. Louis: Herder, 1937)". Rights: pd-nonrenewal, approved Nov 20, 2026 (#87).

## December 19, 2026: tuned on the home PC's raw lines

The home PC's first whole-edition runs showed what the untested spec missed. `spec-host.json` now has:

- **Council titles.** Each council's two printed title lines ("THE EIGHTH GENERAL COUNCIL (869-70)" and the council's name) are kept as the first lines of its canons: the title line is a `begin` marker, "History." an `end` marker, and the name line is rescued from body(). For Constance, Basel, and Lateran V the leaf runs now start at the title leaf (450, 463, 487), with a one-leaf region for the title. The name lines are set in small capitals, which the OCR misreads ("Tuirp LATERAN COUNCIL"): they need `handFixes` from the local model.
- **Footnotes.** The footnote pattern also takes a number run into the note's first word ("12Fortescue"). The three councils with numbered decrees give their own pattern to `dropNotes`. Footnote blocks with no readable number, or carried over from the page before, are cut by line position (`cutBelow`, leaves 206, 246, 312, 324, 330, 358, 438, 460, 461, 481, 482, 497).
- **Commentary after Lyons I canon 18** ("There is no doubt that in addition to these eighteen decrees...") ends the region, and "SECOND SERIES" begins it again.
- **Running heads and stray marks** that body() kept are dropped by `drop`.
- **The home PC's 42 hand fixes** of December 19 (canon numerals, the leaf 208 and 423 fragments, the leaf 494 bibliography), copied from `local/council-reads-2026-12-19`.

Checked by replaying the filter over the PC's archive.org line dump for leaves 164 to 516, and reading every line the changes add or remove. Not checked: the Tesseract readings, which the cloud cannot make.

Still for the local model's hand pass: the damaged page edges of leaves 480 to 515 (split and clipped lines, decree numerals 1, 2, 3, 7, and 10 of Constance and Basel missing or run into the text), the clipped foot of leaf 409, and the footnote reference marks the OCR left as symbols after words ("deposed.!®").
