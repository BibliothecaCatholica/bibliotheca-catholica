"""The "Sources and credits" page (/credits/) and the short colophon at the end of each hosted book.

Owner direction (November 15, 2026; docs/PROJECT-RULES.md rules 10 and 11, docs/DESIGN.md "Notices"): credits and
rights detail move off the reading and author pages into this one page, generated from the same data the pages use.
Nothing is deleted from data/ or from the build output: what left a page is here in full, and the page links to it.

  * Books: one record per hosted edition (anchor `ed-<edition id>`): rights statement and basis, evidence, edition
    note, source, source record, SHA-256, the collation or read-rate result, and the checked date. The end of each book
    shows `colophon()`, one short line that links to its record. scripts/library.js `colophon()` writes the same line
    in the reading room (tests/test_credits_page.py checks both).
  * Portraits (anchor `portrait-<author id>`): artist, license and its link, and the file page, for every credited
    portrait the author pages show. Author pages show only an "Image credit" link.
  * Wikipedia excerpts (anchor `wiki-<author id>`): article link, "shortened", and CC BY-SA 4.0 with its link, for
    every author page that shows an excerpt. Those pages show only a "Text credit" link.
  * Paintings: the pictures shown at the top of a page, one entry each in the PAINTINGS list below (anchor = the entry's `id`).
  * The home page painting (anchor `home-engraving`); its credit is here only, with no caption on the home page.
"""
import html
import json
import re
import sys
import edition_versions as EV
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import edition_credit  # noqa: E402
OWNER_ART = json.loads((ROOT / 'data/owner-cover-art.json').read_text())['editions']
CC_BY_SA = 'https://creativecommons.org/licenses/by-sa/4.0/'
PROVENANCE = 'https://texts.bibliothecacatholica.com/provenance/'
URL = '/credits/'

