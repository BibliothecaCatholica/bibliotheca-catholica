"""Site copy shared by the static build and the app (v17 SEO).

tools/build_static.py renders these into the pre-rendered home page (index.html, between the
static-home markers), into /about/, and into data/site-copy.js (window.SITE_COPY) so app.js shows the
same text on #/ and #/about.  Plain facts only: every count comes from the data files; no rankings,
reviews, or claims we cannot check.  Oxford commas; follow the money rules in AGENTS.md.
"""
import datetime,html,os,re
E=html.escape
from rights_rule import pd_last_year,rule_sentence
import study_partner
# (path, label, one-line description) for the home page's "Sections of the library" list
SECTION_LINKS=[
 ('/library/','The reading room','classic texts to read here, with source editions and rights notes'),
 ('/authors/','Catholic Authors','biographies and works online, from the Apostolic Fathers to today'),
 ('/saints/','Saints & Hagiography','sourced feast days, the saints of legend, and the old lives of the saints'),
 ('/doctors/','Doctors of the Church','the saints honored for eminent teaching'),
 ('/timeline/','Timeline','saints and writers through the centuries'),
 ('/editions/','Editions & Translations','which translation of each classic to read or buy'),
 ('/reading/','Reading Lists','curated paths for beginners, apologetics, spiritual classics, and more'),
 ('/reading/advent-2026/','Advent with the Fathers','a daily reading plan for Advent 2026, November 29 to December 24'),
 ('/scripture/','Sacred Scripture','Bibles, commentaries, and daily readings'),
 ('/magisterium/','Church Documents','catechisms, councils, encyclicals, and canon law'),
 ('/prayers/','Prayers & Devotions','the common prayers of the Church and the Rosary'),
 ('/resources/','Resources','the few places we send you for the day’s readings, a parish, and official texts'),
 ('/rare/','Rare & Obscure','lesser-known books and manuscripts online'),
 ('/data/','Open Data','the catalog as JSON and CSV, free to reuse'),
]
INFO_LINKS=[('/about/','About the library'),('/policy/','Fidelity & Editorial Policy'),('/rights/','Rights & Permissions'),('/takedown/','Takedown requests'),('/support/','Support the Library')]
LICENSING_URL='/licensing/'
def a(href,label):return '<a href="'+E(href)+'">'+E(label)+'</a>'
# The two research guides under /guides/ (tools/guide_pages.py). Until December 21, 2026 no page linked to them, so they
# were reachable only through the sitemap. One list of links, used on the home page, /about/, /magisterium/ (static page and
# app, SITE_COPY.guidesLine), and in the footer's Study tools (tools/templates/index.html).
GUIDES=[('/guides/verify-church-father-quotes-with-ai/','How to verify Church Father quotes with AI'),
        ('/guides/magisterium-ai-vs-chatgpt-catholic-research/','Magisterium AI vs. ChatGPT for Catholic research')]
GUIDE_LINKS=' and '.join(a(h,l) for h,l in GUIDES)
GUIDES_LINE=('<p class="home-guides"><span class="k">Guides</span> '+' · '.join(a(h,l) for h,l in GUIDES)+'</p>')

# --- Seasonal blocks (December 21, 2026). A block that belongs to a season is wrapped as
#   <!-- season from=YYYY-MM-DD until=YYYY-MM-DD --> <tag data-show-from=… data-show-until=… [hidden]> … <!-- /season -->
# (either date may be absent). Dates are inclusive and read in the library's time zone (America/Chicago).
# The static build (apply_season, every page) drops a block whose until date has passed and shows one whose from date has
# come, so crawlers and readers without JavaScript see the right season from the next deploy on. With JavaScript,
# BCSeason() in scripts/boot.js (and scripts/chrome.js on /study/) does the same in the reader's own date, so a block flips
# on its day even before the next deploy. Committed data (data/site-copy.js, data/guide.js) keeps every block, unpruned,
# so builds stay reproducible. BC_TODAY=YYYY-MM-DD in the environment overrides the date, for previews and tests.
SEASON_RE=re.compile(r'<!-- season(?: from=(\d{4}-\d{2}-\d{2}))?(?: until=(\d{4}-\d{2}-\d{2}))? -->(.*?)<!-- /season -->',re.S)
def season_today():
    v=os.environ.get('BC_TODAY','').strip()
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}',v):return v
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo('America/Chicago')).date().isoformat()
    except Exception:
        return datetime.date.today().isoformat()
def in_season(frm,until,today=None):
    t=today or season_today()
    return (not frm or t>=frm) and (not until or t<=until)
def seasonal(frm,until,tag,attrs,inner):
    """One seasonal block: the wrapper element carries its dates, and is hidden until its from date."""
    d=(' data-show-from="'+frm+'"' if frm else '')+(' data-show-until="'+until+'"' if until else '')
    return ('<!-- season'+(' from='+frm if frm else '')+(' until='+until if until else '')+' -->'
            '<'+tag+attrs+d+(' hidden' if frm else '')+'>'+inner+'</'+tag+'><!-- /season -->')
def apply_season(s,today=None):
    """Static pages: keep the blocks in season (shown), drop the ones that are over, keep future ones hidden."""
    t=today or season_today()
    def one(m):
        frm,until,inner=m.group(1),m.group(2),m.group(3)
        if until and t>until:return ''
        if frm and t>=frm:inner=re.sub(r'^(<[a-z][^>]*?) hidden>',r'\1>',inner,count=1)
        return m.group(0)[:m.start(3)-m.start(0)]+inner+'<!-- /season -->'
    return SEASON_RE.sub(one,s)

def turns_with_the_year(words):
    """Copy that states the public-domain year line, for this year and the next, as two dated blocks: the line moves every
    January 1 and the pages may not be rebuilt that day. words(date) returns the HTML for that date."""
    y=int(season_today()[:4])
    return (seasonal('','%d-12-31'%y,'span','',words(datetime.date(y,1,1)))
            +seasonal('%d-01-01'%(y+1),'','span','',words(datetime.date(y+1,1,1))))
def rule_copy():
    """The hosting rule (tools/rights_rule.py) as page copy."""
    return turns_with_the_year(lambda d:E(rule_sentence(d)))
def pd_year_copy(add=0):
    """The last public-domain year by date (plus `add`), as page copy."""
    return turns_with_the_year(lambda d:str(pd_last_year(d)+add))
# Lent 2027 EPUB Pilot waitlist (owner request, December 21, 2026). Live from December 25, 2026 (the day after the Advent plan
# ends) to Ash Wednesday, February 10, 2027. One Substack URL with the owner's campaign tags; each link carries
# data-bundle-interest, so scripts/analytics.js sends bundle_interest_click (docs/ANALYTICS.md) beside the usual outbound_click.
ADVENT_UNTIL='2026-12-24'
LENT_FROM='2026-12-25'
LENT_UNTIL='2027-02-10'
LENT_URL='https://bibliothecacatholica.substack.com/?utm_source=site&utm_medium=banner&utm_campaign=lent_2027_epub'
LENT_LINE='The Lent 2027 EPUB Pilot is free for newsletter readers. Join on Substack before Ash Wednesday, February 10.'
AFTER_LENT_LINE='News of new texts, guides, and features from the library, by email. Free.'
def lent_link(label,position,cls='',variant='waitlist_link'):
    return ('<a'+(' class="'+cls+'"' if cls else '')+' href="'+E(LENT_URL)+'" target="_blank" rel="noopener" data-bundle-interest="lent-2027-epub-pilot" '
            'data-cta-position="'+E(position)+'" data-cta-variant="'+E(variant)+'">'+E(label)+'</a>')
