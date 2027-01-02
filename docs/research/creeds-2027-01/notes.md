# Creeds from Schaff, The Creeds of Christendom, vol. II (January 2, 2027)

Printing, read on the title page of the scan (Internet Archive `creedsofchristen02scha`, New York Public Library copy):
Philip Schaff, The Creeds of Christendom, with a History and Critical Notes, volume II, The Greek and Latin Creeds, with
Translations. New York: Harper & Brothers, Franklin Square, 1878 (copyright notice 1877). Page image n of the scan's IIIF
manifest (counting from 0) is printed page n minus 13.

What is hosted:

- `schaff-creeds2-athanasian-la`: the 44 Latin verses of the Athanasian Creed, pages 66-70.
- `schaff-creeds2-athanasian-en`: the English printed beside it ("Old Translation Revised"), shown beside the Latin verse
  by verse (`tools/parallel_text.py`, kind `facing`).
- `schaff-creeds2-nicene-la`: the Latin of Hilary for the creed of 325 (page 60, with the anathema) and of Dionysius
  Exiguus for the creed of 381 (pages 57-58, no Filioque).

How the words were made. No new machine reading was run for this build. The words are the archive's own text layer of the
scan (and, for the Athanasian Creed, a second machine reading made on December 30, 2026), corrected word by word against
the page images. Each correction is a row in the ledgers here. The Athanasian Latin was then read a second time in full
against the page images on January 2, 2027; that read corrected seven verses (one stray comma, two marks of punctuation,
and capitals in verses 15, 17, 18 and 20, where the printing has deus, dominus, domini, deos and dominos in small letters).

Decisions.

- Schaff adds alternative renderings in square brackets to the English, for example "[Hades, spirit-world]". The reading
  text leaves them out in 16 verses (a project decision of January 2, 2027, easy to reverse); the text as printed is
  `athanasian-english-as-printed.json`, and the edition note says so. The square brackets in the Latin are kept: they mark
  words that some manuscripts have.
- Schaff's footnotes, the Greek texts, the Book of Common Prayer English of the Nicene Creed and the later Western Latin
  form (with Filioque in brackets, pages 58-59) are not hosted.
- The Trinity teaching page (`data/church-documents.json`) is not changed here. These texts give it Latin for the creeds of
  325 and 381 when its owner wants them.

Known small point: the reader colours a paragraph's own number only when the paragraph is 80 characters or longer, so the
shorter verses show a plain number. That rule is shared by every book and is not changed here.
