"""Site copy shared by the static build and the app (v17 SEO).

tools/build_static.py renders these into the pre-rendered home page (index.html, between the
static-home markers), into /about/, and into data/site-copy.js (window.SITE_COPY) so app.js shows the
same text on #/ and #/about.  Plain facts only: every count comes from the data files; no rankings,
reviews, or claims we cannot check.  Oxford commas; follow the money rules in AGENTS.md.
"""
import html
E=html.escape
from rights_rule import RULE_SENTENCE
import study_partner
# (path, label, one-line description) for the home page's "Sections of the library" list
SECTION_LINKS=[
 ('/library/','Reading Room: Discover & Read','classic texts to read here, with source editions and rights notes'),
 ('/authors/','Catholic Authors','biographies and works online, from the Apostolic Fathers to today'),
 ('/saints/','Saints & Hagiography','sourced feast days, the saints of legend, and the old lives of the saints'),
 ('/doctors/','Doctors of the Church','the saints honored for eminent teaching'),
 ('/timeline/','Timeline','saints and writers through the centuries'),
 ('/editions/','Editions & Translations','which translation of each classic to read or buy'),
 ('/reading/','Reading Lists','curated paths for beginners, apologetics, spiritual classics, and more'),
 ('/reading/advent-2026/','Advent with the Fathers','a daily reading plan for Advent 2026, November 29 to December 24'),
 ('/isidore/','The Isidore Index','e-books and PDFs in the St. Isidore library, each with a rights badge'),
 ('/scripture/','Sacred Scripture','Bibles, commentaries, and daily readings'),
 ('/magisterium/','Church Documents','catechisms, councils, encyclicals, and canon law'),
 ('/prayers/','Prayers & Devotions','the common prayers of the Church and the Rosary'),
 ('/references/','Reference Works','encyclopedias, dictionaries, liturgy, and chant'),
 ('/libraries/','Digital Libraries','the great Catholic archives and online libraries'),
 ('/media/','Podcasts & Media','podcasts, channels, radio, and news'),
 ('/rare/','Rare & Obscure','lesser-known books and manuscripts online'),
 ('/projects/','Projects','open Catholic software, data, and translations'),
 ('/substacks/','Catholic Substacks','writers and newsletters worth reading'),
 ('/data/','Open Data','the catalog as JSON and CSV, free to reuse'),
]
INFO_LINKS=[('/about/','About the library'),('/policy/','Fidelity & Editorial Policy'),('/rights/','Rights & Permissions'),('/takedown/','Takedown requests'),('/support/','Support the Library')]
LICENSING_URL='/licensing/'
def a(href,label):return '<a href="'+E(href)+'">'+E(label)+'</a>'
# Design part 2 (owner-approved brief, November 12, 2026): a calm home. One search (the header), a hero with one
# filled button and one text link, three plain links, a one-line Today (filled in by app.js), and two sentences about
# the library. Budget: at most 25 links before the footer.
# Design refresh (owner's pick, November 17, 2026: "Saints first", docs/research/design-directions-2026-11.md): the hero is a
# tinted band with the engraving beside the title, and the eight portraits are the main gallery, each with the book to
# begin with (HOME_BEGIN: a hosted work by that person). HOME_SHELF is the earlier Start here list, kept for the previews.
HOME_PEOPLE=['augustine-of-hippo','thomas-aquinas','catherine-of-siena','thomas-a-kempis','teresa-of-avila','john-henry-newman','therese-of-lisieux','g-k-chesterton']
HOME_SHELF=['confessions','imitation-of-christ','story-of-a-soul','apologia','orthodoxy']
HOME_BEGIN={'augustine-of-hippo':'confessions','thomas-aquinas':'summa-theologiae','catherine-of-siena':'catherine-letters','thomas-a-kempis':'imitation-of-christ',
            'teresa-of-avila':'life-of-teresa','john-henry-newman':'apologia','therese-of-lisieux':'story-of-a-soul','g-k-chesterton':'orthodoxy'}
HOME_LINKS=[('/authors/','Authors','Fathers, Doctors, theologians, poets, and novelists'),('/saints/','Saints','sourced feast days and the old lives of the saints'),('/libraries/','Libraries','the great Catholic archives and digital libraries')]
def home_about(n):
    """The descriptive block on the home page (static HTML and the app). n: dict of counts."""
    return ('<section class="home-about" aria-labelledby="home-about-h"><h2 id="home-about-h">About the library</h2>'
     '<p>Bibliotheca Catholica (bibliothecacatholica.com) is an independent, free reading room for the Catholic tradition, with '+str(n['hosted'])+' public-domain editions to read here and '+str(n['authors'])+' authors to explore. '
     'Every hosted text keeps its source, original notices, and rights evidence.</p><p>'+a('/about/','How the library works')+'</p></section>')