def footer_newsletter(subscribe):
    """The footer's newsletter slot on every page (tools/templates/index.html): the Advent line through December 24, the Lent
    waitlist from December 25 to February 10, then a plain line. Exactly one is shown at a time."""
    return ('<div class="footer-newsletter">'
     +seasonal('',ADVENT_UNTIL,'div',' class="nl-season"','<p class="nl-line">'+E(NEWSLETTER_LINE)+'</p><a class="nl-btn" href="'+subscribe+'" target="_blank" rel="noopener">Subscribe to the newsletter</a>')
     +seasonal(LENT_FROM,LENT_UNTIL,'div',' class="nl-season"','<p class="nl-line">'+E(LENT_LINE)+'</p>'+lent_link('Join for the free Lent EPUB','footer','nl-btn','site_banner'))
     +seasonal('2027-02-11','','div',' class="nl-season"','<p class="nl-line">'+E(AFTER_LENT_LINE)+'</p><a class="nl-btn" href="'+subscribe+'" target="_blank" rel="noopener">Subscribe to the newsletter</a>')
     +'</div>')
def newsletter_line(today=None):
    """The footer line in season on a given day (tests)."""
    t=today or season_today()
    return NEWSLETTER_LINE if t<=ADVENT_UNTIL else LENT_LINE if t<=LENT_UNTIL else AFTER_LENT_LINE
def advent_closeout():
    """The closing card at the end of /reading/advent-2026/ (owner's wording, December 21, 2026), from December 25."""
    return seasonal(LENT_FROM,LENT_UNTIL,'aside',' class="closeout-card" aria-labelledby="closeout-h"',
     '<h2 id="closeout-h">Finished Advent with the Fathers?</h2>'
     '<p>Join our Substack for the free Lent 2027 EPUB Pilot before Ash Wednesday (February 10).</p>'
     '<p>'+lent_link('Join on Substack','advent_closeout','btn ghost','advent_closeout')+'</p>'
     '<p class="small nl-fine">Signing up happens on Substack under its own <a href="https://substack.com/privacy" target="_blank" rel="noopener">privacy policy</a>.</p>')
# Design part 2 (owner-approved brief, November 12, 2026): a calm home. One search (the header), a hero with one
# filled button and one text link, three plain links, a one-line Today (filled in by app.js), and two sentences about
# the library. Budget: at most 25 links before the footer.
# Design refresh (owner's pick, November 17, 2026: "Saints first", docs/research/design-directions-2026-11.md): the hero is a
# tinted band with the engraving beside the title, and the eight portraits are the main gallery, each with the book to
# begin with (HOME_BEGIN: a hosted work by that person). HOME_SHELF is the earlier Start here list, kept for the previews.
HOME_PEOPLE=['augustine-of-hippo','thomas-aquinas','teresa-of-avila','john-henry-newman']  # December 9, 2026: four saints in arched frames
HOME_SHELF=['confessions','imitation-of-christ','story-of-a-soul','apologia','orthodoxy']
HOME_POOL=HOME_PEOPLE+['bede-the-venerable','catherine-of-siena']  # December 9, 2026: with JavaScript the home shows four of these, by day (rotation in app.js)
HOME_BEGIN={'augustine-of-hippo':'confessions','thomas-aquinas':'summa-theologiae','teresa-of-avila':'life-of-teresa','john-henry-newman':'apologia','bede-the-venerable':'bede-ecclesiastical-history','catherine-of-siena':'catherine-letters'}
# Painted look (owner's pick, December 22, 2026; painting changed December 23, 2026): Piazzetta's Martyrdom of Saint James (1722, San Stae,
# Venice; public domain), graded by tools/make_home_hero.py and set on the oxblood ground by styles.css ("Home painting") so its edges melt into the page and the title
# sits on the dark side. Records and checksums: data/painted-art.json.
HERO_IMG=('<img class="hero-art" src="/assets/hero/home-james-1000.webp" srcset="/assets/hero/home-james-600.webp 600w, '
     '/assets/hero/home-james-1000.webp 1000w" '
     'sizes="(max-width: 900px) 112vw, 58vw" width="1000" height="1235" fetchpriority="high" decoding="async" '
     'alt="Painting: the executioner, at left, pulls a rope across Saint James, an old man with a white beard who looks up toward heaven, in a dark scene lit from the side.">')
