# Edition sweep: what still waits on the home PC (Dec 20, 2026)

Audit of `data/library.json` on main (d62f0b5): 247 live hosted editions, 94 carry a Bibliotheca Catholica edition credit, 153 do not. The cloud side scan-checked the 48 Gutenberg editions that had never been matched (archive.org OCR, same word-alignment as `tools/import_plain_text.py`). Per-edition records with candidate scans and the title-page OCR are beside this file (`pg-N.json`). Rule 16 is unchanged: 95% or better against a dated scan, year read from the page.

## A. Converted by the cloud on Dec 20 (PR 466): 24 of these 28

Legends of the Madonna (pg-12047, accepted 95.7%, Houghton Mifflin 1898) plus these 27, which pass 95% and show the catalogue year in the title-page OCR:

| Edition | Title | Scan | % | Year |
|---|---|---|---|---|
| pg-11554 | The Crimes of England | crimesofengland0000ches | 98.97 | 1915 |
| pg-11560 | The Barbarism of Berlin | barbarismofberli00ches | 98.42 | 1914 |
| pg-11605 | The Appetite of Tyranny | appetiteoftyrann00ches | 97.45 | 1915 |
| pg-12037 | The Wild Knight and Other Poems | wildknightotherp0000unse | 98.32 | 1900 |
| pg-12245 | The Defendant | defendant00ches | 98.71 | 1902 |
| pg-12491 | Twelve Types | twelvetypes00chesuoft | 98.49 | 1902 |
| pg-13342 | Robert Browning | robertbrowning00ches | 98.29 | 1903 |
| pg-14203 | Varied Types | variedtypes00chesiala | 98.02 | 1903 |
| pg-1718 | Manalive | manalive00chesiala | 98.42 | 1912 |
| pg-18639 | The Victorian Age in Literature | victorianageinli00chesiala | 98.61 | 1914 |
| pg-20058 | The Napoleon of Notting Hill | napoleonofnottin00chesiala | 98.40 | 1906 |
| pg-2015 | A Miscellany of Men | cu31924013462894 | 98.14 | 1912 |
| pg-2134 | Utopia of Usurers and Other Essays | utopiaofusurers00ches | 97.46 | 1917 |
| pg-22362 | Appreciations and Criticisms of the Works of Charles Dickens | appreciations00chesuoft | 98.81 | 1911 |
| pg-25308 | Eugenics and Other Evils | eugenics00chesuoft | 98.85 | 1922 |
| pg-32167 | The Ballad of St. Barbara and Other Verses | balladofstbarbar00chesiala | 99.30 | 1922 |
| pg-35115 | Wine, Water, and Song | winewatersong00chesiala | 97.27 | 1915 |
| pg-60057 | The Uses of Diversity | usesofdiversityb00chesuoft | 98.92 | 1920 |
| pg-61758 | Irish Impressions | irishimpressions00chesuoft | 99.07 | 1920 |
| pg-62048 | London | bwb_S0-BSF-371 | 95.80 | 1914 |
| pg-62467 | Divorce versus Democracy | divorceversusdem00chesuoft | 98.86 | 1916 |
| pg-62680 | The Superstition of Divorce | thesuperstition00chesuoft | 98.66 | 1920 |
| pg-64074 | G. F. Watts | gfwattsg00chesuoft | 99.03 | 1914 |
| pg-68682 | Charles Dickens: A Critical Study | cu31924013462407 | 98.18 | 1909 |
| pg-69185 | Tales of the Long Bow | talesoflongbow0000ches | 98.52 | 1925 |
| pg-8092 | Tremendous Trifles | tremendoustrifle0000gilb_w8h3 | 98.06 | 1909 |
| pg-9656 | Alarms and Discursions | alarmsdiscursion0000gkch_j5d0 | 98.57 | 1927 |

**Update, Dec 20, after reading the title-page OCR:** 24 were converted. Four moved to the PC:
- pg-12245 The Defendant (`defendant00ches`, 98.71%): the OCR shows no title page, only a 1902 library stamp. Read the title page (job H1c).
- pg-14203 Varied Types (`variedtypes00chesiala`, 98.02%): the year is garbled ("I9°5"; "Published September, 1903"). Read the title page (H1c).
- pg-9656 Alarms and Discursions (`alarmsdiscursion0000gkch_j5d0`, 98.57%): fifth edition 1927, but the publisher's name is not legible. Read the title page (H1c).
- pg-69185 Tales of the Long Bow (`talesoflongbow0000ches`, 98.52%): that scan is a 1963 Dufour reprint. Find a 1925 Cassell or Dodd, Mead scan and score it (H1d).

## B. PC job H1c: read one title page each (14, short)

These pass 95% but the year is not legible in archive.org's OCR of the front matter. Job: open the scan, read the title page and its verso, report publisher, city, and year (and the leaf number) in a run record `docs/research/our-editions-printings-2026-12/<edition>.json` with status `accepted` or `year not confirmed`. No full re-OCR needed.