HERO_IMG=('<img class="hero-art" src="/assets/hero/dore-paradiso-31-640.webp" srcset="/assets/hero/dore-paradiso-31-360.webp 360w, /assets/hero/dore-paradiso-31-640.webp 640w" '
     'sizes="(max-width: 720px) 100vw, 520px" width="640" height="710" fetchpriority="high" decoding="async" '
     'alt="Engraving: Dante and Beatrice look up at the highest heaven, a vast rose of light ringed with angels.">')
HERO_CREDIT=('Gustave Doré, <cite>The Empyrean</cite> (Paradiso, Canto XXXI), from the 1892 Cassell <cite>Divine Comedy</cite>. Public domain, via '
     '<a href="https://commons.wikimedia.org/wiki/File:Paradiso_Canto_31.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>.')
# Section-header engravings (owner's pick of option A in PR #95, November 20, 2026): the home hero's Doré style carried
# into five section heads. Each plate is cropped from the 1871 Berlin Göttliche Komödie scan on Wikimedia Commons (public
# domain) and credited under its own band and on /credits/. Keys are the page keys used by both renderers.
_PDP = 'https://commons.wikimedia.org/wiki/File:'
PAGE_ART = {
 'library': ('dore-paradiso-14', 'Paradiso, Canto XIV', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148199950%29.jpg', 1206, 1509,
             'Engraving: Beatrice stands on a cloud above Dante as a host of spirits streams across the sky.'),
 'magisterium': ('dore-paradiso-18', 'Paradiso, Canto XVIII', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148200062%29.jpg', 1254, 1545,
             'Engraving: Dante and Beatrice stand on a cloud inside spiralling bands of winged spirits.'),
 'councils': ('dore-paradiso-03', 'Paradiso, Canto III', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148199779%29.jpg', 1220, 1524,
             'Engraving: Dante and Beatrice meet a gathering of robed spirits among the clouds.'),
 'saints': ('dore-paradiso-31-madonna', 'Paradiso, Canto XXXI', _PDP + 'Paradiso_Canto_31_-_Madonna_%28148200440%29.jpg', 1843, 2282,
             'Engraving: the Virgin enthroned in the highest heaven, ringed by countless angels, with saints below.'),
 'summa': ('dore-paradiso-12', 'Paradiso, Canto XII', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148199891%29.jpg', 1235, 1544,
             'Engraving: Dante and Beatrice stand on a cloud between two rings of shining spirits.'),
 # Extended to five more sections (November 21, 2026), no plate repeated
 'prayers': ('dore-paradiso-21', 'Paradiso, Canto XXI', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148200170%29.jpg', 805, 1010,
             'Engraving: Beatrice stands on a cloud beside Dante, with angels above them.'),
 'doctors': ('dore-paradiso-28', 'Paradiso, Canto XXVIII', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148200346%29.jpg', 811, 1009,
             'Engraving: Dante and Beatrice look up at vast concentric bands of angels.'),
 'rites': ('dore-paradiso-27', 'Paradiso, Canto XXVII', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148200320%29.jpg', 779, 981,
             'Engraving: rays of light fall through a host of angels gathered above the clouds.'),
 'timeline': ('dore-paradiso-19', 'Paradiso, Canto XIX', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148200104%29.jpg', 822, 1022,
             'Engraving: Dante and Beatrice watch a great flight of shining spirits gathering in the sky.'),
 'reading': ('dore-paradiso-16', 'Paradiso, Canto XVI', _PDP + 'Gottliche_Komodie._T._3%2C_Das_Paradies_1871_%28148200021%29.jpg', 816, 1017,
             'Engraving: a spirit in shining robes stands on a cloud above Dante and Beatrice.'),
}
def art_credit(key):
    f, canto, url, w, h, alt = PAGE_ART[key]
    return ('Gustave Doré, <cite>' + E(canto) + '</cite>, from the 1871 Berlin <cite>Göttliche Komödie</cite>. Public domain, via '
            '<a href="' + E(url) + '" target="_blank" rel="noopener">Wikimedia Commons</a>.')