HERO_CREDIT='Giovanni Battista Piazzetta, The Martyrdom of Saint James, 1722. San Stae, Venice. Public domain. Photograph via Wikimedia Commons.'
# Section-header engravings (owner's pick of option A in PR #95, November 20, 2026): the home hero's Doré style carried
# into five section heads. Each plate is cropped from the 1871 Berlin Göttliche Komödie scan on Wikimedia Commons (public
# domain) and credited under its own band and on /credits/. Keys are the page keys used by both renderers.
_PDP = 'https://commons.wikimedia.org/wiki/File:'
PAGE_ART = {
 'library': ('reading-room-preti', 'Saint John the Baptist Preaching', 'https://www.metmuseum.org/art/collection/search/438824', 1596, 2256,
             'Painting: Saint John the Baptist, bare-shouldered, one arm raised, a cross-topped staff against his chest, a banner and an evening sky behind him.'),
 'magisterium': ('magisterium-saraceni', 'Saint Gregory the Great', 'https://commons.wikimedia.org/wiki/File:Carlo%20Saraceni%20-%20St%20Gregory%20the%20Great%20-%20WGA20833.jpg', 770, 1080,
             'Painting: Saint Gregory the Great, a bald old pope in a red cape, writes with a quill at his desk beside the papal tiara while a white dove hovers above his shoulder.'),
 'councils': ('councils-borgianni', 'Christ among the Doctors', 'https://www.rijksmuseum.nl/en/collection/SK-C-1709', 1000, 743,
             'Painting: the boy Christ in a red tunic and green mantle speaks to a ring of turbaned teachers, one of whom leans over an open book.'),
 'saints': ('saints-baglione', 'The Ecstasy of Saint Francis', 'https://www.artic.edu/artworks/160030', 1000, 1057,
             'Painting: Saint Francis in a brown habit swoons back in the arms of two angels, one hand resting on a skull.'),
 'summa': ('summa-rubens', 'A monk praying, presumably Saint Thomas Aquinas', 'https://commons.wikimedia.org/wiki/File:A%20monk%20praying%2C%20presumably%20Saint%20Thomas%20Aquinas%20%28by%20Circle%20of%20Peter%20Paul%20Rubens%29.jpg', 1400, 1740,
             'Painting: a Dominican friar in a black cloak and white habit kneels with his hands pressed together before a small crucifix, a closed book on the table beside him.'),
 # Extended to five more sections (November 21, 2026), no plate repeated
 'prayers': ('prayers-ricci', 'Christ on the Mount of Olives', 'https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_031.jpg', 2012, 1523,
             'Painting: Christ kneels in prayer in the Garden of Gethsemane, his hand raised, while an angel in flight holds out the chalice, under a night sky with a moon.'),
 # A book page opens on a painting (data/painted-art.json "confessions"; the page is /work/<id>/ and the key is 'work-<id>')
 'work-confessions': ('work-confessions-champaigne', 'Saint Augustine', 'https://commons.wikimedia.org/wiki/File:Saint%20Augustine%20by%20Philippe%20de%20Champaigne.jpg', 1600, 2041,
             'Painting: Saint Augustine in a bishop\u2019s gold-embroidered cope looks up toward a ray of light, a pen in one hand and a flaming heart in the other, at his desk among books.'),
 'season-christmas': ('season-christmas-ricci', 'The Holy Family with the Infant Saint John', 'https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_-_Holy_Family_with_the_Infant_St_John_the_Baptist_-_WGA19419.jpg', 757, 1002,
             'Painting: the Virgin sits with the Christ Child on her lap, Saint Joseph leaning on his hand behind them, and the young Saint John reaching up, against a dark ground.'),
 'season-advent': ('season-advent-ricci', 'The Angel of the Annunciation', 'https://commons.wikimedia.org/wiki/File:Ricci_-_THE_ANGEL_OF_THE_ANNUNCIATION,_lot.190.jpg', 1568, 2000,
             'Painting: the angel Gabriel, a young man with curling auburn hair and blue robes, looks aside and raises one finger, a white lily in his other hand, against a warm golden ground.'),
 'doctors': ('doctors-vouet', 'Saint Jerome and the Angel', 'https://www.nga.gov/collection/art-object-page.46151.html', 1000, 913,
             'Painting: Saint Jerome, bare-shouldered in a red cloak, looks up from his writing as an angel with a trumpet leans in beside him.'),
 'rites': ('rites-altar-meirelles', 'The First Mass in Brazil', 'https://commons.wikimedia.org/wiki/File:Meirelles-primeiramissa2.jpg', 1040, 980,
             'Painting: a priest raises the chalice at an altar beneath a tall wooden cross on a Brazilian shore, with a monk and Portuguese soldiers kneeling around him.'),
 'rites-compare': ('rites-carreno', 'The Foundation of the Trinitarian Order', 'https://commons.wikimedia.org/wiki/File:La_Fondation_de_l%27ordre_des_Trinitaires_-_Juan_Carre%C3%B1o_de_Miranda_;_Francisco_Rizi_-_Mus%C3%A9e_du_Louvre_Peintures_RF_1964_36.jpg', 1000, 697,
             'Painting: a priest in a gold vestment lifts the Host at an altar with the Virgin above it, while servers and a deacon kneel and look up at it.'),
 'resources': ('resources-ricci', 'The Adoration of the Magi', 'https://commons.wikimedia.org/wiki/File:Ricci_-_Adoration_of_the_Magi,_c.1726,_P.1978.PG.342,_The_Courtauld,_London_(Samuel_Courtauld_Trust).jpg', 1141, 1200,
             'Painting: the three kings kneel before the Child in Mary\u2019s arms, a ray of light falling from angels above a ruined arch.'),
 'classics': ('classics-rembrandt', 'Aristotle with a Bust of Homer', 'https://www.metmuseum.org/art/collection/search/437394', 3792, 4000,
             'Painting: Aristotle in a dark cap and gold chain rests a hand on a bust of Homer and gazes at it.'),
 'reading': ('reading-caravaggio', 'The Inspiration of Saint Matthew', 'https://commons.wikimedia.org/wiki/File:The_Inspiration_of_Saint_Matthew-Caravaggio_(1602).jpg', 1000, 1095,
             'Painting: Saint Matthew in an orange cloak, a halo above him, looks up from his open book as an angel swoops down out of the dark to guide his hand.'),

 # Seven more doors on the shared painted band (December 24, 2026), each a painting the owner approved for the site; no plate repeats
 'scripture': ('scripture-ricci', 'The Sermon on the Mount', 'https://commons.wikimedia.org/wiki/File:Ricci_-_THE_SERMON_ON_THE_MOUNT,_lot.175.jpg', 888, 623,
             'Painting: Christ sits among his disciples on a hillside, one hand raised as he teaches, while the men around him kneel, stand and listen and a small angel flies above.'),
 'authors': ('authors-goya', 'Saint Ambrose', 'https://clevelandart.org/art/1969.23', 1000, 1072,
             'Painting: Saint Ambrose, a bearded bishop in a white mitre and gold and white vestments, looks up from the book on his knee, pen in hand, against a dark ground.'),
 'museum-editions': ('museum-editions-ricci', 'Moses Defending the Daughters of Jethro', 'https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_-_Moses_Defending_the_Daughters_of_Jethro_-_WGA19429.jpg', 957, 626,
             'Painting: Moses in an orange tunic swings a staff at shepherds who crowd the well, as two young women step back at the left.'),
 'prayer-cards': ('prayer-cards-piazzetta', 'The Ecstasy of Saint Francis', 'https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Ecstasy_of_St_Francis_-_WGA17423.jpg', 594, 750,
             'Painting: an angel in white and gold holds Saint Francis in his arms as the saint swoons, a brother kneeling below with a book.'),
 'saints-calendar': ('saints-calendar-piazzetta', 'The Guardian Angel with Saints Anthony of Padua and Gaetano Thiene', 'https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Guardian_Angel_with_Sts_Anthony_of_Padua_and_Gaetano_Thiene_-_WGA17425.jpg', 547, 693,
             'Painting: a guardian angel with one arm stretched out points across a stormy sky above two kneeling saints, a cherub\u2019s head in the clouds behind.'),
 'prayers-of-the-saints': ('prayers-of-the-saints-piazzetta', 'The Virgin Appearing to Saint Philip Neri', 'https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Virgin_Appearing_to_St_Philip_Neri_-_WGA17415.jpg', 650, 1262,
             'Painting: the Virgin with the Child appears among angels in a dark sky above Saint Philip Neri, who kneels with his hands open toward her.'),
}
PLAIN_BAND=('timeline',)  # sections whose band is plain oxblood with no picture until a painting is chosen (styles.css, a plain band)
PAINTED_ART={'classics', 'magisterium', 'summa', 'library', 'prayers', 'resources', 'season-christmas', 'season-advent', 'work-confessions', 'doctors', 'saints', 'reading', 'councils', 'rites', 'rites-compare', 'scripture', 'authors', 'museum-editions', 'prayer-cards', 'saints-calendar', 'prayers-of-the-saints'}
PAINTED_SIZES={'rites': (640, 1040), 'scripture': (640, 888), 'museum-editions': (640, 957), 'saints-calendar': (547,), 'prayer-cards': (594,), 'prayers-of-the-saints': (650,), 'magisterium': (640, 770), 'resources': (640, 1000, 1141), 'work-confessions': (640, 1000, 1600)}  # file widths when they differ from the default
PAINTED_TALL=set()  # a tall painting shown near its real size beside the heading, its dark ground fading into the page (styles.css, .page-art.tall); ships 640 and 757 px files only
PAINTED_WIDE={'prayers'}  # painted bands whose picture spans the whole width, with the title over its dark middle (styles.css, .page-art.wide), and which also ship a 2000 px file  # keys whose art is a painting (Met Open Access, CC0), shown as a full-width band (styles.css, .page-art.painted)
PAINTED_CREDIT={'library':'<cite>Saint John the Baptist Preaching</cite>, Mattia Preti, about 1650. The Metropolitan Museum of Art (2005.477), '
 'Gift of Melissa O. Aronson, in memory of Thomas P. Miller, 2005. CC0 (Open Access), via <a href="https://www.metmuseum.org/art/collection/search/438824" target="_blank" rel="noopener">the Met</a>.'}