# ======================= PAINTINGS: ADD A CREDIT BY ADDING ONE ENTRY TO THIS LIST =======================
# Every painting used on the site is credited here, in the "Paintings" section of /credits/. To credit a new one, append ONE dict
# to PAINTINGS (nothing else in this file changes) with these keys, all plain text (no HTML, no dashes or en-dashes in our wording):
#   id       the anchor, e.g. 'art-prayers' (keep the existing ones: art-library, art-prayers, home-engraving)
#   used     the page where it is shown, e.g. 'Prayers'
#   href     that page's path, e.g. '/prayers/'
#   title    the work's title
#   artist   the painter, with dates if known
#   date     e.g. 'about 1730'
#   museum   the museum with its accession or inventory number, e.g. 'Kunsthistorisches Museum, Vienna (inv. 9134)'
#   license  the license and the source line, e.g. 'Public domain. Photograph: Yorck Project, via Wikimedia Commons.'
#   source   (optional) the URL of the file page, shown as a link
#   note     (optional) one more sentence, e.g. how the image was cropped or cleaned
# tests/test_credits_page.py checks that every entry has the required keys and appears on /credits/.
PAINTINGS = [
    {'id': 'art-rite-armenian', 'used': 'Rites and Liturgy, Armenian Catholic Church', 'href': '/rites/armenian/', 'title': 'Crossing of the Red Sea',
     'artist': 'Toros Roslin (active 1256 to 1268)', 'date': '1266', 'museum': 'Armenian manuscript of the Kingdom of Cilicia',
     'license': 'Public domain. Photograph via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Crossing_the_Red_Sea,_Roslin,_1266.jpg', 'note': 'Cropped.'},
    {'id': 'art-rite-maronite', 'used': 'Rites and Liturgy, Maronite Church', 'href': '/rites/maronite/', 'title': 'The Ascension, from the Rabbula Gospels',
     'artist': 'Syriac manuscript written by the monk Rabbula', 'date': '586', 'museum': 'Biblioteca Medicea Laurenziana, Florence (Plut. I. 56, fol. 13v)',
     'license': 'Public domain. Photograph via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Vangeli_di_Rabbula,_Biblioteca_Medicea_Laurenziana,_Cod._Plut._I,_56,_fol._13v.jpg',
     'note': 'A Syriac manuscript of the heritage the Maronite Church shares; it was not made by Maronites. Cropped.'},
    {'id': 'art-rite-coptic', 'used': 'Rites and Liturgy, Coptic Catholic Church', 'href': '/rites/coptic/', 'title': 'Christ and the Abbot Mena',
     'artist': 'Coptic painter, unknown', 'date': '6th to 7th century', 'museum': 'Louvre, Paris (E 11565), from the monastery at Bawit',
     'license': 'Public domain. Photograph via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Kristus_a_svat%C3%BD_Menas.jpg', 'note': 'Cropped.'},
    {'id': 'art-rite-melkite', 'used': 'Rites and Liturgy, Melkite Greek Catholic Church', 'href': '/rites/melkite/', 'title': 'Icon of the Virgin and Child, Hodegetria variant',
     'artist': 'Byzantine or Crusader painter, unknown', 'date': '13th century', 'museum': 'The Metropolitan Museum of Art, New York (2020.401)',
     'license': 'Public domain (Metropolitan Museum Open Access, CC0).', 'source': 'https://www.metmuseum.org/art/collection/search/831188', 'note': 'Cropped.'},
    {'id': 'art-rite-ethiopian', 'used': 'Rites and Liturgy, Ethiopian Catholic Church', 'href': '/rites/ethiopian/', 'title': 'Icon triptych of Ewostatewos and eight of his disciples',
     'artist': 'Amhara painter, unknown', 'date': 'late 17th century', 'museum': 'The Metropolitan Museum of Art, New York (2006.98)',
     'license': 'Public domain (Metropolitan Museum Open Access, CC0).', 'source': 'https://www.metmuseum.org/art/collection/search/319625', 'note': 'Cropped.'},
    {'id': 'art-footer-ornament', 'used': 'Footer, every page', 'href': '/', 'title': 'Footer ornament (gold flourish and cross)',
     'artist': 'Original Bibliotheca Catholica image, made with AI (not credited to any artist)',
     'date': '2026', 'museum': 'Not a museum work',
     'license': 'Our own image, shown under the site\u2019s licences.',
     'note': 'Cut out from its dark ground and set in the site\u2019s gold.'},
    {'id': 'art-platina-tailpiece', 'used': 'Chapter endings on the reading pages', 'href': '/library/', 'title': 'Tailpiece (woodcut ornament)',
     'artist': 'Printer\u2019s ornament in Bartolomeo Platina, Historia B. Platinae de vitis pontificum Romanorum', 'date': '1600',
     'museum': 'From page 590 of the 1600 printing',
     'license': 'Public domain (a printed ornament more than four hundred years old).',
     'note': 'Traced to a vector drawing and recoloured oxblood and gold; the knotwork itself is unchanged.'},
    {'id': 'art-about', 'used': 'About', 'href': '/about/', 'title': 'Venice: The Dogana and San Giorgio Maggiore',
     'artist': 'Joseph Mallord William Turner (1775 to 1851)', 'date': '1834',
     'museum': 'National Gallery of Art, Washington (accession 1942.9.85), Widener Collection',
     'license': 'CC0 (National Gallery of Art Open Access).', 'source': 'https://www.nga.gov/collection/art-object-page.1224.html',
     'note': 'Shown across the full width of the page, cropped to a band and resized; true color, no retouching.'},
    {'id': 'home-engraving', 'used': 'Home', 'href': '/', 'title': 'The Martyrdom of Saint James',
     'artist': 'Giovanni Battista Piazzetta (1682 to 1754)', 'date': '1722',
     'museum': 'San Stae, Venice',
     'license': 'Public domain. Photograph via Wikimedia Commons.',
     'note': 'Resized only, in true colour, on the site\u2019s oxblood ground; no retouching.'},
    {'id': 'art-library', 'used': 'Reading room', 'href': '/library/', 'title': 'Saint John the Baptist Preaching',
     'artist': 'Mattia Preti (1613 to 1699)', 'date': 'about 1650',
     'museum': 'The Metropolitan Museum of Art, New York (accession 2005.477), gift of Melissa O. Aronson, in memory of Thomas P. Miller, 2005',
     'license': 'CC0 (Metropolitan Museum of Art Open Access).', 'source': 'https://www.metmuseum.org/art/collection/search/438824',
     'note': 'Cropped to remove the photograph\u2019s border and resized; no retouching.'},
    {'id': 'art-classics', 'used': 'The classics the Church read', 'href': '/classics/', 'title': 'Aristotle with a Bust of Homer',
     'artist': 'Rembrandt van Rijn (1606 to 1669)', 'date': '1653',
     'museum': 'The Metropolitan Museum of Art, New York (accession 61.198)',
     'license': 'CC0 (Metropolitan Museum of Art Open Access).', 'source': 'https://www.metmuseum.org/art/collection/search/437394',
     'note': 'Shadows lightened (gamma 0.72 on luminance, colour kept, deepest blacks unchanged); no cropping or retouching.'},
    {'id': 'art-prayers', 'used': 'Prayers', 'href': '/prayers/', 'title': 'Christ on the Mount of Olives',
     'artist': 'Sebastiano Ricci (1659 to 1734)', 'date': 'about 1730',
     'museum': 'Kunsthistorisches Museum, Vienna, Gem\u00e4ldegalerie (inv. 9134)',
     'license': 'Public domain. Photograph: Yorck Project, via Wikimedia Commons.', 'source': 'https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_031.jpg',
     'note': 'Cropped at the edges, resized, and lightly cleaned: the shadows were deepened and a little warmth returned with a gentle tone curve; no repainting.'},
    {'id': 'art-rites', 'used': 'Rites & Liturgy', 'href': '/rites/', 'title': 'The First Mass in Brazil (Primeira Missa no Brasil)',
     'artist': 'Victor Meirelles (1832 to 1903)', 'date': '1859 to 1861 (Wikimedia Commons gives 1860)',
     'museum': 'Museu Nacional de Belas Artes, Rio de Janeiro',
     'license': 'Public domain. Photograph via Wikimedia Commons.', 'source': 'https://commons.wikimedia.org/wiki/File:Meirelles-primeiramissa2.jpg',
     'note': 'Trimmed 1% off two dark scan edges and resized; no retouching and no tint. The page band shows a close crop around the altar, the cross and the priest.'},
    {'id': 'art-rites-compare', 'used': 'Compare the rites', 'href': '/rites/compare/', 'title': 'The Foundation of the Trinitarian Order',
     'artist': 'Juan Carre\u00f1o de Miranda (1614 to 1685) and Francisco Rizi', 'date': '1666 (signed and dated on the painting)',
     'museum': 'Mus\u00e9e du Louvre, Paris (RF 1964 36)',
     'license': 'Public domain. Photograph via Wikimedia Commons.', 'source': 'https://commons.wikimedia.org/wiki/File:La_Fondation_de_l%27ordre_des_Trinitaires_-_Juan_Carre%C3%B1o_de_Miranda_;_Francisco_Rizi_-_Mus%C3%A9e_du_Louvre_Peintures_RF_1964_36.jpg',
     'note': 'Cropped to the altar and the priest and resized; no retouching and no tint.'},
    {'id': 'art-resources', 'used': 'Resources', 'href': '/resources/', 'title': 'The Adoration of the Magi',
     'artist': 'Sebastiano Ricci (1659 to 1734)', 'date': 'about 1726',
     'museum': 'The Courtauld, London (P.1978.PG.342)',
     'license': 'Public domain. Photograph via Wikimedia Commons.', 'source': 'https://commons.wikimedia.org/wiki/File:Ricci_-_Adoration_of_the_Magi,_c.1726,_P.1978.PG.342,_The_Courtauld,_London_(Samuel_Courtauld_Trust).jpg',
     'note': 'The whole painting, resized; no cropping, retouching, or colour change.'},
    {'id': 'art-work-confessions', 'used': 'Confessions (book page)', 'href': '/work/confessions/', 'title': 'Saint Augustine',
     'artist': 'Philippe de Champaigne (1602 to 1674)', 'date': 'about 1645 to 1650',
     'museum': 'Los Angeles County Museum of Art (LACMA)',
     'license': 'Public domain, via Wikimedia Commons. The Commons file page names the museum\u2019s online database, entry 171584, as its source.',
     'source': 'https://commons.wikimedia.org/wiki/File:Saint%20Augustine%20by%20Philippe%20de%20Champaigne.jpg',
     'note': 'Resized from the 3135 by 4000 pixel file; no retouching and no colour change.'},
    {'id': 'art-trinity', 'used': 'The Trinity (Church Documents)', 'href': '/magisterium/trinity/', 'title': 'The Trinity',
     'artist': 'Hendrik van Balen the Elder', 'date': 'about 1620', 'museum': 'The Cleveland Museum of Art (1996.26), Mr. and Mrs. William H. Marlatt Fund',
     'license': 'CC0 (Cleveland Museum of Art Open Access).',
     'note': 'Cropped from the whole painting; no retouching and no colour change. The black corners of the arched panel are left to blend into the page.'},
    {'id': 'art-eucharist', 'used': 'The Eucharist (Church Documents)', 'href': '/magisterium/eucharist/', 'title': 'The Supper at Emmaus',
     'artist': 'Giovanni Battista Piazzetta', 'date': 'about 1720', 'museum': 'The Cleveland Museum of Art (1931.245)',
     'license': 'CC0 (Cleveland Museum of Art Open Access).',
     'note': 'The whole painting; no retouching and no colour change.'},
    {'id': 'art-our-lady', 'used': 'Our Lady (Church Documents)', 'href': '/magisterium/our-lady/', 'title': 'The Immaculate Conception',
     'artist': 'Bartolome Esteban Murillo', 'date': 'about 1680', 'museum': 'The Cleveland Museum of Art (1959.189)',
     'license': 'CC0 (Cleveland Museum of Art Open Access).',
     'note': 'The whole painting; no retouching and no colour change.'},
    {'id': 'art-papacy', 'used': 'The Papacy (Church Documents)', 'href': '/magisterium/papacy/', 'title': 'The Tears of Saint Peter',
     'artist': 'Jusepe de Ribera', 'date': 'about 1612 to 1613', 'museum': 'The Metropolitan Museum of Art, New York (2012.416)',
     'license': 'Public domain (The Metropolitan Museum of Art Open Access).',
     'note': 'The whole painting; no retouching and no colour change.'},
    {'id': 'art-magisterium', 'used': 'Church Documents', 'href': '/magisterium/', 'title': 'The Monastery of San Pedro (Our Lady of the Snows)',
     'artist': 'Frederic Edwin Church', 'date': '1879', 'museum': 'The Cleveland Museum of Art (1915.684)',
     'license': 'CC0 (public domain), Cleveland Museum of Art Open Access.',
     'source': 'https://www.clevelandart.org/art/1915.684',
     'note': 'A wide crop of the painting and a taller crop for phones; no retouching and no colour change.'},
    {'id': 'art-summa', 'used': 'Summa Theologiae', 'href': '/summa/', 'title': 'A monk praying, presumably Saint Thomas Aquinas',
     'artist': 'Circle of Peter Paul Rubens', 'date': 'date not confirmed', 'museum': 'Holding museum not confirmed',
     'license': 'Public domain, via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:A%20monk%20praying%2C%20presumably%20Saint%20Thomas%20Aquinas%20%28by%20Circle%20of%20Peter%20Paul%20Rubens%29.jpg',
     'note': 'Resized from the 3219 by 4000 pixel file; no retouching and no colour change.'},
    {'id': 'art-doctors', 'used': 'Doctors of the Church', 'href': '/doctors/', 'title': 'Saint Jerome and the Angel',
     'artist': 'Simon Vouet (1590 to 1649)', 'date': 'about 1622 to 1625',
     'museum': 'National Gallery of Art, Washington (accession 1961.9.52), Samuel H. Kress Collection',
     'license': 'CC0 (National Gallery of Art Open Access).', 'source': 'https://www.nga.gov/collection/art-object-page.46151.html',
     'note': 'Cropped from the left and right to the right 87 percent of the museum file, then resized; no retouching.'},
    {'id': 'art-saints', 'used': 'Saints', 'href': '/saints/', 'title': 'The Ecstasy of Saint Francis',
     'artist': 'Giovanni Baglione (1566 to 1643)', 'date': '1601',
     'museum': 'The Art Institute of Chicago (accession 2002.378), Bequest of Suzette Morton Davidson',
     'license': 'CC0 (Art Institute of Chicago public domain).', 'source': 'https://www.artic.edu/artworks/160030',
     'note': 'Cropped to the top 80 percent of the museum file and resized; no retouching.'},
    {'id': 'art-reading', 'used': 'Reading Lists', 'href': '/reading/', 'title': 'The Inspiration of Saint Matthew',
     'artist': 'Caravaggio (1571 to 1610)', 'date': 'about 1602', 'museum': 'San Luigi dei Francesi, Rome',
     'license': 'Public domain. Photograph via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:The_Inspiration_of_Saint_Matthew-Caravaggio_(1602).jpg',
     'note': 'Cropped to the top 70 percent of the photograph and resized; no retouching.'},
    {'id': 'art-councils', 'used': 'Ecumenical Councils', 'href': '/councils/', 'title': 'Christ among the Doctors',
     'artist': 'Orazio Borgianni (about 1574 to 1616)', 'date': 'about 1609',
     'museum': 'Rijksmuseum, Amsterdam (SK-C-1709), on loan from the Broere Charitable Foundation',
     'license': 'Public Domain Mark 1.0.', 'source': 'https://www.rijksmuseum.nl/en/collection/SK-C-1709',
     'note': 'The whole painting, resized from the museum file; no crop and no retouching.'},
    {'id': 'art-season-advent', 'used': 'Advent season', 'href': '/reading/advent/', 'title': 'The Angel of the Annunciation',
     'artist': 'Sebastiano Ricci (1659 to 1734)', 'date': 'early eighteenth century', 'museum': 'Offered at Sotheby\u2019s, lot 190; present owner not given',
     'license': 'Public domain. Photograph from Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Ricci_-_THE_ANGEL_OF_THE_ANNUNCIATION,_lot.190.jpg',
     'note': 'Resized for the page; no retouching.'},
    {'id': 'art-season-christmas', 'used': 'Christmas season', 'href': '/reading/christmas/', 'title': 'The Holy Family with the Infant Saint John',
     'artist': 'Sebastiano Ricci (1659 to 1734)', 'date': 'about 1710', 'museum': 'Private collection',
     'license': 'Public domain. Scan from the Web Gallery of Art, via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_-_Holy_Family_with_the_Infant_St_John_the_Baptist_-_WGA19419.jpg',
     'note': 'Resized for the page and lightly cleaned: dust specks and a few scratches were retouched out, the canvas grain was softened a little, and the tone and colour were lifted slightly. No repainting, and no detail added.'},
    {'id': 'art-season-christmas-epiphany', 'used': 'Christmas season (the Epiphany)', 'href': '/reading/christmas/', 'title': 'The Adoration of the Magi',
     'artist': 'Sebastiano Ricci (1659 to 1734)', 'date': 'about 1726', 'museum': 'The Courtauld, London (Samuel Courtauld Trust, P.1978.PG.342)',
     'license': 'Public domain. Photograph from Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Ricci_-_Adoration_of_the_Magi,_c.1726,_P.1978.PG.342,_The_Courtauld,_London_(Samuel_Courtauld_Trust).jpg',
     'note': 'Resized for the page; no retouching.'},
    {'id': 'art-scripture', 'used': 'Sacred Scripture', 'href': '/scripture/', 'title': 'The Sermon on the Mount',
     'artist': 'Sebastiano Ricci (1659 to 1734)', 'date': 'about 1725', 'museum': 'Sold at Sotheby\u2019s (lot 175); the present owner is not confirmed',
     'license': 'Public domain. Photograph via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Ricci_-_THE_SERMON_ON_THE_MOUNT,_lot.175.jpg',
     'note': 'The white border of the auction photograph was cropped away and the picture resized; no retouching.'},
    {'id': 'art-authors', 'used': 'Catholic Authors', 'href': '/authors/', 'title': 'Saint Ambrose',
     'artist': 'Francisco de Goya (1746 to 1828)', 'date': 'about 1796 to 1799', 'museum': 'Cleveland Museum of Art (1969.23)',
     'license': 'CC0 (Cleveland Museum of Art Open Access).', 'source': 'https://clevelandart.org/art/1969.23',
     'note': 'Cropped to the bishop and his book from the museum\u2019s print file and resized; no retouching.'},
    {'id': 'art-museum-editions', 'used': 'Museum Editions', 'href': '/museum-editions/', 'title': 'Moses Defending the Daughters of Jethro',
     'artist': 'Sebastiano Ricci (1659 to 1734)', 'date': 'between 1708 and 1711', 'museum': 'Private collection',
     'license': 'Public domain. Scan from the Web Gallery of Art, via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_-_Moses_Defending_the_Daughters_of_Jethro_-_WGA19429.jpg',
     'note': 'The whole scan, resized; no retouching.'},
    {'id': 'art-prayer-cards', 'used': 'Prayer cards', 'href': '/prayer-cards/', 'title': 'The Ecstasy of Saint Francis',
     'artist': 'Giovanni Battista Piazzetta (1682 to 1754)', 'date': 'date not given by the source', 'museum': 'Location not given by the source',
     'license': 'Public domain. Scan from the Web Gallery of Art, via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Ecstasy_of_St_Francis_-_WGA17423.jpg',
     'note': 'Cropped below the arched top and resized; no retouching.'},
    {'id': 'art-saints-calendar', 'used': 'Saints\u2019 calendar', 'href': '/saints/calendar/', 'title': 'The Guardian Angel with Saints Anthony of Padua and Gaetano Thiene',
     'artist': 'Giovanni Battista Piazzetta (1682 to 1754)', 'date': 'date not given by the source', 'museum': 'Location not given by the source',
     'license': 'Public domain. Scan from the Web Gallery of Art, via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Guardian_Angel_with_Sts_Anthony_of_Padua_and_Gaetano_Thiene_-_WGA17425.jpg',
     'note': 'Cropped below the arched top and resized; no retouching.'},
    {'id': 'art-prayers-of-the-saints', 'used': 'Prayers of the saints', 'href': '/prayers-of-the-saints/', 'title': 'The Virgin Appearing to Saint Philip Neri',
     'artist': 'Giovanni Battista Piazzetta (1682 to 1754)', 'date': 'date not given by the source', 'museum': 'Location not given by the source',
     'license': 'Public domain. Scan from the Web Gallery of Art, via Wikimedia Commons.',
     'source': 'https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Virgin_Appearing_to_St_Philip_Neri_-_WGA17415.jpg',
     'note': 'The whole scan, resized; no retouching.'},
    {'id': 'art-author-jerome', 'used': 'Jerome (author page)', 'href': '/author/jerome/', 'title': 'Saint Jerome',
     'artist': 'Jusepe de Ribera (1591 to 1652)', 'date': 'about 1638 to 1640', 'museum': 'Cleveland Museum of Art (1961.219), Mr. and Mrs. William H. Marlatt Fund',
     'license': 'CC0 (Cleveland Museum of Art Open Access).', 'source': 'https://clevelandart.org/art/1961.219',
     'note': 'Cropped to the saint and his book from the museum\u2019s print file and resized; no retouching.'},
]
PAINTING_FIELDS = ('id', 'used', 'href', 'title', 'artist', 'date', 'museum', 'license')


