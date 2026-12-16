# Atrium
A standalone Catholic library prototype. This branch keeps the upstream site unchanged. From the atrium directory run `python3 -m http.server 8000 --directory dist` and visit http://localhost:8000. No installation or account required. Bookmarks, history and quiz answers stay in this browser.

## Catalog updates
After syncing your clean main checkout with BibliothecaCatholica/bibliotheca-catholica, run `python3 sync.py /path/to/main-checkout` from here. Inspect the generated diff before releasing. This refreshes CC0 author and work data and verifies the exact approved Project Gutenberg #3296 edition. All other books link to their source editions. Do not drop notices or assume blanket rights to linked texts. See https://bibliothecacatholica.com/licensing/.

## Other collections
Snapshots from jcalepos146/denzinger (entry IDs and topic labels), LECTIONARIUM (traditions), Bossuet-Rule-of-Faith-and-Grace (section headings and reading paragraphs), and Definitive-Catholic-Theology-Quiz (assessment with adapted styling and question previews). Original texts, code and illustrations retain their respective terms. These snapshots are not updated automatically. Denzinger and liturgical guides open at source. The assessment uses external portraits when available. Artwork generated for Atrium.