def art_figure(key):
    """The engraving and its credit, placed first inside the page's .page-head (styles/home.css, .page-head.has-art)."""
    f, canto, url, w, h, alt = PAGE_ART[key]
    return ('<figure class="page-art"><img src="/assets/hero/' + f + '-640.webp" srcset="/assets/hero/' + f + '-360.webp 360w, '
            '/assets/hero/' + f + '-640.webp 640w" sizes="(max-width: 720px) 100vw, 460px" width="640" height="' + str(round(h * 640 / w))
            + '" decoding="async" alt="' + E(alt) + '"><figcaption class="art-credit"><a href="/credits/#art-' + key + '">Image credits</a></figcaption></figure>')
def with_art(key, html_):
    """Puts a section's engraving into its first .page-head; the same rule as withPageArt() in app.js."""
    if key not in PAGE_ART or '<div class="page-head">' not in html_:
        return html_
    return html_.replace('<div class="page-head">', '<div class="page-head has-art">' + art_figure(key), 1)
def home_hero():
    # Hero engraving: Gustave Doré's Empyrean, Paradiso Canto
    # XXXI, the top recommendation of PR #27, public domain with its source recorded in data/hero.json.
    return ('<section class="home-hero"><div class="home-band"><div class="hero-text"><h1 class="eyebrow hero-name">Bibliotheca Catholica</h1><p class="hero-title">Tolle Lege</p>'
     '<p class="hero-trans">Take up and read: two thousand years of Catholic books, free to read here.</p>'
     '<div class="hero-cta"><a class="btn" href="/library/">Enter the reading room</a><a class="hero-link" href="/reading/">Help me choose a book</a></div></div>'
     +HERO_IMG+'</div><p class="hero-credit">'+HERO_CREDIT+'</p></section>')
def home_paths(n,people=()):
    """people: [(id, name, dates, work id, work title)] with self-hosted portraits; the work is the book to begin with."""
    gallery=''.join('<li><span class="pt" style="--pt:112px" aria-hidden="true"><img src="/assets/portraits/'+E(i)+'.webp" width="112" height="112" loading="lazy" decoding="async" alt=""></span>'
                    '<p class="nm"><a href="/author/'+E(i)+'/">'+E(nm)+'</a></p><p class="dt">'+E(d)+'</p>'
                    +('<p class="bk">Begin with <a href="/work/'+E(w)+'/"><cite>'+E(t)+'</cite></a></p>' if w else '')+'</li>' for i,nm,d,w,t in people)
    links=''.join('<li>'+a(h,l)+' <span class="muted">'+E(d)+'</span></li>' for h,l,d in HOME_LINKS)
    return (HOME_TODAY
     +'<section class="home-people" aria-labelledby="home-people-h"><h2 id="home-people-h">Saints and authors</h2><ul class="people-gallery">'+gallery+'</ul></section>'
     '<nav class="home-links" aria-label="Explore"><ul class="rows">'+links+'</ul></nav>')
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
     '<a href="https://actasanctorum.org/index-saints.html" target="_blank" rel="noopener">Acta Sanctorum: index of saints ↗</a>'
     ' offers Wilson Pruitt’s AI-assisted English translation alongside source references. The publisher reports coverage of the published series through November 10, not a complete modern liturgical calendar. '
     'Historical feast dates and hagiographic narratives need their own context.</p><p>'
     '<a href="https://actasanctorum.org/about.html" target="_blank" rel="noopener">Translation method and known defects ↗</a> · '
     '<a href="https://actasanctorum.org/rights.html" target="_blank" rel="noopener">Translation license: CC BY-NC 4.0 ↗</a>'
     '</p><p class="small muted">Read at source. This modern translation is separate from the public-domain editions on this shelf; its fidelity has not been independently reviewed here.</p></section>')
