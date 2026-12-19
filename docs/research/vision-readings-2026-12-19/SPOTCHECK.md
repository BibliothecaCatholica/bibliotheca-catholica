# Spot check of the two-model readings, December 19, 2026

PROJECT-RULES rule 1: Claude spot-checks a sample of the proposals against the page images before they are kept.
Claude viewed 73 accepted words on crops of the scans: a random sample of up to 8 per edition, then every remaining accepted word of the two editions where the sample found a fault and the list was short.
Six were dropped (listed below). The other 67 match the print, including the printer's own misspellings, which stay as printed.
A search of the larger lists for two words run together found only real Latin or older English words. The lists were not read in full.

| Edition | Accepted by both models | Kept |
|---|---|---|
| abookofcontemplationunderhill-nb | 96 | 96 |
| coward00bens-0 | 3 | 3 |
| cu31924029359332-vatican-i | 621 | 621 |
| dli-ernet-476361-essays | 11 | 9 |
| dli-ernet-531861-footsteps | 4 | 4 |
| hiltonscaleofperfection-nb | 618 | 618 |
| houndofheaven00thomiala-nb | 48 | 48 |
| jesuitmartyrsofc0000devi | 15 | 11 |
| minorworksofstte00tere-nb | 167 | 167 |

## Dropped

- dli-ernet-476361-essays: `Rea`, the l of "Real" is missing from the page image
- dli-ernet-476361-essays: `Gcspels`, broken letter in "Gospels"
- jesuitmartyrsofc0000devi: `dela`, "de la" set tight
- jesuitmartyrsofc0000devi: `Atlast`, "At last" set tight
- jesuitmartyrsofc0000devi: `Jeande`, "Jean de" set tight
- jesuitmartyrsofc0000devi: `notwhat`, "not what" set tight

None of these editions had a source record in the repository on this date. `verified-words.json` in each folder is the list to put in `verifiedWords` when its record is made.