PAINTED_CREDIT['work-confessions']=('<cite>Saint Augustine</cite>, Philippe de Champaigne, about 1645 to 1650. Los Angeles County Museum of Art. Public domain, via '
 '<a href="https://commons.wikimedia.org/wiki/File:Saint%20Augustine%20by%20Philippe%20de%20Champaigne.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.')
PAINTED_CREDIT['season-christmas']=('<cite>The Holy Family with the Infant Saint John</cite>, Sebastiano Ricci, about 1710. Private collection. Public domain; lightly cleaned. '
 'Scan from the Web Gallery of Art, via <a href="https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_-_Holy_Family_with_the_Infant_St_John_the_Baptist_-_WGA19419.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.')
PAINTED_CREDIT['rites']=('<cite>The First Mass in Brazil</cite>, Victor Meirelles, 1859 to 1861. Museu Nacional de Belas Artes, Rio de Janeiro. Public domain. '
 'Photograph via <a href="https://commons.wikimedia.org/wiki/File:Meirelles-primeiramissa2.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.')
PAINTED_CREDIT['rites-compare']=('<cite>The Foundation of the Trinitarian Order</cite>, Juan Carre\u00f1o de Miranda and Francisco Rizi, signed and dated 1666. Mus\u00e9e du Louvre (RF 1964 36). Public domain. '
 'Photograph via Wikimedia Commons.')
PAINTED_CREDIT['season-advent']=('<cite>The Angel of the Annunciation</cite>, Sebastiano Ricci, early eighteenth century. Offered at Sotheby\u2019s (lot 190). Public domain. '
 'Photograph via <a href="https://commons.wikimedia.org/wiki/File:Ricci_-_THE_ANGEL_OF_THE_ANNUNCIATION,_lot.190.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.')
PAINTED_CREDIT['prayers']=('<cite>Christ on the Mount of Olives</cite>, Sebastiano Ricci, about 1730. Kunsthistorisches Museum, Vienna (inv. 9134). Public domain. '
 'Photograph: Yorck Project, via <a href="https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_031.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.')