def painting_item(p):
    return ('<li id="' + E(p['id']) + '"><a href="' + E(p['href']) + '">' + E(p['used']) + '</a>: <cite>' + E(p['title']) + '</cite>, ' + E(p['artist'])
            + ', ' + E(p['date']) + '. ' + E(p['museum']) + '. ' + E(p['license'])
            + (' <a href="' + E(p['source']) + '" target="_blank" rel="noopener">Source</a>.' if p.get('source') else '')
            + (' ' + E(p['note']) if p.get('note') else '') + '</li>')
E = lambda s: html.escape(str(s), quote=True)


def plural(n, one, many=None):
    """'1 paragraph', '2 paragraphs', '1,204 words': every count on /credits/ agrees with its noun (QA, November 21, 2026)."""
    return format(n, ',') + ' ' + (one if n == 1 else many or one + 's')
BASIS = {  # one plain line per rights basis; the same words as BASIS in scripts/library.js
    'pd-date': 'Public domain in the USA by date of publication.',
    'pd-nonrenewal': 'Public domain in the USA: first published in the United States, and its copyright was not renewed.',
}


SUMMA_PART_LABELS = {
    'pg-17611-r2': 'First Part (Prima Pars)',
    'pg-17897-r2': 'First Part of the Second Part (Prima Secundae)',
    'pg-18755-r2': 'Second Part of the Second Part (Secunda Secundae)',
    'pg-19950-r2': 'Third Part (Tertia Pars)',
}