def about_page(n):
    jump=''.join('<li><button type="button" class="lic-j" data-jump="'+i+'">'+E(l)+'</button></li>' for i,l in (
     ('ab-what','What is here'),('ab-sources','Sources'),('ab-dates','Dates & files'),('ab-licensing','Licensing'),
     ('ab-name','Our name'),('ab-rights','Rights badges'),('ab-policy','Editorial policy'),('ab-goals','Goals'),('ab-help','Help')))
    return ('<div class="page-head"><div class="eyebrow">De bibliotheca</div><h1>About the library</h1>'
     '<p class="lede">A free Catholic library of libraries: a selected reading room and a curated resource index, with links to original Church sources and digital libraries. Coverage is selective, not exhaustive.</p></div>'
     '<nav class="pr-jump" aria-label="On this page"><ul>'+jump+'</ul></nav>'
     '<section class="panel policy"><h2 id="ab-what" tabindex="-1">What is here</h2>'
     '<p>The library has four parts. The '+a('/library/','reading room')+' holds '+str(n['hosted'])+' classic texts you can read on this site. '
     'The '+a('/authors/','author pages')+' ('+str(n['authors'])+' authors), the '+a('/saints/','saints guide')+' ('+str(n['saints'])+' saints), the '+a('/editions/','edition guides')+', and the '+a('/reading/','reading lists')+' are our own curated shelves. '
     'The '+a('/isidore/','Isidore Index')+' catalogs '+format(n['books'],',')+' books in the St. Isidore e-book library (isidore.co). '
     'The section pages, such as '+a('/scripture/','Scripture')+', '+a('/magisterium/','Church Documents')+', and '+a('/libraries/','Digital Libraries')+', point to the Church’s own documents and the great Catholic digital libraries.</p>'
     '<h2 id="ab-sources" tabindex="-1">Where the texts come from</h2>'
     '<p>Every hosted text is an edition from a named source, usually Project Gutenberg, with its basis for hosting recorded. We keep the original file, a snapshot of its catalog record, and its SHA-256 checksum, so anyone can check that the text has not been changed, and each reader page shows the source edition, its translator where known, and its license notice. '
     +E(RULE_SENTENCE)+' The rule applies to the text, not always to the printing that was transcribed: a file can come from a later reprint of an earlier text, for example a 1952 reprint of a 1920 book. For some hosted editions our records do not yet note the year of the specific translation; we are adding that evidence. Works without a recorded basis are linked at their publishers or libraries, never copied.</p>'
     '<h2 id="ab-dates" tabindex="-1">Dates, files, and sections</h2>'
     '<p>Dates for a work, its translation, and a digital release are distinct, and source editions retain their own notices and credits. '
     'Ebook files, Isidore Index files, and library-copy searches are served by the original libraries; their formatting and editorial details may differ from the online text, and holdings, borrowing, and digital availability depend on the library and edition. '
     'In the reader, sections divide a source into manageable reading lengths; they are navigation aids, not editorial chapters or scholarly paragraph numbers.</p>'
     '<h2 id="ab-licensing" tabindex="-1">Licensing &amp; credits</h2>'
     '<p>The site’s code is under the MIT License, the '+a('/data/','open data')+' is dedicated to the public domain under CC0, and the writing on these pages is under CC BY 4.0. Hosted texts carry no license from us: they are public domain in the United States, and each keeps its source’s notice. Author excerpts from Wikipedia are shortened and shared under CC BY-SA 4.0, and each excerpt, portrait, and hosted book is credited in full on '+a('/credits/','Sources and credits')+'. The details are in our <a href="'+LICENSING_URL+'">licensing note</a>, a summary rather than legal advice.</p>'
     '<h2 id="ab-name" tabindex="-1">Our name</h2>'
     '<p>Bibliotheca Catholica (bibliothecacatholica.com) is an independent project. It is not affiliated with IntraText’s “Bibliotheca Catholica” collection (intratext.com) or with Minha Biblioteca Católica (bibliotecacatolica.com.br), and it does not speak for them.</p>'
     '<h2 id="ab-rights" tabindex="-1">Rights badges</h2>'
     '<p>Every record carries one of five '+a('/rights/','rights badges')+': public domain (US), open license, permission granted, link only, or unknown, with its evidence and the date it was checked. Download and reader buttons appear only for the first three. '
     'A rights holder who wants a text or link removed can follow the '+a('/takedown/','takedown process')+'.</p>'
     '<h2 id="ab-policy" tabindex="-1">Editorial policy</h2>'
     '<p>Bibliotheca Catholica intends to be faithful to the Magisterium of the Catholic Church. Listing a book is not endorsement: some records in the Isidore Index carry calm, factual context notes, and they are never featured. The '+a('/policy/','Fidelity & Editorial Policy')+' explains this and includes the privacy notice.</p>'
     '<h2 id="ab-goals" tabindex="-1">Goals</h2>'
     '<p>To make the Catholic tradition easy to find and pleasant to read: clean editions, honest sources, careful rights checks, and links that lead back to the libraries that did the work. The catalog is also published as '+a('/data/','open data')+' for anyone to reuse.</p>'
     '<h2 id="ab-help" tabindex="-1">Help the library</h2>'
     '<p>The library is independent and has no ads. You can '+a('/support/','support the library')+', suggest a correction, or offer commentary from the Support page. To follow the project, see '+'<a href="https://x.com/BiblioCatholica" target="_blank" rel="noopener">X</a>'+', '+'<a href="https://bsky.app/profile/bibliothecacatholica.com" target="_blank" rel="noopener">Bluesky</a>'+', and the '+'<a href="https://bibliothecacatholica.substack.com/subscribe" target="_blank" rel="noopener">Newsletter</a>'+' on Substack.</p></section>')