PAINTED_CREDIT.update({
 'classics': '<cite>Aristotle with a Bust of Homer</cite>, Rembrandt, 1653. The Metropolitan Museum of Art (61.198). CC0 (Open Access), '
  'via <a href="https://www.metmuseum.org/art/collection/search/437394" target="_blank" rel="noopener">the Met</a>. '
  'Shadows lightened (gamma 0.72 on luminance, colour kept, deepest blacks unchanged); no cropping or retouching.',
 'scripture': '<cite>The Sermon on the Mount</cite>, Sebastiano Ricci, about 1725. Sold at Sotheby\u2019s (lot 175); present owner not confirmed. Public domain. Photograph via '
  '<a href="https://commons.wikimedia.org/wiki/File:Ricci_-_THE_SERMON_ON_THE_MOUNT,_lot.175.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'authors': '<cite>Saint Ambrose</cite>, Francisco de Goya, about 1796 to 1799. Cleveland Museum of Art (1969.23). CC0 (Open Access), via '
  '<a href="https://clevelandart.org/art/1969.23" target="_blank" rel="noopener">the Cleveland Museum of Art</a>.',
 'museum-editions': '<cite>Moses Defending the Daughters of Jethro</cite>, Sebastiano Ricci, between 1708 and 1711. Private collection. Public domain. Scan from the Web Gallery of Art, via '
  '<a href="https://commons.wikimedia.org/wiki/File:Sebastiano_Ricci_-_Moses_Defending_the_Daughters_of_Jethro_-_WGA19429.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'prayer-cards': '<cite>The Ecstasy of Saint Francis</cite>, Giovanni Battista Piazzetta. Public domain. Scan from the Web Gallery of Art, via '
  '<a href="https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Ecstasy_of_St_Francis_-_WGA17423.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'saints-calendar': '<cite>The Guardian Angel with Saints Anthony of Padua and Gaetano Thiene</cite>, Giovanni Battista Piazzetta. Public domain. Scan from the Web Gallery of Art, via '
  '<a href="https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Guardian_Angel_with_Sts_Anthony_of_Padua_and_Gaetano_Thiene_-_WGA17425.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'prayers-of-the-saints': '<cite>The Virgin Appearing to Saint Philip Neri</cite>, Giovanni Battista Piazzetta. Public domain. Scan from the Web Gallery of Art, via '
  '<a href="https://commons.wikimedia.org/wiki/File:Giovanni_Battista_Piazzetta_-_The_Virgin_Appearing_to_St_Philip_Neri_-_WGA17415.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'magisterium': '<cite>Saint Gregory the Great</cite>, Carlo Saraceni. Public domain, from the Web Gallery of Art file, via '
  '<a href="https://commons.wikimedia.org/wiki/File:Carlo%20Saraceni%20-%20St%20Gregory%20the%20Great%20-%20WGA20833.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'summa': '<cite>A monk praying, presumably Saint Thomas Aquinas</cite>, circle of Peter Paul Rubens. Public domain, via '
  '<a href="https://commons.wikimedia.org/wiki/File:A%20monk%20praying%2C%20presumably%20Saint%20Thomas%20Aquinas%20%28by%20Circle%20of%20Peter%20Paul%20Rubens%29.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'resources': '<cite>The Adoration of the Magi</cite>, Sebastiano Ricci, about 1726. The Courtauld, London (P.1978.PG.342). Public domain. '
  'Photograph via <a href="https://commons.wikimedia.org/wiki/File:Ricci_-_Adoration_of_the_Magi,_c.1726,_P.1978.PG.342,_The_Courtauld,_London_(Samuel_Courtauld_Trust).jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'doctors': '<cite>Saint Jerome and the Angel</cite>, Simon Vouet, about 1622 to 1625. National Gallery of Art, Washington, Samuel H. Kress Collection (1961.9.52). '
  'CC0 (Open Access), via <a href="https://www.nga.gov/collection/art-object-page.46151.html" target="_blank" rel="noopener">the National Gallery of Art</a>.',
 'saints': '<cite>The Ecstasy of Saint Francis</cite>, Giovanni Baglione, 1601. The Art Institute of Chicago, Bequest of Suzette Morton Davidson (2002.378). '
  'CC0 (public domain), via <a href="https://www.artic.edu/artworks/160030" target="_blank" rel="noopener">the Art Institute of Chicago</a>.',
 'reading': '<cite>The Inspiration of Saint Matthew</cite>, Caravaggio, about 1602. San Luigi dei Francesi, Rome. Public domain. '
  'Photograph via <a href="https://commons.wikimedia.org/wiki/File:The_Inspiration_of_Saint_Matthew-Caravaggio_(1602).jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.',
 'councils': '<cite>Christ among the Doctors</cite>, Orazio Borgianni, about 1609. Rijksmuseum, Amsterdam (SK-C-1709), on loan from the Broere Charitable Foundation. '
  'Public Domain Mark 1.0, via <a href="https://www.rijksmuseum.nl/en/collection/SK-C-1709" target="_blank" rel="noopener">the Rijksmuseum</a>.',
})
PAINTED_SHORT={'classics':'Aristotle with a Bust of Homer, Rembrandt, 1653. The Metropolitan Museum of Art (61.198). CC0. Shadows lightened.',
 'scripture':'Sebastiano Ricci, The Sermon on the Mount, about 1725. Sold at Sotheby\u2019s (lot 175). Public domain, via Wikimedia Commons.',
 'authors':'Francisco de Goya, Saint Ambrose, about 1796 to 1799. Cleveland Museum of Art (1969.23). CC0.',
 'museum-editions':'Sebastiano Ricci, Moses Defending the Daughters of Jethro, between 1708 and 1711. Private collection. Public domain, via Wikimedia Commons.',
 'prayer-cards':'Giovanni Battista Piazzetta, The Ecstasy of Saint Francis. Public domain, via Wikimedia Commons.',
 'saints-calendar':'Giovanni Battista Piazzetta, The Guardian Angel with Saints Anthony of Padua and Gaetano Thiene. Public domain, via Wikimedia Commons.',
 'prayers-of-the-saints':'Giovanni Battista Piazzetta, The Virgin Appearing to Saint Philip Neri. Public domain, via Wikimedia Commons.','magisterium':'Carlo Saraceni, Saint Gregory the Great. Public domain, via Wikimedia Commons.',
 'summa':'Circle of Peter Paul Rubens, A monk praying, presumably Saint Thomas Aquinas. Public domain, via Wikimedia Commons.',
 'resources':'Sebastiano Ricci, The Adoration of the Magi, about 1726. The Courtauld, London (P.1978.PG.342). Public domain. Photograph via Wikimedia Commons.',
 'rites':'The First Mass in Brazil: Victor Meirelles painted it in Paris, 1859 to 1861, from Pero Vaz de Caminha\u2019s letter to the king of Portugal. Museu Nacional de Belas Artes, Rio de Janeiro. Public domain.',
 'rites-compare':'Juan Carre\u00f1o de Miranda and Francisco Rizi, The Foundation of the Trinitarian Order, signed and dated 1666. Mus\u00e9e du Louvre (RF 1964 36). Public domain.',
'doctors':'Simon Vouet, Saint Jerome and the Angel, about 1622 to 1625. National Gallery of Art, Washington (1961.9.52). CC0.',
 'saints':'Giovanni Baglione, The Ecstasy of Saint Francis, 1601. The Art Institute of Chicago (2002.378). CC0.',
 'reading':'Caravaggio, The Inspiration of Saint Matthew, about 1602. San Luigi dei Francesi, Rome. Public domain. Photograph via Wikimedia Commons.',
 'councils':'Orazio Borgianni, Christ among the Doctors, about 1609. Rijksmuseum, Amsterdam (SK-C-1709). Public Domain Mark.',
 'work-confessions':'Philippe de Champaigne, Saint Augustine, about 1645 to 1650. Los Angeles County Museum of Art. Public domain, via Wikimedia Commons.',
 'library':'Saint John the Baptist Preaching, Mattia Preti, about 1650. The Metropolitan Museum of Art (2005.477). CC0.',
 'season-advent':'Sebastiano Ricci, The Angel of the Annunciation, early eighteenth century. Offered at Sotheby\u2019s (lot 190). Public domain.',
 'season-christmas':'Sebastiano Ricci, The Holy Family with the Infant Saint John, about 1710. Private collection. Public domain; lightly cleaned.',
 'prayers':'Sebastiano Ricci, Christ on the Mount of Olives, about 1730. Kunsthistorisches Museum, Vienna (inv. 9134). Public domain. Photograph: Yorck Project, via Wikimedia Commons.'}  # the one-line credit under the band
def art_credit(key):
    f, canto, url, w, h, alt = PAGE_ART[key]
    if key in PAINTED_ART:
        return PAINTED_CREDIT[key]
    return ('Gustave Doré, <cite>' + E(canto) + '</cite>, from the 1871 Berlin <cite>Göttliche Komödie</cite>. Public domain, via '
            '<a href="' + E(url) + '" target="_blank" rel="noopener">Wikimedia Commons</a>.')
def art_figure(key):
    """The engraving (or painting) and its credit, placed first inside the page's .page-head (styles.css, .page-head.has-art)."""
    f, canto, url, w, h, alt = PAGE_ART[key]
    if key in PAINTED_ART:
        if key in PAINTED_TALL:
            return ('<figure class="page-art painted tall"><img src="/assets/hero/' + f + '-757.webp" srcset="/assets/hero/' + f + '-640.webp 640w, /assets/hero/' + f
                    + '-757.webp 757w" sizes="(max-width: 900px) 100vw, 380px" width="' + str(w) + '" height="' + str(h) + '" fetchpriority="high" decoding="async" alt="' + E(alt) + '"></figure>'
                    '<p class="art-credit painted-credit">' + E(PAINTED_SHORT[key]) + ' <a href="/credits/#art-' + key + '">Image credits</a></p>')
        wide = key in PAINTED_WIDE
        sizes = PAINTED_SIZES.get(key) or ((640, 1000, 1400, 2000) if wide else (640, 1000, 1400))
        srcset = ', '.join('/assets/hero/' + f + '-' + str(n) + '.webp ' + str(n) + 'w' for n in sizes)
        mid = 1000 if 1000 in sizes else sizes[-1]
        return ('<figure class="page-art painted' + (' wide' if wide else '') + '"><img src="/assets/hero/' + f + '-' + str(mid) + '.webp" srcset="' + srcset
                + '" sizes="' + ('100vw' if wide else '(max-width: 900px) 100vw, 54vw') + '" width="' + str(w)
                + '" height="' + str(h) + '" fetchpriority="high" decoding="async" alt="' + E(alt) + '"></figure>'
                '<p class="art-credit painted-credit">' + E(PAINTED_SHORT[key]) + ' <a href="/credits/#art-' + key + '">Image credits</a></p>')
    return ('<figure class="page-art"><img src="/assets/hero/' + f + '-640.webp" srcset="/assets/hero/' + f + '-360.webp 360w, '
            '/assets/hero/' + f + '-640.webp 640w" sizes="(max-width: 720px) 100vw, 460px" width="640" height="' + str(round(h * 640 / w))
            + '" decoding="async" alt="' + E(alt) + '"><figcaption class="art-credit"><a href="/credits/#art-' + key + '">Image credits</a></figcaption></figure>')