def clean_credit(s):
    return re.sub(r'(?: and corrected){2,}', ' and corrected', s or '')


def display_label(e):
    lbl = re.sub(r'(?:, corrected){2,}', ', corrected', e.get('label') or '')
    part = SUMMA_PART_LABELS.get(e.get('id'))
    if part and part not in lbl:
        return part + ', ' + lbl
    return lbl


def ext(href, label):
    return '<a href="' + E(href) + '" target="_blank" rel="noopener">' + label + '</a>'


def basis_line(e):
    """The colophon's rights sentence: from the recorded basis, else the first sentence of the edition's rights."""
    return BASIS.get(e.get('rightsBasis')) or (e.get('rights') or 'Rights not recorded.').split('. ')[0].rstrip('.') + '.'


def colophon(e):
    """The short colophon at the end of a hosted book: rights in one line, the source, the checked date, and the record link."""
    cr = clean_credit(e.get('editionCredit'))
    return ('<p class="small colophon">' + (E(cr) + '. ' if cr else '') + EV.line(EV.info(e['id'])) + ' ' + E(basis_line(e)) + (' ' + E(edition_credit.reuse_sentence(e)) if cr else '') + ' Source: ' + ext(e['source'], E(display_label(e))) + '. Checked '
            + E(e['checked']) + '. <a href="' + URL + '#ed-' + E(e['id']) + '">Full record in Sources and credits</a>. <a href="/guides/how-we-make-our-editions/">How we make our editions</a>.</p>')