# --- Newsletter sign-up (owner-approved preview 2026-11-09). The Substack embed is third-party content, so it is
# used only on the home page and /reading/advent-2026/ (lazy-loaded, responsive, titled); every other page has the
# plain sign-up link in the footer (index.html). The pitch line (NEWSLETTER_LINE) appears once per page, in the footer. No analytics attributes: outbound_click classifies substack.com.
SUBSTACK='https://bibliothecacatholica.substack.com/'
SUBSCRIBE=SUBSTACK+'subscribe'
NEWSLETTER_LINE='Advent with the Fathers: a short reading from the Church Fathers each day, Nov 29 to Dec 24. Free.'
def home_newsletter():
    """Home page (owner design decision, November 19, 2026): a Subscribe button to Substack in a new tab, no embed.
    P2 (November 29, 2026): this is the home page's one newsletter call to action, worded for the season (HOME_NL_SEASON);
    the footer's pitch line is hidden on the home page by CSS (styles/home.css), so the two do not sit back to back.
    The footer line (NEWSLETTER_LINE) stays in the HTML once per page. Update both after December 24."""
    return ('<section class="newsletter-box nl-home" aria-label="Newsletter"><div class="eyebrow">The newsletter</div>'
     '<h2>'+E(HOME_NL_SEASON[0])+'</h2><p>'+E(HOME_NL_SEASON[1])+'</p>'
     '<p class="nl-home-act"><a class="btn ghost" href="'+SUBSCRIBE+'" target="_blank" rel="noopener">Subscribe ↗</a></p>'
     '<p class="small nl-fine">Free, on Substack. Signing up happens on Substack under its own <a href="https://substack.com/privacy" target="_blank" rel="noopener">privacy policy</a>.</p></section>')
HOME_NL_SEASON=('Advent with the Fathers, by email','A short reading from the Church Fathers each day of Advent, from November 29 to December 24, in the Bibliotheca Catholica newsletter.')
def newsletter_box():
    """The Substack embed, now only on the Advent reading plan (static page and scripts/plans.js)."""
    return ('<section class="newsletter-box" aria-label="Newsletter sign-up"><div class="eyebrow">The newsletter</div>'
     '<h2>Bibliotheca Catholica by email</h2>'
     '<iframe class="nl-embed" src="'+SUBSTACK+'embed" title="Sign up for the Bibliotheca Catholica newsletter on Substack" width="480" height="320" loading="lazy" style="border:1px solid #EEE; background:white;" frameborder="0" scrolling="no"></iframe>'
     '<p class="small nl-fine">The sign-up form is provided by Substack under its own <a href="https://substack.com/privacy" target="_blank" rel="noopener">privacy policy</a>.</p></section>')

# --- /disclosure/ (owner-approved preview 2026-11-09): the affiliate relationships, in plain words.
DISCLOSURE_TITLE='Affiliate disclosure'
DISCLOSURE_DESC='How Bibliotheca Catholica uses affiliate links to Bookshop.org, TAN Books, and Magisterium AI, and why free reading here always comes first.'
def references_saints_credit():
    """Plain credit on /references/ for saints-calendar research (owner option A, 2026-11-21). No affiliate URL."""
    return ('<p class="small muted">Saints calendar: Magisterium AI was used to help find gaps in the list. '
            'Dates and facts were then checked against the General Roman Calendar, the Catholic Encyclopedia (1913), and Butler. '
            'Bibliotheca Catholica is independent and is not endorsed by Magisterium AI.</p>')