| Edition | Title | Scan | % | Catalogue year | Catalogue publisher |
|---|---|---|---|---|---|
| pg-11505 | All Things Considered | allthingsconside0000gkch_t0w6 | 98.48 | 1915 |  |
| pg-13468 | The New Jerusalem | newjerusalem0000ches | 99.11 | 1920 | London, Hodder and Stoughton |
| pg-14706 | Greybeards at Play | greybeardsatpla00chesgoog | 95.47 | 1900 | R. Brimley Johnson |
| pg-1696 | The Club of Queer Trades | clubofqueertrade00chesuoft | 98.87 | 1920 | London ; New York ; Toronto : Hodder and Stoughton |
| pg-1720 | The Man Who Knew Too Much | manwhoknewtoomuc00chesuoft | 98.44 | 1922 | New York Harper |
| pg-19094 | Magic: A Fantastic Comedy | magic00chesuoft | 96.75 | 1914 | New York ; London : G. P. Putnam's sons |
| pg-19535 | George Bernard Shaw | georgebernardsh00ches | 98.46 | 1909 | New York J. Lane |
| pg-20897 | A Short History of England | shorthistoryofen0000ches | 98.95 | 1917 | London, Chatto & Windus |
| pg-25795 | Lord Kitchener | kitchener00chesuoft | 98.57 | 1917 | London : [Printed by the Field & Queen (H. Cox) Ltd |
| pg-27250 | What I Saw in America | whatisawinameric00chesuoft | 98.32 | 1922 | London, Hodder |
| pg-31184 | Poems | poemschesterton00chesiala | 99.49 | 1916 | New York : John Lane |
| pg-59239 | The Flying Inn | flyinginnorigina0000unse | 99.52 | 1914 |  |
| pg-60164 | Fancies Versus Fads | fanciesversusfad0000ches | 99.02 | 1923 | London : Methuen |
| pg-67639 | William Blake | williamblake00chesuoft | 98.14 | 1910 | London Duckworth |

## C. PC job H1d: find and OCR the right printing (7 Gutenberg texts new to the queue)

| Edition | Title | Best cloud result | Note |
|---|---|---|---|
| pg-1721 | The Trees of Pride | none | No scan found by title search; try "The Man Who Knew Too Much" volumes (it was printed with them) and the 1922 Cassell or Harper book. |
| pg-45811 | A Chesterton Calendar | none | A Chesterton Calendar (London, 1911): title search failed; search by "Chesterton calendar" / "Chesterton day by day". |
| pg-61760 | Charles Dickens (Bookman Booklets) | none | Hodder & Stoughton Bookman Booklet; only the long Dickens books turned up. |
| pg-61764 | Tennyson (Bookman Booklets) | tennyson00chesuoft 85.23 | Bookman Booklet, 1903; OCR-2 the scan and rescore. |
| pg-62045 | Leo Tolstoy (Bookman Booklets) | leotolstoy01garngoog 91.67 | Bookman Booklet, 1903 (with Perris and Garnett); OCR-2 and rescore. |
| pg-62086 | Thackeray (Bookman Booklets) | thackeray01chesgoog 89.98 | Bookman Booklet, 1903; Google scan, OCR-2 and rescore. |
| pg-71159 | Thomas Carlyle (Bookman Booklets) | thomascarlyle00chesuoft 86.23 | Bookman Booklet, 1902; OCR-2 and rescore. |

## D. Already in the PC queue; still waiting (confirm each is queued)

- **Gutenberg, not found at 95% (17):** pg-16772 Story of a Soul, pg-8120 Life of St Teresa, pg-52958 Revelations of Divine Love, pg-35110 Development of Doctrine, pg-22403 Hopkins Poems, pg-64882 Servile State, pg-38326 Bede, pg-77576 Apostolic Fathers, pg-72411 Glories of Mary, pg-20450 and pg-49604 Butler Lives, pg-69581 Sacred and Legendary Art, pg-18787 Sabatier, pg-62254 Fabiola (job H1b, `reocr-unmatched-printings-2026-12-18.md`); pg-48927-r2 Dream of Gerontius (no scan of the 1910 Egan printing); pga-0900731 Sword of Wood and pga-0500731 (no dated scan found).
- **Confessions (pg-3296):** English accepted (Parker 1838, 98.25%). Waits on a dated printing for its Latin side (PG #33849), then both are stripped together.
- **Faded Page (5), re-transcribe from the scan (their terms forbid changes):** fp-20200364 Queen of Seven Swords (Sheed & Ward 1926), fp-20170322 The Coward (Herder 1912), fp-20241220 von Hügel Essays (Dent 1921), fp-20240310 Jesuit Martyrs of Canada (1925), fp-20090501 Footsteps at the Lock (Methuen 1928).
- **CCEL (1):** ccel-npnf102-doctrine On Christian Doctrine, re-transcribe from the 1887 NPNF scan (H5).

## E. New to the PC queue: decide and queue

- **PG Australia (6) with a scan match of 97.5% or better already on file** (pga-0900711, 0900401, 0300781, 0900441, 0900631, 1100451): each needs only its title-page year read (same short job as B), then the cloud can strip the PG Australia header as it does Gutenberg's. pga-0300781 (Four Faultless Felons, 1930) has no publisher recorded.
- **Douay-Rheims, 73 books (eBible.org text):** each already agrees 95% or better with the 1899 Benziger scan `holybibletransla00denv`. One title-page read of that single scan (year and imprint) would let the cloud credit all 73 as "checked against the printing". A full own OCR of the Bible is a separate, large job; say if it should be queued.
- **peo-trent-1848-r2 Council of Trent:** agrees 96.6% with scan `cu31924029369760`, whose catalogue publisher (Burns and Oates) differs from the Dolman 1848 title. The Dolman vision-readings job already queued settles this.
- **cc-pl24-1845-isaiah-prologue (Jerome, Latin):** collated 100% against the 1845 Migne scan; needs only a credit decision, no OCR.
