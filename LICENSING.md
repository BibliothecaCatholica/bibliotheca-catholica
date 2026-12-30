# Licensing & credits

Bibliotheca Catholica (bibliothecacatholica.com) contains several kinds of material, each under its own terms. This note is a draft summary, **not legal advice**. If anything here conflicts with a notice in a file or on a source page, that notice governs for that material.

| Material | Where | Terms |
|---|---|---|
| Code | HTML templates, `app.js`, `scripts/`, `styles*`, `tools/`, `tests/` | GNU AGPL 3.0 or later (`LICENSE`) |
| Open data | `data/open/`, and the reading catalog metadata in `data/library.json` | CC0 1.0 public domain dedication |
| Site writing | text written for this site | CC BY 4.0 |
| Hosted texts | `data/texts/` and texts.bibliothecacatholica.com | public domain in the US; no license from us; source notices apply |
| Wikipedia excerpts | the `extract` field in `data/catholic-hub.json` and `data/authors-detail.js` (split from it by `tools/hubio.py`; `data/data.js` carries no excerpts) | CC BY-SA 4.0, not AGPL and not CC0 |
| Portraits | images shown on author pages | the license on each image's file page |
| Name and look | the name "Bibliotheca Catholica", logo, wordmark, design | not licensed; see section 6 |
| Fonts | `fonts/` (Cormorant Garamond, EB Garamond, Inter, self-hosted copies of the Google Fonts files) | SIL Open Font License 1.1 (`fonts/OFL-*.txt`) |

## 1. Code

The HTML templates, JavaScript, CSS, Python tools, and tests in this repository are released under the [GNU Affero General Public License, version 3 or (at your option) any later version](LICENSE) (AGPL-3.0-or-later). Copyright (c) 2026 Bibliotheca Catholica contributors.

In plain words: you may read, use, change, and share the code, but if you run a changed copy as a website or other network service, you must offer its users the source of your changed version under the same license.

Versions of the code published before December 17, 2026 were released under the MIT License, and copies taken from those versions keep the MIT terms.

The AGPL covers code only. It does not cover the data files the code reads, the writing it displays, the hosted texts, or any third-party material described below, even where those files sit in the same folders.

## 2. Open data (CC0)

The datasets in `data/open/` are dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) (`data/open/LICENSE.txt`). CC0 covers our compilation, normalization, and curation: our one-line summaries, notes, rights labels, matches, and Wikidata links.

The reading catalog metadata in `data/library.json` (work and edition records, contributor roles, rights labels, checked dates, notes, and checksums) is also dedicated to the public domain under CC0 1.0, and `data/open/LICENSE.txt` names it in its scope. It was checked on 2026-10-26 and contains no Wikipedia text. CC0 does not extend to the texts those records point to.

CC0 does not cover any third-party material described in section 5. In particular, the Wikipedia excerpts in `data/catholic-hub.json` and `data/authors-detail.js` are **not** CC0, and they are not included in `data/open/`.

## 3. Site writing (CC BY 4.0)

Text written for this site, such as the About page, section introductions, edition guides, reading-list notes, editorial context notes, and the rights and policy pages, is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Please credit "Bibliotheca Catholica" with a link to https://bibliothecacatholica.com.

## 4. Hosted texts

The texts in `data/texts/` and at https://texts.bibliothecacatholica.com are editions checked as public domain in the United States. We claim no rights in them and add no license; there is no blanket license over them. Each Project Gutenberg file keeps its full Project Gutenberg License and credits, and those terms apply to the file as distributed. "Project Gutenberg" is a registered trademark of the Project Gutenberg Literary Archive Foundation. Outside the United States, check your local law.

One kind of hosted text is ours: an English translation made for this site from a hosted non-English original (first, Jerome's prologue to his Commentary on Isaiah, December 2026). Such a translation is site writing under section 3, licensed CC BY 4.0, and its edition record names the license, the language model that drafted it, and whether a person has reviewed it. The original beside it stays in the public domain.

Our credit on an edition (the line in its colophon, EPUB, PDF footer, and credited text download) is a request to keep it when you share or host the edition, not a license term; the hosted texts stay free of any license of ours. Our own translations are CC BY 4.0, as above.

A hosted edition's rights rest on its text, not always on the printing that was transcribed: a file can come from a later reprint of an earlier text, for example a 1952 reprint of a 1920 book. Dates for a work, its translation and a digital release are distinct, and each source edition keeps its own notices and credits. In the reader, sections divide a source into manageable reading lengths; they are navigation aids, not editorial chapters or scholarly paragraph numbers. For every hosted text we keep the original file and its SHA-256 checksum, so anyone can check that the words have not been changed.

## 5. Third-party material

- **Wikipedia.** Author excerpts are shortened from the English Wikipedia article named and linked beside them (shown only on the pages of authors with a hosted work), and are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They are stored in the `extract` field of `data/catholic-hub.json` and `data/authors-detail.js`. They are carved out of the AGPL and of CC0, and are not part of the open data.
- **Wikimedia Commons and Wikipedia images.** Author portraits are shown only with a credit taken from the image's file page (author where named, license, and a link to the file page), recorded in `data/portrait-credits.json`. That file is the credit record: for each author portrait it gives the file page, the license, `artist` (the credit name as the site shows it, "Author unknown" when the file page names no one), `artistRaw` (the author text exactly as the file page gives it), and `shown` (whether the portrait appears); its `fields` key explains each field. Each image stays under the license on its file page. Images marked non-free (fair use) are not shown.
- **Project Gutenberg.** Texts and catalog snapshots from Project Gutenberg follow the [Project Gutenberg License](https://www.gutenberg.org/policy/license.html) and terms of use.
- **St. Isidore e-book library (isidore.co).** The site once published a catalog of this library (the Isidore Index, removed in December 2026) and still matches some reading-room works to its records. Files at isidore.co are held by isidore.co, not by this site; Bibliotheca Catholica does not host, and does not vouch for, any file at isidore.co. Our own texts are credited edition by edition on [Sources and credits](https://bibliothecacatholica.com/credits/).
- **Natural Earth.** The Rites & Liturgy map is drawn from [Natural Earth](https://www.naturalearthdata.com/) country and state boundaries, which are in the public domain ([terms of use](https://www.naturalearthdata.com/about/terms-of-use/)). Made with Natural Earth. Borders are illustrative and imply no position.
- **Facts and links.** Names, titles, dates, ISBNs, and links are facts. A link is not a license or an endorsement: for example, the EPUB guide links Amazon's generic Kindle help pages, the only Amazon links on the site (no product or affiliate links).

This note is also shown on the site at https://bibliothecacatholica.com/licensing/.

Questions or rights concerns: see https://bibliothecacatholica.com/rights/ and https://bibliothecacatholica.com/takedown/.

## 6. Name and identity

None of the licenses above covers the name "Bibliotheca Catholica", the site's logo and wordmark, or its overall look. You may describe your work as based on Bibliotheca Catholica, with a link, but a copy or fork offered to the public must use a different name and must not present itself as this site or as affiliated with it.

Bibliotheca Catholica (bibliothecacatholica.com) is an independent project. It is not affiliated with IntraText’s “Bibliotheca Catholica” collection (intratext.com) or with Minha Biblioteca Católica (bibliotecacatolica.com.br), and it does not speak for them.