def source_record(eid):
    p = ROOT / 'data/sources' / (eid + '.json')
    return json.loads(p.read_text()) if p.exists() else {}


def review_line(h):
    """The reviewer line of a translation: hidden (only the plain 'not reviewed' fact shows) until a person has signed with
    name, role, date and what they checked. It states that the review is one reader's and never suggests Church approval."""
    if not (h and all(h.get(k) for k in ('reviewer', 'role', 'date', 'scope'))):
        return 'Not reviewed by a person.'
    return ('Reviewed in part by ' + E(h['reviewer']) + ', ' + E(h['role']) + ', on ' + E(h['date']) + '. Checked: ' + E(h['scope'])
            + '. This is one reader\'s review of those pages. It is not an approval by the Church.')


def checks(r):
    """The collation or transcription result, from the edition's source record, in plain words."""
    if r.get('kind') == 'machine-translation':  # a translation of ours (docs/PROJECT-RULES.md, rule 13)
        t = r['translation']
        return ('Drafted by a language model (' + E(t['model']) + ') from ' + E(t['originalPrinting']) + ', ' + plural(t['blocks'], 'block')
                + ', one for each block of the original. Checked by script for block count, numerals, names, and length, with no flags; '
                + plural(len(t['backTranslation']['sample']), 'sentence') + ' translated back and compared; '
                + plural(len(t['uncertain']), 'rendering') + ' marked uncertain in the source record. '
                + review_line(t.get('humanReview')))
    if isinstance(r.get('collation'), str):  # a collation written up in words (the Standard Ebooks edition)
        return E(r['collation'])
    if r.get('kind') == 'collation' and isinstance(r.get('collation'), dict):
        c = r['collation']
        if c.get('checks'):
            return E(c['checks'])
        return ('Compared word for word with the printed witness'
                + (': ' + format(c['agreement'], '.1%') + ' agreement.' if 'agreement' in c else '.'))
    if r.get('collation'):
        c = r['collation']
        w = r.get('iaWitness') or {}
        return ('Compared word by word with the Internet Archive scan ' + ext(w.get('url', ''), E(w.get('identifier', ''))) + ' ('
                + E(w.get('year', '')) + '): ' + format(c['agreement'], '.1%') + ' of ' + plural(c['sourceWords'], 'word')
                + ' confirmed by its OCR; the differing passages are listed in the source record.')
    if r.get('scanException'):  # owner-approved, per edition (November 20, 2026)
        x = r['scanException']
        return ('Not compared with a scan: ' + E(x['reason']) + ' Hosted by an owner-approved exception (' + E(x['date']) + '); '
                + format(r['readGate']['readRate'], '.2%') + ' of ' + plural(r['readGate']['words'], 'word') + ' pass our automatic word check.')
    if r.get('readRate') is not None:
        fixes = len(r.get('handFixes') or [])
        return ('Transcribed from the scan: ' + format(r['readRate'], '.2%') + ' of ' + plural(r['words'], 'word') + ' read, '
                + plural(r.get('corrections', 0), 'OCR confusion') + ' repaired, ' + (plural(fixes, 'misreading') + ' corrected against the page images, each listed in the source record, ' if fixes else '')
                + plural(r.get('flaggedBlocks', 0), 'paragraph') + ' flagged for an unread word. Not a manual proofread.')
    return 'The file is kept byte for byte as its source published it, with its own notices; no collation is recorded.'