SEASON_PLATE = {'christmas': ('season-christmas-epiphany', 1141, 1200,
    'The Adoration of the Magi by Sebastiano Ricci: the three kings kneel before the Child in Mary\u2019s arms.',
    'The Epiphany, January 6',
    'Sebastiano Ricci, The Adoration of the Magi, about 1726. The Courtauld, London (P.1978.PG.342). Public domain.')}
def season_plate(sid):
    """A second painting inside a season page, under the dates (the Epiphany shares the Christmas page)."""
    f, w, h, alt, cap, credit = SEASON_PLATE[sid]
    return ('<figure class="season-plate"><img src="/assets/hero/' + f + '-1141.webp" srcset="/assets/hero/' + f + '-640.webp 640w, /assets/hero/' + f + '-1141.webp 1141w" '
            'sizes="(max-width: 1200px) 100vw, 1160px" width="' + str(w) + '" height="' + str(h) + '" loading="lazy" decoding="async" alt="' + E(alt) + '">'
            '<figcaption><b>' + E(cap) + '</b> ' + E(credit) + ' <a href="/credits/#art-' + sid + '-epiphany">Image credits</a></figcaption></figure>')
def author_art_all():
    """data/author-art.json: the authors whose page opens on a painting (every other author keeps the compact band)."""
    import json
    d = json.loads(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'author-art.json'), encoding='utf-8').read())
    return {k: v for k, v in d.items() if not k.startswith('_')}
def author_art_figure(aid, A=None):
    """The painting and its credit line for an author page; the same markup in the static page and in app.js (SITE_COPY.authorArt)."""
    A = A or author_art_all().get(aid)
    if not A:
        return ''
    f, sizes = A['file'], A['sizes']
    srcset = ', '.join('/assets/hero/' + f + '-' + str(n) + '.webp ' + str(n) + 'w' for n in sizes)
    mid = 1000 if 1000 in sizes else sizes[-1]
    return ('<figure class="page-art painted"><img src="/assets/hero/' + f + '-' + str(mid) + '.webp" srcset="' + srcset + '" sizes="(max-width: 900px) 100vw, 54vw" width="' + str(A['width'])
            + '" height="' + str(A['height']) + '" style="--op:' + A['crop'] + ';--opm:' + A['cropMobile'] + '" fetchpriority="high" decoding="async" alt="' + E(A['alt']) + '"></figure>'
            '<p class="art-credit painted-credit">' + E(A['credit']) + ' <a href="/credits/#' + A['creditId'] + '">Image credits</a></p>')
def with_art(key, html_):
    """Puts a section's painting (or a plain band, for PLAIN_BAND keys) into its first .page-head; the same rule as withPageArt() in app.js."""
    if key in PLAIN_BAND:
        return html_.replace('<div class="page-head">', '<div class="page-head has-art plain-band">', 1)
    if key not in PAGE_ART or '<div class="page-head">' not in html_:
        return html_
    return html_.replace('<div class="page-head">', '<div class="page-head has-art">' + art_figure(key), 1)
HERO_LINE='Take up and read: two thousand years of Catholic books, free to read here.'
def home_hero():
    # Painted look (December 22, 2026): an oxblood band, "Tolle Lege" at the left, and Piazzetta's Martyrdom of Saint James at the right,
    # the same picture at every size (above the title on a phone). One gold button, one text link. The h1 keeps the site name for
    # search engines and screen readers (visually hidden); the credit line sits under the button on a phone and under the painting on a wide screen.
    return ('<section class="home-hero"><div class="hero-inner"><div class="hero-text">'
     '<h1 class="hero-title">Tolle Lege<span class="sr-only"> · Bibliotheca Catholica</span></h1>'
     '<p class="hero-trans">'+E(HERO_LINE)+'</p>'
     '<div class="hero-cta"><a class="btn hero-btn" href="/library/">Enter the reading room</a><a class="hero-link" href="/reading/">Help me choose a book</a></div></div>'
     '<figure class="hero-orb">'+HERO_IMG+'</figure>'
     '<p class="hero-credit">'+HERO_CREDIT+'</p></div></section>')
def home_dates(d):
    """Our own copy writes a range as "354 to 430" (AGENTS.md rule 5); the data keeps its en-dash."""
    return E(d.replace('\u2013',' to '))
HOME_NOVENA_UNTIL='2026-12-24'
def home_novena():
    """December 10, 2026 (owner): the Manualist Press Christmas Novena is featured at the front of the home page for Advent, one
    quiet block under the hero. The words are the same as novena_card(); one link, to their page only. It hides itself after
    HOME_NOVENA_UNTIL (app.js, in the reader's own date); to take it down for good, delete this function and its use in home_paths()."""
    return ('<!-- season until='+HOME_NOVENA_UNTIL+' --><section class="home-novena" id="home-novena" data-until="'+HOME_NOVENA_UNTIL+'" data-show-until="'+HOME_NOVENA_UNTIL+'" aria-labelledby="home-novena-h"><p class="k">Advent</p>'
     '<h2 id="home-novena-h">A Christmas Novena for the last nine days of Advent</h2>'
     '<p>Manualist Press, a small Catholic publisher, transcribed this novena from the 1878 <cite>Raccolta</cite> (December 16 to 24) and offers free daily email reminders, '
     'so you can pray all nine days. The reminder signup is on their site, so your email goes to Manualist Press, not to us.</p>'
     '<p><a class="btn ghost" href="'+NOVENA_URL+'" rel="noopener">Visit the Christmas Novena at Manualist Press</a></p></section><!-- /season -->')
def home_paths(n,people=()):
    """people: [(id, name, dates, work id, work title)] with self-hosted portraits; the work is the book to start with."""
    gallery=''.join(home_person(*p) for p in people)
    return (home_novena()+HOME_TODAY
     +'<section class="home-people" aria-labelledby="home-people-h"><h2 id="home-people-h">Four saints to begin with</h2><ul class="people-gallery">'+gallery+'</ul>'
     '<p class="home-all">'+a('/authors/','All saints and authors')+'</p></section>'+GUIDES_LINE+HOME_QUOTE)
HOME_QUOTE='<p class="home-today home-quote"><span class="k">Seen a quotation?</span> '+a('/quote-finder/','Find it in our books')+'</p>'
def home_person(i,nm,d,w,t):
    return ('<li><span class="arch"><img src="/assets/home-portraits/'+E(i)+'.webp" width="600" height="840" loading="lazy" decoding="async" alt="Portrait of '+E(nm)+'"></span>'
            '<p class="nm"><a href="/author/'+E(i)+'/">'+E(nm)+'</a></p><p class="dt">'+home_dates(d)+'</p>'
            +('<p class="bk">Start with <a href="/work/'+E(w)+'/"><cite>'+E(t)+'</cite></a></p>' if w else '')+'</li>')
