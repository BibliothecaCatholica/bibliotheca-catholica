# Unmatched Gutenberg editions: printing named from the file, scan check still short (checked 2026-12-18)

A run record. It changes no hosted text and accepts no edition. It follows the Dec 13 run (18 Gutenberg editions "not found", plus the 2 PG Australia titles) and adds two things the Dec 13 table did not have: (1) the printing each file's own front matter names, and (2) a second scan search from the cloud, with word agreement scored by the same method as `tools/import_plain_text.py` (Gutenberg header and licence removed first; a long book is aligned on unique 8-word anchors, then difflib between them).

Rule 16 is unchanged: an edition is accepted only at 95% or better against a dated scan. Nothing below reaches it, so every status stays **not found** and no `-r2` can be built from these yet. What changed is that the home PC now knows which printing to read and which scan to re-OCR.

## Why the scores stop below 95

The cloud scores use archive.org's own OCR text. Two older records here (pg-62254 Fabiola 94.06, pg-64882 Servile State 94.75, pg-45305 City of God 94.79) sit within a point of the line, which is inside the noise of old OCR. A fresh OCR of the same scan on the home PC, scored the same way, is the deciding test. The weak ones (below 90) look like a different printing or a different text, not noise.

## Printing named by the file, and best scan

"Named" means the Gutenberg file's own title page or preface says it. It is a lead for the home PC to confirm from the page image; it is not yet a credit line.

| Edition | Title | Printing the file names | Best scan (agreement) | Next step |
| --- | --- | --- | --- | --- |
| pg-64882 | The Servile State | London and Edinburgh: T. N. Foulis, 1912 (title line in the file) | servilestate00belluoft, 1912 Foulis, 94.75 | Re-OCR the scan, rescore. Likely accepted. |
| pg-22295 | On Prayer and the Contemplative Life | London: R. & T. Washbourne, Paternoster Row, 1914 | onprayercontempl00thomuoft, 1914 Washbourne, 93.58 | Re-OCR, rescore. |
| pg-52958 | Revelations of Divine Love | London: Methuen, 1901 (Warrack's version from the MS.) | revelationsofdiv0000grac, 1901 Methuen, 90.95 | Re-OCR, rescore. |
| pg-62254 | Fabiola | New York, Cincinnati, St. Louis: Benziger Brothers; the file prints no year | fabiola00wise, Benziger 1886, 94.06; fabiola00wise_0, Benziger 1896, 92.2 | Read both title pages for a year, re-OCR the closer, rescore. |
| pg-45305 | The City of God, volume 2 | Edinburgh: T. & T. Clark, 1871 (Dods; prospectus of the Clark series in the front matter) | worksofaureli02augu, 1871 Clark, 94.79 | Re-OCR, rescore. |
| pg-8120 | The Life of Saint Teresa of Jesus | London: Thomas Baker, third edition enlarged (Lewis; 1904 scan) | lifeofteresajesu00tereuoft, 1904 Baker, 91.86 | Re-OCR, rescore. |
| pg-16772 | The Story of a Soul | London: Burns, Oates & Washbourne, 1912, 8th ed. 1922 (the file's note says it follows "much, but not all" of that book) | storyofsoulautob0000stth_z3o8, 1922, 93.99 | Re-OCR. The file is a selection, so expect a ceiling below 100. |
| pg-69581 | Sacred and Legendary Art | Longmans, Green (London) in the 1870 style; the file's front matter lists the 1870s editions | sacredlegendarya01jamebyu, 1870, 93.65 | Read the title page for the exact year, re-OCR, rescore. |
| pg-12047 | Legends of the Madonna | Boston: Houghton, Mifflin, the Riverside Press, Cambridge, 1881, "Corrected and enlarged edition" | legendsofmadonna1904jame, 1904 Unit Library, 93.58; legendsofmadonna00jame_4, 1898 Houghton, 92.47. No 1881 scan found. | Look for an 1881 Riverside scan on the PC; else re-OCR the 1898 Houghton copy. |
| pg-35110 | Essay on the Development of Christian Doctrine | The 1878 Longmans text (a Notre Dame Press sixth-edition reprint, undated, carries it) | AnEssayOnTheDevelopment1891, Longmans 1891, 93.13; essayondevelopme0000newm_t3l0, 1878, 93.43 | Re-OCR the 1878 copy, rescore. |
| pg-48927 | The Dream of Gerontius | Longmans, Green, New York, 1910 (copyright 1903), with Egan's introduction and notes | dreamofgerontius00new, 1903 New York Longmans, 89.06 | Egan's 1910 printing has no scan found; compare the 1903 copy page by page. |
| pg-72411 | The Glories of Mary | New York: Dunigan, 1852, second American edition | TheGloriesOfMary, 1852, 82.47 | Weak. Check title page and front matter, re-OCR. |
| pg-22403 | Poems of Gerard Manley Hopkins | London: Humphrey Milford, 1918 (first edition, Bridges) | poemsofgerardman0000unse_p2t6, 1918, 81.77 | Verse breaks lower the score. Re-OCR with line-aware settings, then rescore. |
| pg-38326 | Ecclesiastical History of the English People (Bede) | London, 1907, "a revised translation" (Bell, Bohn series, probably) | ecclesiasticalhrevbedeuoft, 1907 Bell, 77.3; bedesecclesiast00bede, 1912 Bell, 78.56 | Weak. Read the title page, then decide whether the file follows Bell 1907. |
| pg-18787 | Life of St. Francis of Assisi (Sabatier) | London, 1919; copyright 1894 Scribner; Houghton's translation | lifeofstfranciso027644mbp, 1919 Scribner, 76.2; lifeofstfranciso00saba_1, 1917, 76.6 | Weak across every 1894 to 1922 scan; the file may be a later revision or have the notes left out. Read the file against a page image. |
| pg-20450 | Lives of the Saints, January to March (Butler) | A U.S. publisher's June 28, 1895 preface ("reprinted from the best London edition") | livesoffathersma0001reva, 1895, 88.08 (one volume of three) | Join the three 1895 volumes, rescore. |
| pg-49604 | Lives of the Saints, July (Butler) | "Only complete and unabridged edition with nearly 100 pages of ..." (publisher not read) | livesoffathersm07butluoft, Kenedy 1903, 72.8 | Weak. Find the matching volume and publisher on the PC. |
| pg-77576 | Writings of the Apostolic Fathers | Edinburgh: T. & T. Clark, Hamilton & Co., 1870 (Ante-Nicene Christian Library, Roberts and Donaldson) | antenicenechrist0001unse_p7b3, 80.33 | Find the exact 1870 volume. The id `AnteNiceneChristianLibraryV17` is a different volume (1.7%). |

## Not changed

- The two PG Australia titles (pga-0900731, pga-0500731) still have no dated scan on archive.org or Open Library; the Dec 13 note stands.
- No `data/sources/*.json` file was edited and no `editionCredit` was set. A printing line should enter `editionEvidence.printing` only with an accepted run record, so `tools/strip_gutenberg.py` stays the one path.
- Queue for the home PC: `/mnt/project-files/home-lab/reocr-unmatched-printings-2026-12-18.md` (job H1b).

## Method notes

- archive.org search works from the cloud sandbox; scan text is readable at `https://archive.org/stream/<id>/<id>_djvu.txt` (the `/download/` redirect to data nodes is blocked). HathiTrust is blocked.
- Same scans, same scores as the Dec 13 table where they overlap (Fabiola 94.06, Servile State 94.75, Story of a Soul 93.99), so this run's method agrees with the PC's.
