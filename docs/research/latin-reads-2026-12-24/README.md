# Schroeder, Disciplinary Decrees of the General Councils (Herder 1937): Latin of councils 8 to 18, raw two-engine reads (24 Dec 2026)

Scan: Internet Archive `DisciplinaryCouncils`, image numbers as in the archive (file number = leaf image number). One folder per council:
`kraken.txt` (Kraken, CATMuS Print fondue-large, whole page, one read per leaf, Kraken's line order), `ocr2.txt` (Unlimited-OCR-2, blocks in reading order; running heads and page numbers dropped; footnote blocks after `--- notes ---`), `tesseract/NNNN.tsv` (Tesseract word positions, file number = leaf image number).
Leaf ranges: 8 Constantinople IV 538-548; 9 Lateran I 549-551; 10 Lateran II 552-556; 11 Lateran III 557-566; 12 Lateran IV 567-591; 13 Lyons I 592-601; 14 Lyons II 602-613; 15 Vienne 614-628; 16 Constance 629-631; 17 Basel-Ferrara-Florence 632-636; 18 Lateran V 637-656.
Not built yet: `final.txt`, verified forms, final-record.json. Columns and Greek were not separated: pages are read whole. Kraken side still carries running heads; OCR-2 side has them dropped. The Greek of Constantinople IV is not wanted and was not treated specially.
Time per page: about one minute per leaf for both engines together on the RTX 5060 Ti while the job runner was also using the GPU.