def disclosure_page(ftc):
    jump=''.join('<li><button type="button" class="lic-j" data-jump="'+i+'">'+E(l)+'</button></li>' for i,l in (
     ('dc-free','Free first'),('dc-bookshop','Bookshop.org'),('dc-tan','TAN Books'),('dc-magisterium','Magisterium AI'),
     ('dc-other','Other links'),('dc-choose','How we choose'),('dc-privacy','Privacy'),('dc-help','Other ways to help')))
    return ('<div class="page-head"><div class="eyebrow">Support the library</div><h1>'+DISCLOSURE_TITLE+'</h1>'
     '<p class="lede">'+E(ftc)+'</p></div>'
     '<nav class="pr-jump" aria-label="On this page"><ul>'+jump+'</ul></nav>'
     '<section class="panel policy">'
     '<div class="pol-sec" id="dc-free"><h2>Reading here is always free</h2>'
     '<p>The '+a('/library/','reading room')+' comes first. Every hosted text is free to read on this site, and book pages always list the free reading editions before any place to buy a print copy. Purchase links appear in a separate, clearly labeled section, “Buy in print,” with this disclosure beside them.</p></div>'
     '<div class="pol-sec" id="dc-bookshop"><h2>Bookshop.org</h2>'
     '<p>Bibliotheca Catholica is a Bookshop.org affiliate. Links to Bookshop.org on book pages, '+a('/editions/','edition guides')+', and the '+a('/support/','Support page')+' carry our affiliate ID. When you buy through them, Bookshop.org pays us a small commission at no extra cost to you, and part of each sale supports independent bookstores. We link a specific book only where our edition guide records its ISBN.</p></div>'
     '<div class="pol-sec" id="dc-tan"><h2>TAN Books</h2>'
     '<p>Bibliotheca Catholica is a TAN Books affiliate. The “Browse TAN Books” link on classic Catholic works and their authors’ pages is a referral link (it passes through lddy.no, TAN Books’ referral service, and opens tanbooks.com). If you buy from TAN Books after following it, we may earn a small commission at no extra cost to you. The link opens TAN’s store, not a particular book, and does not mean TAN publishes that title.</p></div>'
     '<div class="pol-sec" id="dc-magisterium"><h2>Magisterium AI</h2>'
     '<p>Bibliotheca Catholica is a participant in the Magisterium AI affiliate program. Links to Magisterium AI on this site, including “Ask Magisterium AI” buttons, use our referral address, '+E(study_partner.partner()[1])+', which opens Magisterium’s Pro page with our referral. Those links appear on these pages: '+study_partner.disclosure_pages_html(a)+'. Readers who subscribe to Magisterium AI through our links currently receive 25% off, and Bibliotheca Catholica earns a commission (currently 10%) on those subscriptions, at no extra cost to you. Magisterium AI does not endorse or control Bibliotheca Catholica. It is a subscription to their research tool, not a donation to the library. The referral does not appear on author pages, chapter or reading pages, or in the header or footer.</p>'
     '<p>Answers from Magisterium AI are AI-generated, should be checked against the sources they cite, and are not official Church teaching simply by appearing here. Free reading in this library always comes first. A short page on why we use the tool is at '+a('/about/magisterium-ai/','Why we use Magisterium AI')+'.</p></div>'
     '<div class="pol-sec" id="dc-other"><h2>Other links</h2>'
     '<p>Links to other publishers, libraries, and bookstores, including the publisher searches in the edition guides, are ordinary links, and we earn nothing from them unless a program is added to this page. We do not use Amazon affiliate links.</p></div>'
     '<div class="pol-sec" id="dc-choose"><h2>How we choose</h2>'
     '<p>Commissions never decide what we recommend. Editions and translations are chosen on their merits, and a book with no affiliate link is listed just the same. Listing is not endorsement; see the '+a('/policy/','Fidelity & Editorial Policy')+'.</p></div>'
     '<div class="pol-sec" id="dc-privacy"><h2>Privacy</h2>'
     '<p>Affiliate links are plain links. Our analytics record only that an outside link was clicked, with its domain and a general kind (such as bookshop or affiliate), as the '+a('/policy/#privacy','Privacy section')+' explains. Bookshop.org, TAN Books, and Magisterium AI handle your purchase under their own privacy policies.</p></div>'
     '<div class="pol-sec" id="dc-help"><h2>Other ways to help</h2>'
     '<p>You can also '+a('/support/','support the library')+' directly, or get the free <a href="'+SUBSCRIBE+'" target="_blank" rel="noopener">newsletter</a> on Substack.</p></div>'
     '</section>')
