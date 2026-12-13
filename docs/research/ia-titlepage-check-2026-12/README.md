# Title-page check of the hosted `ia-` transcriptions (H4)

Run record, no PR. No text was changed. The question: does the printing the source record states (publisher, place,
year) match the title page and copyright page of the scan? The new credit line quotes it.

**Method.** The local vision pair (`lfm3-vision` and `local-uncensored`, no tools, one at a time, temperature 0) read the two
likeliest front pages of each scan and returned publisher, place, year and edition as text. The pages were chosen from the
archive.org OCR text (a short page with a year or a publisher word). Both models ran on the CPU (`num_gpu` 0), so the GPU
and its lock were not touched; VRAM did not rise. 62 images, two passes (the first pass sent images that were too large and
many calls failed with HTTP 400; the failed ones were re-sent at 1400 px, all 124 readings then succeeded). About 1.5 hours
of CPU. I looked at a page image only where the models disagreed, read a library stamp as a year, or the reading differed from
the record: Butler leaf 8, High Points leaf 8, Mystery of Iniquity leaves 6 and 7, Summa Supplement leaves 6 and 7,
Superstitions leaf 4, von Hügel leaf 5. No frontier model supplied any reading. Tesseract version used earlier for the
H3 same-printing checks: 5.3.4.

Leaves are 0-based archive.org leaves.

## Mismatches to fix before the credit line is written

| Edition | Record says | Scan says | Where |
|---|---|---|---|
| ia-butler-1842-eulalia | Derby: Richardson and Son, 1842 | **Derby: Thomas Richardson and Son, 172 Fleet Street London and 16 Dawson Street Dublin, for the Catholic Book Society, 1846** (vol. XII) | title page, leaf 8 (image checked) |
| ia-mysteryofiniquit00furf | Milwaukee: Bruce, 1944 | Copyright 1944, but the copy is **"Second Printing — 1945"** | leaf 7 (image checked) |
| ia-robertlouisstev00nicogoog | London: Hodder and Stoughton, 1902 (source record) | **New York: James Pott & Company, 1906, "First Impression April, 1906"** (both models and the OCR agree). The library entry already says Pott 1906; the source record `volumes[0].publisher/year` is wrong | title leaf 9, imprint leaf 10 |
| ia-gkcasmcbeingcoll0000gkch | publisher None, 1929 | "First Published in 1929 ... Printed in Great Britain" (leaf 9). **No publisher is named on the pages read**, so the record's empty publisher cannot be filled from the scan; Methuen is not confirmed | leaf 8, 9 |

### Decided December 13, 2026 (the printed title page wins)

- **Butler, St. Eulalia:** changed to Derby: Thomas Richardson and Son, 1846 (vol. XII title page, image seen) in the library entry, source record, spec, and the text header.
- **Furfey:** no change needed; the label and note already say second printing, 1945.
- **Stevenson booklet:** source record changed to New York: James Pott & Company, 1906.
- **G.K.C. as M.C.:** the check above was wrong. The title page (leaf 8, image seen) prints "Methuen & Co. Ltd., 36 Essex Street W.C., London", so the Methuen credit stands; the source record publisher is filled in. The text header still says "publisher not recorded" (not regenerated).

## Confirmed (both models agree with the record; image seen where marked)

| Edition | Publisher, place, year on the scan |
|---|---|
| ia-cathencyc-1907-advent | Robert Appleton Company, New York, copyright 1907 |
| ia-cathencyc-1911-o-antiphons | Robert Appleton Company, New York, copyright 1911 (one model read 1920 on the title page; the copyright page says 1911) |
| ia-doweagree0000gkch | Cecil Palmer, First Edition, 1928 (title and copyright pages, archive.org OCR and both models) |
| ia-generallyspeakin00ches-r2 | Dodd, Mead & Company, New York, 1929 |
| ia-highpointsofmedi00wals-r2 | The Bruce Publishing Company, Milwaukee, 1937 (imprint page). A library stamp reads 1938; both models read that as the year on the title page, wrongly (image checked) |
| ia-jameslaynezjesui00fich | B. Herder Book Co., St. Louis and London, 1944 |
| ia-johnenglandameri00gran | The Bruce Publishing Company, Milwaukee, 1949 |
| ia-moldersofmedieva00cass | B. Herder Book Co., St. Louis and London, 1944 |
| ia-outlineofsanity0000ches | Dodd, Mead & Company, New York, 1927 |
| ia-prayer00moor | B. Herder Book Co., St. Louis and London, 1931 |
| ia-resurrectionofro0000gilb-r2 | Dodd, Mead & Company, New York, MCMXXX (1930); the copyright page says **Third Printing, December, 1930** |
| ia-rightswrongsinin00haas | The Paulist Press, New York, imprimatur May 19, 1933 (OCR; year not on the title page) |
| ia-selectancientiri00meye | E. P. Dutton and Company, New York, 1911 |
| ia-simplicitytolsto00chesuoft | Arthur L. Humphreys, London, MCMXII (1912) |
| ia-summa-supplement (volume 1) | R. & T. Washbourne, Ltd., London; Benziger Brothers, New York, 1917 (image checked) |
| ia-summa-supplement (volume 2) | Burns Oates & Washbourne, London, 1922 (both models) |
| ia-summa-supplement (volume 4) | Benziger Brothers, New York, 1922 |
| ia-superstitionsofs0000unse-q9f6 | W. Heffer & Sons Ltd, Cambridge, 1925 (title page, image checked; London agents Simpkin, Marshall) |
| ia-thingwhyiamcatho00ches-0-r2 | Dodd, Mead & Company, New York, MCMXXX (1930) |

## Not settled

| Edition | Why |
|---|---|
| ia-samueljohnson00chesuoft | Title page reads "The Regent Library ... London, Herbert & Daniel, 21 Maddox Street"; the year is not printed on the pages read, so the 1911 is unconfirmed |
| ia-summa-supplement (volume 3, summatheologi20thom) | The imprint page names the printer "W. E. Blake & Son, Limited, London, 1921"; the publisher on the title page (record says Burns Oates & Washbourne) was not read |
| ia-thackeray-1890-eulalia | The archive.org item `translationsfro00thacgoog` returns HTTP 404 for its OCR file, so no page could be fetched; it needs a different file name or a manual look |

(The Summa Supplement is one record over four scans: volumes in the order of the source record's `volumes` list.)

## For the Faded Page replacements (H3)

Same pass over the seven new scans: The Jesuit Martyrs of Canada (Third edition, The Canadian Messenger, Toronto, 1925),
The Coward (B. Herder, St. Louis, 1912), Footsteps at the Lock (Methuen, first published 1928, Fourth Edition (Cheap Form)
1933), Essays and Addresses (J. M. Dent, London; first published 1921, **last reprinted 1949**, now read from the image), On
Christian Doctrine (The Christian Literature Company, copyright 1887). Two things changed from the earlier note:
**The Queen of Seven Swords title page reads MCMXXXIII (1933)**, not "no year"; the library entry says Sheed and Ward 1926.
The Trent scan (cu31924029369760) is the Burns and Oates issue (printers' imprint on leaf 9); the title page leaf 8 prints no
year, and the models were not run on it.