def book_record(w, e, libw):
    r = source_record(e['id'])
    lbl = display_label(e)
    rows = [('Rights', E(e.get('rights', ''))),
            ('Basis', E(BASIS.get(e.get('rightsBasis'), 'Not recorded separately; see the rights statement.'))),
            ('Evidence', E(e['rightsEvidence']) if e.get('rightsEvidence') else ''),
            ('Edition note', E(e['note']) if e.get('note') else ''),
            ('Source', ext(e['source'], E(lbl))),
            ('Source record', ext(PROVENANCE + e['id'] + '.json', 'provenance/' + E(e['id']) + '.json')),
            ('SHA-256', '<code>' + E(e['sha256']) + '</code>'),
            ('Checks', checks(r)),
            ('Checked', E(e['checked']))]
    vi = EV.info(e['id'])
    rows.insert(0, ('Version', E(EV.line(vi)[:-1])))
    rows.insert(1, ('Corrections log', '<ol class="corrections-log">' + ''.join(
        '<li>Version ' + str(x['version']) + (', ' + E(EV.long_date(x['date'])) if x['date'] else '') + ': ' + E(x['what'])
        + (' Retired ' + E(EV.long_date(x['retired'])) + '; still opens from older links.' if x['retired'] else '') + '</li>' for x in vi['log'])
        + '</ol>' if vi['log'] else ('See the Retired entry below.' if e.get('retired') else E(EV.NO_LOG))))
    if e.get('retired'):
        rt = e['retired']
        rows.insert(0, ('Retired', 'On ' + E(rt['date']) + ', replaced by <a href="' + URL + '#ed-' + E(rt['replacedBy']) + '">the corrected edition</a>: '
                        + E(rt['reason'])))
    tr = '<a id="tr-' + E(e['id']) + '"></a>' if '/credits/#tr-' in e['source'] else ''  # a translation of ours links here as its source
    return ('<section class="credit-record" id="ed-' + E(e['id']) + '">' + tr + '<h3><a href="/work/' + E(w['id']) + '/">' + E(w['title']) + '</a>, '
            + E(w['author']) + '</h3><p class="small muted">' + E(lbl) + ' (' + E(e['id']) + ')</p><dl class="credit-fields">'
            + ''.join('<dt>' + k + '</dt><dd>' + v + '</dd>' for k, v in rows if v) + '</dl></section>')


