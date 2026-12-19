# Schroeder hand pass: Claude spot check, December 19, 2026

Rule 1: the hand-pass readings come from local vision models on the home PC. Claude checked a sample against the DisciplinaryCouncils page images and supplied no new text.

- Sample: 40 of the 58 changed lines on leaves 450 to 516, drawn at random (seed 19). The list is `spotcheck-sample.json`.
- Result: 37 of 40 matched the page. 2 kept a stray character (leaf 505 "*!", leaf 495 a closing quote that is not printed). 1 was wrong: leaf 482 "18 rendered" is printed "is rendered", which the first pass of this check accepted. All three are fixed.
- Also fixed, found in the built text: leaf 494 "VHT" to "VIII", and stray marks before lines on leaves 480, 482 and 484.
- Open: Constance 2 and Basle 2 have no line of their own in the scan's reading, so each numeral starts its paragraph.
- Later the same day: every lone digit between words was checked against the page (leaves 249, 427, 461, 482, 484, 495, 507, 511, 513). Each was a short word; gemma4:12b readings in `digit-reads.json`.