# The Today line (P0, November 29, 2026): this static line carries no date, so it is never stale in the HTML or for crawlers.
# With JavaScript, todayLine() in app.js puts in the reader's own date and that day's celebration from data/study/calendar.json
# (2026 and 2027), linked to its saints-calendar page; outside those years it names the season.
HOME_TODAY=('<p class="home-today" id="home-today"><span class="k">Today</span> '
     '<a href="/prayers/">Today’s readings, prayers, and saints</a></p>')
# The /saints/ Today line (Pray audit, November 30, 2026): the same dateless pattern; scripts/saints.js has its twin
# (SAINTS_TODAY) and app.js BCTodayLine() fills in the reader's date and that day's celebration.
SAINTS_TODAY=('<p class="home-today" id="saints-today"><span class="k">Today</span> '
     '<a href="/saints/calendar/">Today in the saints calendar</a> · <a href="/prayers/">Today’s readings and prayers</a></p>')

def acta_source():
    return ('<section class="panel"><h2>Read the Bollandist sources</h2><p>'
     '<a href="https://actasanctorum.org/index-saints.html" target="_blank" rel="noopener">Acta Sanctorum: index of saints</a>'
     ' offers Wilson Pruitt’s AI-assisted English translation alongside source references. The publisher reports coverage of the published series through November 10, not a complete modern liturgical calendar. '
     'Historical feast dates and hagiographic narratives need their own context.</p><p>'
     '<a href="https://actasanctorum.org/about.html" target="_blank" rel="noopener">Translation method and known defects</a> · '
     '<a href="https://actasanctorum.org/rights.html" target="_blank" rel="noopener">Translation license: CC BY-NC 4.0</a>'
     '</p><p class="small muted">Read at source. This modern translation is separate from the public-domain editions on this shelf; its fidelity has not been independently reviewed here.</p></section>')
def about_page(n):
    return ('<div class="page-head"><div class="eyebrow">De bibliotheca</div><h1>About the library</h1>'
     '<p class="lede">A free Catholic library of libraries: a selected reading room and a curated resource index, with links to original Church sources and digital libraries. Coverage is selective, not exhaustive.</p></div>'
     '<section class="panel policy"><h2>What is here</h2>'
     '<p>The library has three parts. The '+a('/library/','reading room')+' holds '+str(n['hosted'])+' hosted editions of '+str(n['hosted_works'])+' classic works, which you can read on this site. '
     'They are drawn from a catalog of '+str(n['works'])+' work records and '+str(n['editions'])+' editions, published as '+a('/data/','open data')+'. '
     'The '+a('/authors/','author pages')+' ('+str(n['authors'])+' authors), the '+a('/saints/','saints guide')+' ('+str(n['saints'])+' saints), the '+a('/editions/','edition guides')+', and the '+a('/reading/','reading lists')+' are our own curated shelves. '
     'The section pages, such as '+a('/scripture/','Scripture')+', '+a('/magisterium/','Church Documents')+', and '+a('/resources/','Resources')+', point to the Church’s own documents and the few outside places we recommend.</p>'
     '<p>Two research guides show how to check an AI answer against the sources themselves: '+GUIDE_LINKS+'.</p>'
     '<h2>Where the texts come from</h2>'
     '<p>Every hosted text is an edition from a named source, usually Project Gutenberg, with its basis for hosting recorded. We keep the original file, a snapshot of its catalog record, and its SHA-256 checksum, so anyone can check that the text has not been changed, and each reader page shows the source edition, its translator where known, and its license notice. '
     +rule_copy()+' The rule applies to the text, not always to the printing that was transcribed: a file can come from a later reprint of an earlier text, for example a 1952 reprint of a 1920 book. For some hosted editions our records do not yet note the year of the specific translation; we are adding that evidence. Works without a recorded basis are linked at their publishers or libraries, never copied.</p>'
     '<p>How a hosted book is made, and how our editions differ from one another, is shown with a real page on '+a('/guides/how-we-make-our-editions/','How we make our editions')+'.</p>'
     '<h2>Dates, files, and sections</h2>'
     '<p>Dates for a work, its translation, and a digital release are distinct, and source editions retain their own notices and credits. '
     'Ebook files and library-copy searches are served by the original libraries; their formatting and editorial details may differ from the online text, and holdings, borrowing, and digital availability depend on the library and edition. '
     'In the reader, sections divide a source into manageable reading lengths; they are navigation aids, not editorial chapters or scholarly paragraph numbers.</p>'
     '<h2>Licensing &amp; credits</h2>'
     '<p>The site’s code is under the GNU Affero General Public License (AGPL), the '+a('/data/','open data')+' is dedicated to the public domain under CC0, and the writing on these pages is under CC BY 4.0. Hosted texts carry no license from us: they are public domain in the United States, and each keeps its source’s notice. Author excerpts from Wikipedia are shortened and shared under CC BY-SA 4.0, and each excerpt, portrait, and hosted book is credited in full on '+a('/credits/','Sources and credits')+'. The details are in our <a href="'+LICENSING_URL+'">licensing note</a>, a summary rather than legal advice.</p>'
     '<h2>Our name</h2>'
     '<p>Bibliotheca Catholica (bibliothecacatholica.com) is an independent project. It is not affiliated with IntraText’s “Bibliotheca Catholica” collection (intratext.com) or with Minha Biblioteca Católica (bibliotecacatolica.com.br), and it does not speak for them.</p>'
     '<h2>Rights badges</h2>'
     '<p>Every edition carries one of five '+a('/rights/','rights badges')+': public domain (US), open license, permission granted, link only, or unknown, with its evidence and the date it was checked. Download and reader buttons appear only for the first three. '
     'A rights holder who wants a text or link removed can follow the '+a('/takedown/','takedown process')+'.</p>'
     '<h2>Editorial policy</h2>'
     '<p>Bibliotheca Catholica intends to be faithful to the Magisterium of the Catholic Church. Listing a book is not endorsement. The '+a('/policy/','Fidelity & Editorial Policy')+' explains this and includes the privacy notice.</p>'
     '<h2>Goals</h2>'
     '<p>To make the Catholic tradition easy to find and pleasant to read: clean editions, honest sources, careful rights checks, and links that lead back to the libraries that did the work. The catalog is also published as '+a('/data/','open data')+' for anyone to reuse.</p>'
     '<h2>Help the library</h2>'
     '<p>The library is independent and has no ads. You can '+a('/support/','support the library')+', suggest a correction, or offer commentary from the Support page. To follow the project, see '+'<a href="https://x.com/BiblioCatholica" target="_blank" rel="noopener">X</a>'+' and the '+'<a href="https://bibliothecacatholica.substack.com/subscribe" target="_blank" rel="noopener">Newsletter</a>'+' on Substack.</p></section>')