def portrait_entries(hub):
    """Every credited portrait an author page shows (app.js portraitOk(a,1): an image and a credit)."""
    return [a for a in hub['authors'] if a.get('img') and a.get('imgCredit')]


def _folded_authors():
    p = ROOT / 'data' / 'authors-folded.json'
    if not p.exists():
        return set()
    return set(json.loads(p.read_text(encoding='utf-8')).get('ids') or [])


FOLDED_AUTHORS = _folded_authors()


def author_href(aid):
    return '/authors/#' + E(aid) if aid in FOLDED_AUTHORS else '/author/' + E(aid) + '/'


def portrait_entry(a):
    c = a['imgCredit']
    lic = ext(c['licenseUrl'], E(c['license'])) if c.get('licenseUrl') else E(c['license'])
    src = 'Wikimedia Commons' if 'commons.wikimedia.org' in c['page'] else 'Wikipedia'
    return ('<li id="portrait-' + E(a['id']) + '"><a href="' + author_href(a['id']) + '">' + E(a['name']) + '</a>: portrait'
            + (' by ' + E(c['artist']) if c.get('artist') else '') + ', ' + lic + ', via ' + ext(c['page'], src) + '.</li>')


def wiki_url(a):
    return next((l['url'] for l in a.get('links') or [] if 'wikipedia.org/wiki/' in l.get('url', '')), None)


def wiki_entries(hub, hosted_authors):
    """Every author page that shows a Wikipedia excerpt (authors with a hosted work; tools/build_static.py and app.js)."""
    return [a for a in hub['authors'] if a['id'] in hosted_authors and a.get('extract')
            and a['extract'] not in (a.get('desc') or a.get('wikiDesc') or '')]


def wiki_entry(a):
    wk = wiki_url(a)
    wt = urllib.parse.unquote(wk.split('/wiki/')[1]).replace('_', ' ') if wk else a['name']
    return ('<li id="wiki-' + E(a['id']) + '"><a href="/author/' + E(a['id']) + '/">' + E(a['name']) + '</a>: the excerpt is from Wikipedia, '
            + (ext(wk, '“' + E(wt) + '”') if wk else '“' + E(wt) + '”') + ' (shortened), ' + ext(CC_BY_SA, 'CC BY-SA 4.0') + '.</li>')


def hosted_authors(lib):
    return {w['authorId'] for w in lib['works'] if w.get('authorId') and any(e.get('text') for e in w['editions'])}