# --- Newsletter sign-up (owner-approved preview 2026-11-09). The Substack embed is third-party content, so it is
# used only on the home page and /reading/advent-2026/ (lazy-loaded, responsive, titled); every other page has the
# plain sign-up link in the footer (index.html). The pitch line (NEWSLETTER_LINE) appears once per page, in the footer. No analytics attributes: outbound_click classifies substack.com.
SUBSTACK='https://bibliothecacatholica.substack.com/'
SUBSCRIBE=SUBSTACK+'subscribe'
NEWSLETTER_LINE='Advent with the Fathers: a short reading from the Church Fathers each day, Nov 29 to Dec 24. Free.'
NOVENA_URL='https://manualistpress.com/novenas/novena-christmas/'
def novena_card():
    """December 10, 2026: an outside link to Manualist Press's Christmas Novena on the Advent 2026 plan (plan in the owner's
    uploads, 'Implementation plan: sharing Manualist Press's Christmas Novena'). We link out; we do not host or copy their page.
    Name them, say where the text comes from in their words, say the email reminders and the signup are theirs, and link only
    this page (no UTM tags, no Amazon, Etsy, or Ko-fi). The owner decides whether it comes down after December 24."""
    return ('<!-- season until='+HOME_NOVENA_UNTIL+' --><aside class="novena-card" data-show-until="'+HOME_NOVENA_UNTIL+'" aria-labelledby="novena-h"><h2 id="novena-h">A Christmas Novena for the last nine days of Advent</h2>'
     '<p>Manualist Press, a small Catholic publisher, transcribed this novena from the 1878 <cite>Raccolta</cite> (December 16 to 24) and offers free daily email reminders, '
     'so you can pray all nine days. The reminder signup is on their site, so your email goes to Manualist Press, not to us.</p>'
     '<p><a class="btn ghost" href="'+NOVENA_URL+'" rel="noopener">Visit the Christmas Novena at Manualist Press</a></p></aside><!-- /season -->')
def newsletter_box():
    """The Substack embed, now only on the Advent reading plan (static page and scripts/plans.js)."""
    return ('<section class="newsletter-box" aria-label="Newsletter sign-up"><div class="eyebrow">The newsletter</div>'
     '<h2>Bibliotheca Catholica by email</h2>'
     '<iframe class="nl-embed" src="'+SUBSTACK+'embed" title="Sign up for the Bibliotheca Catholica newsletter on Substack" width="480" height="320" loading="lazy" style="border:1px solid #EEE; background:white;" frameborder="0" scrolling="no"></iframe>'
     '<p class="small nl-fine">The sign-up form is provided by Substack under its own <a href="https://substack.com/privacy" target="_blank" rel="noopener">privacy policy</a>.</p></section>')

# --- /disclosure/ (owner-approved preview 2026-11-09): the affiliate relationships, in plain words.
DISCLOSURE_TITLE='Affiliate disclosure'
DISCLOSURE_DESC='How Bibliotheca Catholica uses affiliate links to Bookshop.org, TAN Books, and Magisterium AI, and why free reading here always comes first.'
def friends_card(r):
    """Friends of the library: one warm, wide card near the top of /resources/ (December 24, 2026). Words and a link only: we use no picture of the channel's and embed nothing."""
    return ('<section class="friends" aria-labelledby="friends-h"><div class="eyebrow">Friends of the library</div><h2 id="friends-h">'+E(r['name'])+'</h2>'
            '<p>'+E(r['desc'])+'</p><p><a class="btn" href="'+E(r['url'])+'" target="_blank" rel="noopener">Watch on YouTube</a></p></section>')
def references_saints_credit():
    """Plain credit on /references/ for saints-calendar research (owner option A, 2026-11-21). No affiliate URL."""
    return ('<p class="small muted">Saints calendar: Magisterium AI was used to help find gaps in the list. '
            'Dates and facts were then checked against the General Roman Calendar, the Catholic Encyclopedia (1913), and Butler. '
            'Bibliotheca Catholica is independent and is not endorsed by Magisterium AI.</p>')
def disclosure_page(ftc):
    return ('<div class="page-head"><div class="eyebrow">Support the library</div><h1>'+DISCLOSURE_TITLE+'</h1>'
     '<p class="lede">'+E(ftc)+'</p></div>'
     '<section class="panel policy">'
     '<h2>Reading here is always free</h2>'
     '<p>The '+a('/library/','reading room')+' comes first. Every hosted text is free to read on this site, and book pages always list the free reading editions before any place to buy a print copy. Purchase links appear in a separate, clearly labeled section, “Buy in print,” with this disclosure beside them.</p>'
     '<h2>Bookshop.org</h2>'
     '<p>Bibliotheca Catholica is a Bookshop.org affiliate. Links to Bookshop.org on book pages, '+a('/editions/','edition guides')+', and the '+a('/support/','Support page')+' carry our affiliate ID. When you buy through them, Bookshop.org pays us a small commission at no extra cost to you, and part of each sale supports independent bookstores. We link a specific book only where our edition guide records its ISBN.</p>'
     '<h2>TAN Books</h2>'
     '<p>Bibliotheca Catholica is a TAN Books affiliate. The “Browse TAN Books” link on classic Catholic works and their authors’ pages is a referral link (it passes through lddy.no, TAN Books’ referral service, and opens tanbooks.com). If you buy from TAN Books after following it, we may earn a small commission at no extra cost to you. The link opens TAN’s store, not a particular book, and does not mean TAN publishes that title.</p>'
     '<h2>Magisterium AI</h2>'
     '<p>Bibliotheca Catholica is a participant in the Magisterium AI affiliate program. Links to Magisterium AI on this site, including “Ask Magisterium AI” buttons, use our referral address, '+E(study_partner.partner()[1])+', which opens Magisterium’s Pro page with our referral. Those links appear on these pages: '+study_partner.disclosure_pages_html(a)+'. Readers who subscribe to Magisterium AI through our links get 25% off their first invoice, so annual plans save the most (a monthly plan discounts only its first month). A referral counts for 60 days in the same browser. Bibliotheca Catholica earns a commission (currently 10%) on those subscriptions, at no extra cost to you. Magisterium AI does not endorse or control Bibliotheca Catholica. It is a subscription to their research tool, not a donation to the library. The referral does not appear on author pages, chapter or reading pages, or in the header or footer.</p>'
     '<p>Answers from Magisterium AI are AI-generated, should be checked against the sources they cite, and are not official Church teaching simply by appearing here. Free reading in this library always comes first. A short page on why we use the tool is at '+a('/about/magisterium-ai/','Why we use Magisterium AI')+'.</p>'
     '<h2>Other links</h2>'
     '<p>Links to other publishers, libraries, and bookstores, including the publisher searches in the edition guides, are ordinary links, and we earn nothing from them unless a program is added to this page. We do not use Amazon affiliate links.</p>'
     '<h2>How we choose</h2>'
     '<p>Commissions never decide what we recommend. Editions and translations are chosen on their merits, and a book with no affiliate link is listed just the same. Listing is not endorsement; see the '+a('/policy/','Fidelity & Editorial Policy')+'.</p>'
     '<h2>Privacy</h2>'
     '<p>Affiliate links are plain links. Our analytics record only that an outside link was clicked, with its domain and a general kind (such as bookshop or affiliate), as the '+a('/policy/','Privacy section')+' explains. Bookshop.org, TAN Books, and Magisterium AI handle your purchase under their own privacy policies.</p>'
     '<h2>Other ways to help</h2>'
     '<p>You can also '+a('/support/','support the library')+' directly, or get the free <a href="'+SUBSCRIBE+'" target="_blank" rel="noopener">newsletter</a> on Substack.</p>'
     '</section>')