def saint_art_items():
    """The painting at the top of each saint's page and the pictures in its panel: credits live here, not on the saint page (Micah, Dec 29 and Dec 30, 2026)."""
    art = json.loads((ROOT / 'data/saints-art.json').read_text(encoding='utf-8'))
    sj = json.loads((ROOT / 'data/saints.json').read_text(encoding='utf-8'))
    names = {x['id']: x['name'] for x in sj.get('saints') or []}
    out = []
    for sid, v in art.items():
        if sid.startswith('_') or not isinstance(v, dict):
            continue
        name = names.get(sid) or sid.replace('-', ' ').title()
        if v.get('caption'):
            out.append('<li id="saint-art-' + html.escape(sid) + '">Saint page, <a href="/saints/' + html.escape(sid) + '/">' + html.escape(name) + '</a>: ' + v['caption'] + '</li>')
        for i, it in enumerate((v.get('more') or {}).get('items') or []):
            out.append('<li id="saint-art-' + html.escape(sid) + '-' + str(i + 1) + '">Saint page, <a href="/saints/' + html.escape(sid) + '/">' + html.escape(name) + '</a>, ' + html.escape(it.get('line', '')) + ': ' + html.escape(it.get('credit', '')) + '</li>')
    return ''.join(out)


ART_LABELS = (('library', 'Reading room'), ('magisterium', 'Church Documents'), ('councils', 'Councils'), ('saints', 'Saints'),
              ('summa', 'Summa'), ('prayers', 'Prayer'), ('doctors', 'Doctors of the Church'),
              ('reading', 'Reading Lists'))  # section-header engravings (tools/site_copy.py PAGE_ART)


def page_html(lib, hub, hero_credit):
    import site_copy, museum_editions, prayer_cards, forgotten_paintings
    libw = {w['id']: w for w in lib['works']}
    books = [(w, e) for w in sorted(lib['works'], key=lambda w: (w['title'].lower(), w['id'])) for e in w['editions'] if e.get('text')]
    P = portrait_entries(hub)
    W = wiki_entries(hub, hosted_authors(lib))
    return ('<div class="page-head"><div class="eyebrow">Bibliotheca Catholica</div><h1>Sources and credits</h1>'
            '<p class="lede">Where every hosted book, portrait, and excerpt comes from, and why each may be shown here.</p></div>'
            '<p>Each reading page ends with a short colophon and each author page with small credit links. They point to the full '
            'record on this page. How a book is made, from the named printing to the credit line, is on <a href="/guides/how-we-make-our-editions/">How we make our editions</a>. How rights are decided is on ' + '<a href="/rights/">Rights &amp; Permissions</a>' + '; the site’s own '
            'licences are on <a href="/licensing/">Licensing &amp; credits</a>. To report a problem with a credit or a text, use '
            '<a href="/takedown/">Takedown requests</a>.</p>'
            '<nav class="credits-toc" aria-label="On this page"><a href="' + URL + '#books">Books (' + str(len(books)) + ')</a> · <a href="' + URL + '#portraits">Portraits ('
            + str(len(P)) + ')</a> · <a href="' + URL + '#wikipedia">Wikipedia excerpts (' + str(len(W)) + ')</a> · <a href="' + URL + '#paintings">Paintings</a> · <a href="' + URL + '#images">Other images</a></nav>'
            '<h2 id="books">Books</h2><p>Every hosted edition, including retired editions kept for earlier links. A SHA-256 identifies the exact file served.</p>'
            + ''.join(book_record(w, e, libw) for w, e in books)
            + '<h2 id="portraits">Portraits</h2><ul class="credit-list">' + ''.join(portrait_entry(a) for a in P) + '</ul>'
            + '<h2 id="wikipedia">Wikipedia excerpts</h2><p>These excerpts are shortened from Wikipedia and shared under CC BY-SA 4.0; they are '
            'not covered by the site’s own licences.</p><ul class="credit-list">' + ''.join(wiki_entry(a) for a in W) + '</ul>'
            + '<h2 id="paintings">Paintings</h2><p>The paintings shown at the top of a page, with where each is kept and its license.</p><ul class="credit-list">'
            + ''.join(painting_item(p) for p in PAINTINGS) + '</ul>'
            + '<h2 id="images">Other images</h2><ul class="credit-list">'
            + museum_editions.credit_items(libw)
            + prayer_cards.credit_items(libw)
            + forgotten_paintings.credit_items()
            + saint_art_items()
            + '<li>Book covers are Bibliotheca Catholica’s own typographic designs' + ('' if not OWNER_ART else ', except where a cover names a painting or photograph supplied by the site’s owner') + '.</li>'
            + ''.join('<li id="cover-' + k + '">Cover of ' + html.escape(next((w['title'] for w, e in books if e['id'] == k), k)) + ' (' + html.escape(k) + '): ' + html.escape(v['credit']) + '</li>' for k, v in sorted(OWNER_ART.items())) + '</ul>')
