#!/usr/bin/env python3
"""Pre-render crawlable static entry pages for the hash-routed SPA (no build step needed to serve the site).

For every author, reading-room work, edition guide, reading list, and top-level section this writes
<route>/index.html: a copy of index.html with the route's own <title>, description, canonical URL,
Open Graph and Twitter tags, and real content HTML inside <main>, plus `window.BC_BOOT='<route>'` so
app.js boots straight into the same view.  It also writes sitemap.xml, robots.txt, and 404.html, then tools/build_drafts.py writes the unlisted /drafts/ pages (kept out of the sitemap)
(which forwards /author/x style paths that have no static page to /#/author/x).

Nothing listed in data/editorial-flags.json is
pre-rendered or put in the sitemap.  Run after data changes and commit the output:
    python3 tools/build_static.py
"""
import hashlib,html,json,re,shutil,sys,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];SITE='https://bibliothecacatholica.com/';E=html.escape
sys.path.insert(0,str(ROOT/'tools'));import classics_page,museum_editions,prayer_cards,forgotten_paintings,saint_prayers,site_copy,build_info,councils_page,credits_page,study_partner,seasonal_paths
from reader_formatting import reading_block, formatting_note, with_structure, with_auto_layout
from auto_layout import LABEL as AUTO_LABEL
import canon_anchors
import edition_versions
import council_intro
import council_subjects
from lang_codes import lang_attr
import edition_credit
import saints_wall
# --- v17 SEO: see docs/SEO.md ---------------------------------------------------------------------
NAME='Bibliotheca Catholica';OG_IMAGE=SITE+'assets/og-image.png'
# Profiles we can verify belong to the project: the GitHub organization (this repo) and
# X (@BiblioCatholica), whose profile links back to bibliothecacatholica.com (checked 2026-11-03).
SAME_AS=['https://github.com/BibliothecaCatholica','https://x.com/BiblioCatholica','https://bibliothecacatholica.substack.com']
HOME_TITLE='Bibliotheca Catholica · a free Catholic library'
HOME_DESC='A free Catholic library: our own editions of classic books to read and keep, the saints, prayers and Church teaching. Free, with no ads, open to everyone.'
DESC_MIN,DESC_MAX=120,160
def fit(parts,extra=(),hi=DESC_MAX,lo=150):
    """Join sentences into a meta description of at most `hi` characters: the core `parts` first, then
    optional `extra` sentences while they fit (aiming for 150-160). Over-long text is cut at a word."""
    d=' '.join(x.strip() for x in parts if x and x.strip())
    d=re.sub(r'\s+',' ',d)
    if len(d)>hi:d=d[:hi-1].rsplit(' ',1)[0].rstrip(' ,;:—–-')+'…'
    for x in extra:  # each item is a sentence or a tuple of variants, longest first
        if len(d)>=lo:break
        for v in ((x,) if isinstance(x,str) else x):
            if v and len(d)+1+len(v)<=hi:d=d+' '+v;break
    return d
def ld(obj):return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
def crumbs(*items):
    """BreadcrumbList JSON-LD from (name, path) pairs; the home page is always first."""
    L=[(NAME,'')]+list(items)
    return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':SITE+u} for i,(n,u) in enumerate(L)]}
def crumb_html(*items):
    L=[(NAME,'/')]+[(n,'/'+u) for n,u in items[:-1]]
    return '<nav class="crumbs small" aria-label="Breadcrumb">'+' › '.join('<a href="'+E(u)+'">'+E(n)+'</a>' for n,u in L)+' › <span aria-current="page">'+E(items[-1][0])+'</span></nav>'
def iso_year(y):return '%04d'%y if isinstance(y,int) and 0<y<10000 else None
ORDINAL=lambda n:str(n)+({1:'st',2:'nd',3:'rd'}.get(n%10 if n%100 not in(11,12,13) else 0,'th'))
def person_name(n):
    """Catalog names come as "Long, George, 1800-1879" or "St. John, Christopher (Christopher Marie), -1960": show "George Long" (mirror: personName() in scripts/library.js)."""
    n = re.split(r', (?=[0-9-])', str(n or ''))[0]
    n = re.sub(r'\s*\([^)]*\)', '', n)
    n = re.sub(r',\s*-?\d+\??\s*-?\s*\d*\??\s*$', '', n).strip()
    m = re.match(r'^([^,]+),\s*([^,]+)$', n)
    return m.group(2).strip() + ' ' + m.group(1).strip() if m else n


def oxford(xs):
    xs=list(xs)
    return xs[0] if len(xs)==1 else ' and '.join(xs) if len(xs)==2 else ', '.join(xs[:-1])+', and '+xs[-1]
# Short "how to use this page" paragraphs for index and list pages (shown under the page heading).
INTRO={
 'library':'This is the reading room of Bibliotheca Catholica. Each work below opens a page with its source editions, translators, and rights notes; works marked “Read here” can be read on this site, with contents, search, highlights, and notes saved in your browser.',
 'authors':'Browse Catholic authors in chronological order, from the Apostolic Fathers to contemporary writers. Each name opens an author page with dates, a short biography, the author’s works online, and any editions in the reading room. Use the search box at the top to find an author or a title quickly.',
 'doctors':'The Church has named these saints Doctors of the Church for the eminence of their teaching and the holiness of their lives.',
 'timeline':'Saints and Catholic writers by century.',
 'editions':'Each guide below answers one question: which edition or translation of a Catholic classic to read. Guides list the recommended translations, free editions, and print copies, with a short note on why each pick is recommended.',
 'reading':'Reading lists are curated paths through the library. Pick a list, start with its first book, and follow the links to edition guides and free texts.',
 'saints':'This guide lists every saint in the pilot collection, with feast days labelled by their source. Writers who are saints open their author pages; other saints have their own profiles with sources and the lives written about them.',
 'scripture':'Free Bibles, commentaries, and daily readings, each linking to the original site.',
 'magisterium':'The documents of the Church’s teaching office, from catechisms and councils to encyclicals and canon law, linked at vatican.va and other official sources.',
 'resources':'A short list of places we send you for what we do not keep here: the day’s readings, a parish near you, and the official texts of the Church.',
 'prayers':'The common prayers and devotions of the Church, the Rosary, the saint of the day, and prayers of the saints, all kept on this site.',
 'rare':'Lesser-known Catholic books, tracts, and manuscripts held in digital archives.',
 'related':'Writers outside the Catholic communion who are widely read alongside the Catholic tradition.',
 'data':'The open data behind Bibliotheca Catholica, dedicated to the public domain under CC0 for anyone to reuse. CC0 covers this data only, not the texts, Wikipedia excerpts, or portraits it points to.',
 'support':'Bibliotheca Catholica is free for everyone and has no ads. Support is a gift. Here is how you can help keep it that way.',
}
DESC_EXTRA=(('Part of Bibliotheca Catholica, a free Catholic library.','From Bibliotheca Catholica, a free Catholic library.','At Bibliotheca Catholica, a free Catholic library.','Free at Bibliotheca Catholica.','At Bibliotheca Catholica.'),)
def jsvar(path,var):
    s=(ROOT/path).read_text();p='window.%s='%var;return json.loads(s[s.index(p)+len(p):].rstrip().rstrip(';'))
SECTIONS={
 'library':('The reading room','Selected free reading editions of Catholic classics, with source editions, credits, and rights notes, readable here or downloadable.'),
 'related':('Related Christian writers','Christian writers outside the Catholic communion who are often read alongside the Catholic tradition, such as C. S. Lewis.'),
 'authors':('Catholic Authors','Hundreds of Catholic authors from the Apostolic Fathers to today, with dates, eras, short biographies, and links to their works online.'),
 'doctors':('Doctors of the Church','The Doctors of the Church, with their principal works and where to read them free online.'),
 'timeline':('Timeline of Saints & Writers','Saints and Catholic writers through the centuries, linked to their writings, biographies, reading editions, and sources.'),
 'scripture':('Sacred Scripture','Bibles in English, Latin, and the original languages; commentaries ancient and modern; daily readings.'),
 'magisterium':('Church Documents','The Church\u2019s teaching in her own words: four teachings, the councils, and the documents we host.'),
 'resources':('Resources','The few places we send you for what we do not keep: the day’s readings and the Hours, a parish near you, the official texts of the Church, and the great libraries we copy from.'),
 'prayers':('Prayers & Devotions','The common prayers of the Church, the Rosary, the saint of the day, and the prayers of the saints, kept on this site.'),
 'rare':('Rare & Obscure','Rare and lesser-known Catholic books and manuscripts that are freely available online.'),
 'data':('Open Data','The open data behind Bibliotheca Catholica: authors, resources, editions, and reading plans, free to reuse.'),
 'support':('Support the Library','How to support Bibliotheca Catholica, an independent, ad-free index of Catholic sources.'),
 'editions':('Editions & Translations','Read a free edition, compare translations, or choose a print copy of the Catholic classics, with EPUB options and recommended picks.'),
 'saints':('Saints & Hagiography','A sourced guide to 185 saints: feast days as Vatican News lists them, the writers in the library, saints of legend, and the old lives of the saints.'),
}
# --- Saints & Hagiography (v15): see docs/SAINTS.md ---------------------------------------------
MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December']
FLAGL={'tradition':'Tradition and legend','tradition-with-historical-core':'Historical core, later legend','angel':'Archangel'}
def s_date(md):m,d=md.split('-');return str(int(d))+' '+MONTHS[int(m)-1]
def s_thumb(s):  # design part 2: the self-hosted public-domain portrait of a writer-saint, an initial otherwise
    i=s.get('author_id') if s.get('tier')==1 else None
    if i and i in PORTRAIT_SET:return '<span class="pt" style="--pt:40px" aria-hidden="true"><img src="/assets/portraits/'+E(i)+'.webp" width="40" height="40" loading="lazy" decoding="async" alt=""></span>'
    return '<span class="pt" style="--pt:40px" aria-hidden="true"><span class="pt-i">'+E(re.sub(r'^(St\.|Pope|Bishop|Fr\.|Dr\.|Mother|Dom|Bl\.)\s+','',s['name'])[:1])+'</span></span>'  # as initial() in app.js
def s_sort(s):
    """Pray audit (2026-11-30): sort key of a saint's name, as sortKey() in scripts/saints.js: diacritics and punctuation
    dropped, then leading honorifics and "Mother" (so Mother Teresa of Calcutta files under T, matching her initial)."""
    import unicodedata
    k=''.join(c for c in unicodedata.normalize('NFKD',s['name']) if not unicodedata.combining(c)).lower()
    w=re.sub(r'[^a-z0-9]+',' ',re.sub(r"[’'`]",'',k)).split()
    while len(w)>1 and w[0] in('saint','st','sts','saints','blessed','bl','bd','pope','the','mother'):w=w[1:]
    return (' '.join(w),s['name'])
def s_flag(s):
    """The historicity flag's label, or '' when it repeats the status (Michael: Archangel), as flagLabel() in scripts/saints.js."""
    f=(s.get('historicity') or {}).get('flag')
    l=FLAGL.get(f,f) if f else ''
    return '' if l==s_status(s) else l
def s_status(s):return {'archangel':'Archangel','saint':'Saint','blessed':'Blessed','venerable':'Venerable'}.get(s['status']['value'],'Status not recorded')
def s_years(s):  # mirrors years() in scripts/saints.js
    if s.get('years_display'):return s['years_display']
    f=lambda y:str(-y)+' BC' if y<0 else str(y)
    b=(s.get('born') or {}).get('year') or None;d=(s.get('died') or {}).get('year') or None  # a year of 0 does not exist: unknown
    c='c. ' if d is not None and d<1000 else ''
    if b is not None and d is not None:return c+f(b)+'–'+f(d)
    if d is not None:return 'd. '+c+f(d)
    return 'b. '+f(b) if b is not None else ''
def s_vn(s):return ', '.join(s_date(v['date']) for v in s['feasts']['vatican_news'])
def s_facts(s):
    """One factual line built only from the spec's sourced fields (no prose copied from anywhere)."""
    t=s_status(s)+(' ('+s_years(s)+', '+s.get('years_source','Wikidata')+')' if s_years(s) else '')
    if s['status'].get('note'):t+='. '+s['status']['note'].rstrip('.')
    if s['feasts']['vatican_news']:t+='. Vatican News “Saint of the day”: '+s_vn(s)
    if s.get('historicity'):t+='. '+(s_flag(s)+': ' if s_flag(s) else '')+s['historicity']['note'].rstrip('.')
    return t+'.'
def s_years_plain(s):
    """The years as s_years() shows them, written for a sentence: a range reads "c. 291 to 304" (no dash in our copy)."""
    return s_years(s).replace('–',' to ')
def s_desc(s,works,about=()):
    """Meta description of a saint page, from the structured fields only (status, years, Vatican News feast dates, the tradition
    flag, and the hosted works the page links); no biography text, and nothing the page does not show."""
    st=s_status(s).lower()
    who=s['name']+(', '+st if st!='status not recorded' and st not in s['name'].lower() else '')
    yrs=s_years_plain(s)
    lead=who+(' ('+yrs+', '+s.get('years_source','Wikidata')+')' if yrs else '')+'.'
    parts=[lead]
    if s['feasts']['vatican_news']:
        ds=[s_date(v['date']) for v in s['feasts']['vatican_news']]
        parts.append('Feast '+('day' if len(ds)==1 else 'days')+' '+oxford(ds)+', as Vatican News lists '+('it' if len(ds)==1 else 'them')+'.')
    if s_flag(s):parts.append(s_flag(s)+'.')
    ex=[]
    if works:ex.append(('Read here: '+oxford(works[:2])+'.','Read here: '+works[0]+'.'))
    elif about:ex.append(('Books about this saint: '+oxford(about[:2])+'.','Book about this saint: '+about[0]+'.'))
    return fit(parts,tuple(ex)+(('Sources and links to read more.','Sources and links.'),)+DESC_EXTRA)
def saint_ld(s):
    """Person JSON-LD for a saint page. Dates only when the record has both years, after the Common Era, and the saint carries no
    tradition flag; sameAs is the recorded Wikidata item. An archangel is not a Person, so it gets none."""
    if s.get('kind')!='person':return None
    j={'@context':'https://schema.org','@type':'Person','name':s['name'],'url':SITE+'saints/'+s['id']+'/'}
    b,d=(s.get('born') or {}).get('year'),(s.get('died') or {}).get('year')
    if not s_flag(s) and iso_year(b) and iso_year(d):j['birthDate']=iso_year(b);j['deathDate']=iso_year(d)
    if s.get('wikidata'):j['sameAs']=[s['wikidata']]
    return j
def load_flags():
    p=ROOT/'data/editorial-flags.json'
    if not p.exists():return {'books':{},'hubAuthors':[]}
    return json.loads(p.read_text())
def ga_tag(tpl):
    m=re.search(r'<!-- Google tag \(gtag\.js\) -->.*?</script>\n<script>.*?</script>\n',tpl,flags=re.S)
    assert m and tpl.count('googletagmanager.com/gtag/js')==1,'index.html must carry exactly one Google tag right after <head>'
    return m.group(0)
HOME_RE=re.compile(r'<!-- static-home:start -->.*?<!-- static-home:end -->',re.S)
LD_RE=re.compile(r'<!-- jsonld:start -->.*?<!-- jsonld:end -->\n',re.S)
import hubio as _hubio
DETAIL_V=_hubio.split(_hubio.load())[0]['detailV']
DISCL_RE=re.compile(r'<p class="disclosure[^"]*">.*?</p>',re.S)
def one_disclosure(body):
    """Rule 7 (owner, November 14, 2026): the affiliate line appears once per page, beside the first affiliate links."""
    n=[0]
    def keep(m):
        n[0]+=1;return m.group(0) if n[0]==1 else ''
    return DISCL_RE.sub(keep,body)
def txt_download(e):return edition_credit.credited_path(e) if edition_credit.kind(e) else e['text']  # the credited copy (tools/assemble_dist.py) where the edition has a credit; the stored text is never edited
def epub_href(ep):return ep.get('url') or '/'+ep['path']  # R2 copy when recorded (tools/build_epub.py), else the file in downloads/epub/
EPUBS=json.loads((ROOT/'data/epubs.json').read_text())['epubs'] if (ROOT/'data/epubs.json').exists() else {}  # published EPUBs (tools/build_epub.py --publish)
from r2_links import R2Links  # noqa: E402  (Round 8, Job B3: links to verified R2 uploads only)
R2L=R2Links.load()
COVER_OG={}  # work id -> (edition id, alt text), filled in main() for hosted works with a rendered cover
ORG_LD={'@context':'https://schema.org','@type':'Organization','@id':SITE+'#organization','name':'Bibliotheca Catholica','url':SITE,'logo':SITE+'assets/og-image.png','sameAs':['https://github.com/BibliothecaCatholica','https://x.com/BiblioCatholica','https://bibliothecacatholica.substack.com']}
PLAIN_BAND_ROUTES={'about','editions','rights','credits','support','search','takedown','licensing','policy','disclosure','data'}  # utility pages open on the plain oxblood band (styles.css, a plain band); app.js PLAIN_BAND_KEYS is the browser twin
def page(tpl,route,title,desc,body,noindex=False,jsonld=()):
    if route.strip('/') in PLAIN_BAND_ROUTES or route.startswith('author/'):
        body=body.replace('<div class="page-head">','<div class="page-head has-art plain-band">',1)
    url=SITE+(route+'/' if route else '');t=E(title);d=E(desc)
    s=LD_RE.sub('',tpl)
    all_ld=[ORG_LD]+list(jsonld)
    s=s.replace('</head>','<!-- jsonld:start -->'+''.join(ld(x) for x in all_ld)+'<!-- jsonld:end -->\n</head>',1)
    s=s.replace('<meta charset="utf-8">','<meta charset="utf-8">\n<base href="/">',1)
    sub=lambda pat,rep,s:re.sub(pat,lambda m:rep,s,count=1,flags=re.S)
    s=sub(r'<title>.*?</title>','<title>'+t+'</title>',s)
    s=sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+d+'">',s)
    s=sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="'+url+'">',s)
    if noindex:  # a noindex page carries no canonical (December 21, 2026): the two signals would contradict each other
        s=s.replace('<meta name="robots" content="index,follow">','<meta name="robots" content="noindex,follow">',1)
        s=re.sub(r'<link rel="canonical" href="[^"]*">\n?','',s,count=1)
    cm=re.match(r'work/([a-z0-9-]+)(/|$)',route)
    if cm and cm.group(1) in COVER_OG:  # a hosted work's pages share its cover as the social image (design C, 2026-11-15)
        ed,alt=COVER_OG[cm.group(1)]
        s=sub(r'<meta property="og:image" content="[^"]*">','<meta property="og:image" content="'+SITE+'assets/covers/'+ed+'-og.jpg">',s)
        s=sub(r'<meta property="og:image:alt" content="[^"]*">','<meta property="og:image:alt" content="'+E(alt)+'">',s)
        s=re.sub(r'<meta name="twitter:image" content="[^"]*">','<meta name="twitter:image" content="'+SITE+'assets/covers/'+ed+'-og.jpg">',s,count=1)
    for prop,val in (('og:title',t),('og:description',d),('og:url',url)):
        s=sub(r'<meta property="%s" content="[^"]*">'%prop,'<meta property="%s" content="%s">'%(prop,val),s)
    for nm,val in (('twitter:title',t),('twitter:description',d)):
        s=sub(r'<meta name="%s" content="[^"]*">'%nm,'<meta name="%s" content="%s">'%(nm,val),s)
    if route:
        s=s.replace('<a class="skip" href="#main">','<a class="skip" href="/'+E(route.strip('/'))+'/#main">',1)
    body=site_copy.apply_season(one_disclosure(body))
    s=sub(r'<main id="main" tabindex="-1">.*?</main>','<main id="main" tabindex="-1"><div class="static-prerender">'+body+'</div></main>',s)
    s=re.sub(r'<script (?:defer )?src="data/data\.js(\?[^"]*)?"></script>',lambda m:'<script>window.BC_BOOT='+json.dumps(route)+'</script>\n'+m.group(0),s,count=1)
    assert 'window.BC_BOOT' in s,'data/data.js script tag not found in index.html'
    s=drop_book_data(s,route,body)
    if route.startswith('author/') or route=='timeline':  # Phase B item 5: these routes wait for the lazy author detail; fetch it with the core
        s=s.replace('</head>','<link rel="preload" as="script" href="/data/authors-detail.js?v='+DETAIL_V+'">\n</head>',1)
    return s
CC_BY_SA='https://creativecommons.org/licenses/by-sa/4.0/'
def a(href,label,ext=False):
    return '<a href="'+E(href)+'"'+(' target="_blank" rel="noopener"' if ext else '')+'>'+E(label)+'</a>'
def resource_li(r, ask=False):
    btn=(' '+study_partner.ask_button()) if ask and study_partner.is_vatican_url(r.get('url') or '') else ''
    return '<li>'+a(r['url'],r['name'],True)+btn+': '+E(r.get('desc',''))+'</li>'
def years(au):
    if au.get('dshow'):return ' ('+au['dshow']+')'  # the curated display, as dates() in app.js
    b,d=au.get('born'),au.get('died')
    f=lambda y:(str(-y)+' BC' if y<0 else str(y)) if isinstance(y,int) else ''
    return ' ('+f(b)+'–'+f(d)+')' if (b or d) else ''
def years_plain(au):
    """years() for a sentence: a range reads "(1819 to 1883)" (no dash in our copy); a curated display keeps its own words."""
    return re.sub(r'(?<=[0-9A-Za-z])\s*[–—-]\s*(?=[0-9])',' to ',years(au))
def _name_key(t):
    import unicodedata
    t=unicodedata.normalize('NFKD',t);t=''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+',' ',t.casefold()).strip()
def name_variant(au):
    """A second form of the name that the record carries: the title of the English Wikipedia article it links, when that differs
    from the page name beyond accents, punctuation, and a trailing disambiguator ("Antonin Sertillanges" for Antonin-Dalmace
    Sertillanges). None when the record holds no such form."""
    wk=next((l['url'] for l in au.get('links') or [] if (l.get('url') or '').startswith('https://en.wikipedia.org/wiki/')),None)
    if not wk:return None
    t=urllib.parse.unquote(wk.split('/wiki/')[1].split('#')[0].split('?')[0]).replace('_',' ').strip()
    t=re.sub(r'\s*\([^)]*\)$','',t)
    if not t or _name_key(t)==_name_key(au['name']):return None
    return t
TAGL={'saint':'saint','theologian':'theologian','philosopher':'philosopher','convert':'convert','bishop':'bishop','mystic':'mystic','monastic':'monastic','spiritual':'spiritual writer','father':'Church Father','historian':'historian','poet':'poet','apologist':'apologist','founder':'founder','cardinal':'cardinal','novelist':'novelist','preacher':'preacher','martyr':'martyr','pope':'pope','scripture':'Scripture scholar','liturgist':'liturgist','scholar':'scholar','journalist':'journalist','scientist':'scientist','catechist':'catechist','biographer':'biographer','hagiographer':'hagiographer','canonist':'canonist','statesman':'statesman','publisher':'publisher'}
def once_each(body):
    """Each outside link once on an author page: a later one-link list row whose link already appears higher is dropped, and a
    list left empty goes with its heading. Hosted "Read here" links are internal and never touched. Mirror: auDedupe() in app.js."""
    seen=set()
    def one(m):
        key=re.sub(r'^https?://(www\.)?','',m.group('url'),flags=re.I).rstrip('/#')
        if key not in seen:seen.add(key);return m.group(0)
        return '' if m.group('row') else m.group(0)
    body=re.sub(r'(?P<row><li>)?<a [^>]*?href="(?P<url>https?://[^"]+)"[^>]*>(?(row)[^<]*</a></li>)',one,body)
    return re.sub(r'<h2>[^<]*</h2><ul></ul>','',body)
def library_counts(n):
    """The one count line of the reading room, the same words as libraryCounts() in scripts/library.js."""
    return '%d works in the catalog, with %d editions to read on this site.'%(n['works'],n['hosted'])
def portrait_ids():  # design part 2: self-hosted public-domain list thumbnails (tools/fetch_portraits.py)
    p=ROOT/'data/portraits.json'
    return sorted(json.loads(p.read_text())['portraits']) if p.exists() else []
PORTRAIT_SET=set(portrait_ids())
# Search Console fix (December 20, 2026): Google's renderer keeps a script it has fetched under the same URL for weeks.
# data/library.js kept its hand token (?v=20261115-...) through a month of new works and the richer About, excerpt,
# and contents text, so Googlebot ran app.js on the November 15 catalog: newer work pages re-rendered as "Work not
# found" and older ones as their thin November text, and Google folded 23 of them onto other works' pages
# ("Duplicate, Google chose different canonical than user"). Every local script and stylesheet in the page template
# now gets ?v= from its own bytes, so a changed file always has a new URL. tests/test_content_tokens.py checks it.
ASSET_RE=re.compile(r'((?:src|href)=")(/?)((?:scripts|data|styles)/[A-Za-z0-9._/-]+\.(?:js|css)|app\.js|styles\.css)(?:\?v=[^"]*)?(")')
def content_tokens(s):
    def tok(m):
        f=ROOT/m.group(3)
        if not f.is_file():return m.group(0)
        return m.group(1)+m.group(2)+m.group(3)+'?v='+hashlib.sha256(f.read_bytes()).hexdigest()[:10]+m.group(4)
    return ASSET_RE.sub(tok,s)
# Lazy data files app.js loads through lazy(file,...): each gets ?v= from its own bytes via SITE_COPY.dataV (December 22, 2026).
# A hand token on data/guides.js let a cached older copy render four newer guides as "Not found". Keep in step with lazy() in app.js.
LAZY_DATA=['text-pages.js','epubs.js','authors-detail.js','authorx.js','doctors.js','guides.js','isidore-matches.js','library-desk.js','open.js','rare.js','rights-pages.js']
def lazy_data_tokens():
    return {f:hashlib.sha256((ROOT/'data'/f).read_bytes()).hexdigest()[:10] for f in LAZY_DATA}
BOOK_DATA_RE=re.compile(r'<script (?:defer )?src="data/(?:text-pages|epubs)\.js(?:\?[^"]*)?"></script>\n?')
def book_data_tags():
    return ''.join('<script defer src="data/%s?v=%s"></script>\n'%(f,hashlib.sha256((ROOT/'data'/f).read_bytes()).hexdigest()[:10]) for f in ('text-pages.js','epubs.js'))
def drop_book_data(s,route,body=''):
    """data/text-pages.js and data/epubs.js (1.2 MB) are only read by book pages, the reader, and the paragraph menu on chapter pages; every other page
    leaves them out, and scripts/library.js loads them when a book page or reader is opened from there (January 2, 2027). The home page file is also the
    shell every other page is cut from, so it carries none and the pages that need them put them back."""
    if route.startswith(('work/','read/','editions')) or 'id="reading-p-' in body:
        if 'data/text-pages.js' in s:return s
        return s.replace('<script defer src="scripts/library.js',book_data_tags()+'<script defer src="scripts/library.js',1) if '<script defer src="scripts/library.js' in s else s
    return BOOK_DATA_RE.sub('',s)
def write_home(tpl,counts,snapshot):
    """v17: the home page IS index.html.  Rewrite only its marked regions (the crawlable landing content
    inside <main> and the WebSite/Organization JSON-LD) and data/site-copy.js, so hand edits elsewhere in
    index.html survive.  Idempotent: CI reruns this and checks git diff."""
    hero=site_copy.home_hero()
    hubA={x['id']:x for x in json.loads((ROOT/'data/catholic-hub.json').read_text())['authors']};lib=json.loads((ROOT/'data/library.json').read_text());libw={w['id']:w for w in lib['works']};have=set(portrait_ids())
    # Saints first (design refresh, November 17, 2026): each portrait carries the book to begin with, a hosted work by that person.
    def begin(i):
        w=libw.get(site_copy.HOME_BEGIN.get(i,''))
        assert w and w.get('authorId')==i and any(e.get('text') for e in w['editions']),'HOME_BEGIN must name a hosted work by '+i
        return w['id'],w['title']
    def person(i):
        return (i,hubA[i]['name'],(hubA[i].get('dshow') or (str(hubA[i]['born'])+'–'+str(hubA[i]['died']) if hubA[i].get('born') and hubA[i].get('died') else '')))+begin(i)
    people=[person(i) for i in site_copy.HOME_PEOPLE if i in have and i in hubA]
    pool=[site_copy.home_person(*person(i)) for i in site_copy.HOME_POOL if i in have and i in hubA]  # app.js shows four of these by day
    paths=site_copy.home_paths(counts,people)
    home='<!-- static-home:start --><div class="static-prerender">'+hero+'<div class="home-body">'+paths+study_partner.ask_block('home')+'</div></div><!-- static-home:end -->'
    s=tpl
    assert '<!-- static-home:start -->' in s,'index.html <main> must contain the static-home markers'
    # The footer's newsletter slot comes from site_copy.footer_newsletter() (seasonal: Advent, then the Lent 2027 EPUB waitlist)
    s=re.sub(r'<!-- footer-newsletter:start -->.*?<!-- footer-newsletter:end -->',lambda m:'<!-- footer-newsletter:start -->'+site_copy.footer_newsletter(site_copy.SUBSCRIBE)+'<!-- footer-newsletter:end -->',s,count=1,flags=re.S)
    assert '<!-- footer-newsletter:start -->' in s,'index.html footer must contain the footer-newsletter markers'
    s=HOME_RE.sub(lambda m:home,s,count=1)
    s=re.sub(r'<title>.*?</title>',lambda m:'<title>'+E(HOME_TITLE)+'</title>',s,count=1,flags=re.S)
    s=re.sub(r'<meta name="description" content="[^"]*">',lambda m:'<meta name="description" content="'+E(HOME_DESC)+'">',s,count=1)
    for key,value in (('og:title',HOME_TITLE),('og:description',HOME_DESC),('twitter:title',HOME_TITLE),('twitter:description',HOME_DESC)):
        attr='property' if key.startswith('og:') else 'name'
        s=re.sub(r'<meta '+attr+'="'+key+'" content="[^"]*">',lambda m:'<meta '+attr+'="'+key+'" content="'+E(value)+'">',s,count=1)
    org={'@context':'https://schema.org','@type':'Organization','@id':SITE+'#organization','name':NAME,'url':SITE,'logo':OG_IMAGE,'sameAs':SAME_AS}
    web={'@context':'https://schema.org','@type':'WebSite','@id':SITE+'#website','name':NAME,'url':SITE,'description':HOME_DESC,'inLanguage':'en','publisher':{'@id':SITE+'#organization'}}
    s=LD_RE.sub('',s).replace('</head>','<!-- jsonld:start -->'+ld(web)+ld(org)+'<!-- jsonld:end -->\n</head>',1)
    js='window.SITE_COPY='+json.dumps({'homeTitle':HOME_TITLE,'homeDesc':HOME_DESC,'acta':site_copy.acta_source(),'hero':hero,'paths':paths,'homePool':pool,'about':site_copy.about_page(counts),'newsletter':site_copy.newsletter_box(),'novena':site_copy.novena_card(),'adventCloseout':site_copy.advent_closeout(),'guidesLine':site_copy.GUIDES_LINE,'disclosure':disclosure_html(),'classics':classics_page.head()+classics_page.shelf(),'studyPartner':study_partner.panel('magisterium'),'saintsCalAffiliate':study_partner.calendar_mention(),'referencesSaintsCredit':site_copy.references_saints_credit(),'supportTools':study_partner.support_note(),'studyAsks':study_partner.ask_blocks(),'bookAsks':study_partner.book_panels(),'contextualCtas':{'text_inline':study_partner.contextual_cta('text_inline',prompt_kind='author'),'reading_guide_box':study_partner.contextual_cta('reading_guide_box',prompt_kind='reading'),'search_helper':study_partner.contextual_cta('search_helper')},'whyMagisterium':study_partner.why_page(),'askButton':study_partner.ask_button(),'portraits':portrait_ids(),'quoteAuthors':sorted({i['author'] for i in json.loads((ROOT/'data/quote-checks.json').read_text(encoding='utf-8'))['items'] if i['author']}),'authorArt':{k:site_copy.author_art_figure(k) for k in site_copy.author_art_all()},'pageArt':dict({k:site_copy.art_figure(k) for k in site_copy.PAGE_ART},**{'plate-'+k:site_copy.season_plate(k) for k in site_copy.SEASON_PLATE},**{k:'' for k in site_copy.PLAIN_BAND}),'dataV':lazy_data_tokens()},ensure_ascii=False,separators=(',',':'))+';\n'
    (ROOT/'data/site-copy.js').write_text(js)
    s=re.sub(r'data/site-copy\.js\?v=[0-9a-f]*','data/site-copy.js?v='+hashlib.sha256(js.encode()).hexdigest()[:10],s)
    s=re.sub(r'data/text-pages\.js\?v=[0-9a-f]*','data/text-pages.js?v='+hashlib.sha256((ROOT/'data/text-pages.js').read_bytes()).hexdigest()[:10],s)  # deep-link gaps: content token
    s=re.sub(r'data/epubs\.js\?v=[0-9a-f]*','data/epubs.js?v='+hashlib.sha256((ROOT/'data/epubs.js').read_bytes()).hexdigest()[:10],s)  # published EPUBs: content token
    s=re.sub(r'data/print-editions\.js\?v=[0-9a-f]*','data/print-editions.js?v='+hashlib.sha256((ROOT/'data/print-editions.js').read_bytes()).hexdigest()[:10],s)  # affiliate preview: content token
    s=content_tokens(s)  # every local script and stylesheet: a token from its bytes (Search Console fix, December 20, 2026)
    s=drop_book_data(s,'')
    (ROOT/'index.html').write_text(build_info.stamp(site_copy.apply_season(s),snapshot))
# --- Affiliate links (owner-approved preview 2026-11-09): data/print-editions.json from tools/build_print_editions.py
def print_editions():return json.loads((ROOT/'data/print-editions.json').read_text())
def ftc_text():
    m=re.search(r"disclosure:\s*'([^']*)'",(ROOT/'data/affiliates.js').read_text());return re.sub(r'^Affiliate disclosure:\s*','',m.group(1))
def disclosure_html():return site_copy.disclosure_page(ftc_text())
# --- v20 dated reading plans: the static page lists every day; scripts/plans.js adds the today highlight and marks.
PLAN_DESC={'advent-2026':'Advent with the Fathers: 26 daily readings for Advent 2026, November 29 to December 24, from Augustine, Clement, Ignatius, Bede, Aquinas, Julian, and more.'}
WEEKDAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
def plan_date(iso,weekday=True):
    import datetime;d=datetime.date.fromisoformat(iso);return (WEEKDAYS[d.weekday()]+', ' if weekday else '')+MONTHS[d.month-1]+' '+str(d.day)
PLAN_SPAN=lambda P:plan_date(P['start'],False)+' to '+plan_date(P['end'],False)+', '+str(P['year'])
def plan_excerpt_html(x):
    """The day's excerpt as Substack has it (data/advent-2026.json): blank lines are paragraphs, single newlines are verse line breaks. Mirrors excerptHtml() in scripts/plans.js."""
    return ''.join('<p>'+'<br>'.join(E(l) for l in p.split('\n'))+'</p>' for p in x.split('\n\n'))
def plan_day_html(d):
    """Mirrors dayHtml() in scripts/plans.js, without the today highlight and the mark-as-read box."""
    au=a('/author/'+d['authorId']+'/',d['attrAuthor']) if d['authorId'] else E(d['attrAuthor'])
    return ('<li class="plan-day'+(' has-marker' if d['marker'] else '')+'" id="day-'+str(d['day'])+'" data-date="'+d['date']+'">'
      '<div class="pd-head"><span class="pd-num">Day '+str(d['day'])+'</span><time datetime="'+d['date']+'">'+E(plan_date(d['date']))+'</time><span class="pd-min">about '+str(d['minutes'])+' min</span></div>'
      +('<p class="pd-marker">'+E(d['marker'])+'</p>' if d['marker'] else '')+
      '<h2 class="pd-title">'+E(d['theme'])+'</h2>'
      '<blockquote class="pd-quote">'+plan_excerpt_html(d['excerpt'])+'</blockquote>'
      '<p class="pd-ref">'+au+', <cite>'+a('/work/'+d['work']+'/',d['attrWork'])+'</cite>'+E(d['attrRest'])+'</p>'
      '<p class="pd-note">'+E(d['reflection'])+'</p>'
      '<div class="pd-foot"><a class="btn" href="/'+E(d['href'])+'" data-rights="public_domain_us" title="'+E(d['yearEvidence'])+'">Read day '+str(d['day'])+'</a><span class="pd-print-link">bibliothecacatholica.com/'+E(d['href'])+'</span></div>'
      '</li>')
def plan_html(P):
    return (crumb_html(('The reading room','library/'),(P['t'],''))+'<div class="page-head plan-head"><div class="eyebrow">Reading plan · '+E(PLAN_SPAN(P))+'</div><h1>'+E(P['t'])+'</h1><p class="lede">'+E(P['intro'])+'</p></div>'
      '<ol class="plan-days">'+''.join(plan_day_html(d) for d in P['days'])+'</ol>'
      '<p class="small plan-foot">Every reading opens in the on-site reader at the start of the passage. The editions are public domain in the United States ('+a('/rights/','how rights are determined')+'). '+a('/reading/','All reading lists')+'.</p>'+(site_copy.advent_closeout()+site_copy.newsletter_box()+site_copy.novena_card() if P['id']=='advent-2026' else study_partner.contextual_cta('reading_guide_box',prompt_kind='reading',subject=P['t'])))
def list_item_title(i,gid,libw):
    """A reading-list entry's title: its edition guide, else its reading-room works (Phase A: the 14 entries
    that carry only `workIds` rendered as ": description"), else its own title and author. Never empty."""
    if i.get('e') in gid:return a('/editions/'+i['e']+'/',gid[i['e']]['t'])
    ws=[libw[x] for x in i.get('workIds') or [] if x in libw]
    if ws:return ', '.join(a('/work/'+w['id']+'/',w['title'])+' by '+E(w['author']) for w in ws)
    t=E(i.get('t','')+(' by '+i['a'] if i.get('a') else ''))
    assert t.strip(),'reading-list entry with no title, guide, or work: %r'%i
    return t
# --- Deep-link gaps (2026-11-09): chapter and story pages for hosted texts (tools/text_pages.py, data/text-pages.json) ---
# Notice rule 2 (owner, November 14, 2026; wording decision of the same day): the Project Gutenberg License's own
# sentence (clause 1.E.1), verbatim, never paraphrased, once per page at the end of the text in small type, with
# "Project Gutenberg License" linked to the full licence. tests/test_text_pages.py checks it against the licence
# text in data/texts/pg-130.txt. Same words as PG_LINE in scripts/library.js and tools/build_epub.py.
from notices import PG_LINE, SE_NOTICE, notice_for, record_label, source_kind  # noqa: E402
def edition_details(*rows):
    """Edition details (rules 2 and 10 of November 14, 2026): source and quality labels, collapsed. The licence notice is not repeated here (once per page)."""
    return '<details class="edition-details"><summary>Edition details</summary>'+''.join(r for r in rows if r)+'</details>'
def is_pg(e):return source_kind(e.get('source') or '')=='pg'
def text_notice(e):
    """The notice a hosted part page shows, chosen by the source host (gutenberg.org, standardebooks.org, ebible.org, papalencyclicals.net, gutenberg.net.au, or a generic fallback)."""
    return '<p class="small pg-notice">'+notice_for(e.get('source') or '')+'</p>'
def text_source(e):
    kind=source_kind(e.get('source') or '')
    rec=a(e['source'],record_label(e.get('source') or ''),True)+'. '+E(e['rights'])
    if kind=='pg':
        return rec+' The full Project Gutenberg license is kept in the hosted text and its download.'
    if kind=='se':
        return rec+' '+a('https://texts.bibliothecacatholica.com/provenance/'+e['id']+'.json','Provenance record and corrections',True)+'.'
    return rec+'.'
def text_split(path):
    return [p.strip() for p in re.split(r'\n\s*\n',(ROOT/path).read_text(encoding='utf-8').replace('\r','')) if p.strip()]
def part_label(d,x,low=False):
    # the noun goes before a numeral only: "Chapter IV", but "Discourse I" or "Introduction" stands as the book prints it
    t=(d['noun']+' '+x['num']) if re.fullmatch(r'[0-9]+|[IVXLC]+',x['num']) else x['num']
    return t[0].lower()+t[1:] if low else t
def part_number(num):
    """(style, value) for a part labelled with a numeral ("9", "IV"), else None (a preface, an index, an appendix)."""
    if re.fullmatch(r'[0-9]+',num):return 'arabic',int(num)
    if not re.fullmatch(r'[IVXLC]+',num):return None
    v=[{'I':1,'V':5,'X':10,'L':50,'C':100}[c] for c in num]
    return 'roman',sum(-n if i+1<len(v) and n<v[i+1] else n for i,n in enumerate(v))
def part_of(d,x):
    """" of M" after "<Noun> N": M is the last number in this part's run of like numerals (numbering that starts again,
    book by book, is a new run). Empty for front and back matter, and for a run with more than two numbers missing
    (a selection or a single volume: "of M" would not be true there)."""
    me=part_number(x['num'])
    if not me:return ''
    run=[];mine=False
    for y in d['items']:
        v=part_number(y['num'])
        if not v or v[0]!=me[0]:continue
        if run and v[1]<=run[-1]:
            if mine:break
            run=[]
        run.append(v[1]);mine=mine or y is x
    return ' of '+str(run[-1]) if len(run)>1 and run[-1]-len(run)<=2 else ''
TITLE_BUDGET=60  # characters, with the site name; a longer title is kept only when no shorter one is unique
def part_title(w,d,x,seen):
    """Page title (without the site name) of a chapter, book, or essay page. A part whose title only repeats its own number
    ("Book I" in the Confessions) reads "Confessions, Book I"; a named part reads "The Tower of Bebel (Utopia of Usurers, essay
    XXIII)". Shorter forms drop the edition tag in the work's name, then the label; the first one that fits the budget and has
    not been used wins, else the first unused one in full."""
    suffix=len(' · Bibliotheca Catholica');label=part_label(d,x);t=x['title'].strip();wt=w['title'];short=re.sub(r'\s*\([^)]*\)\s*$','',wt) or wt
    norm=lambda v:re.sub(r'\s+',' ',v).casefold().strip(' .')
    if norm(t)==norm(label):c=[wt+', '+label,short+', '+label,short+' '+label]
    elif re.search(r'(?<![a-z0-9])'+re.escape(norm(label))+r'(?![a-z0-9])',norm(t)):c=[t+' ('+wt+')',t+' ('+short+')']  # the heading already carries its number ("Chapter XIII: ...")
    else:c=[t+' ('+wt+', '+part_label(d,x,True)+')',t+' ('+short+', '+part_label(d,x,True)+')',t+' ('+short+')']
    room=TITLE_BUDGET-suffix
    cut=lambda v,n:v if len(v)<=n else v[:n-1].rsplit(' ',1)[0].rstrip(' ,;:.')+'…'
    if norm(t)!=norm(label):  # a long chapter heading: cut it, after the work's name, only when at least 20 characters of it stay
        if room-len(short)-2>=20:c.append(short+': '+cut(t,room-len(short)-2))
    c=list(dict.fromkeys(c))
    pick=next((v for v in c if len(v)+suffix<=TITLE_BUDGET and v not in seen),None) or next((v for v in c if v not in seen),c[0])
    seen.add(pick);return pick
def part_path(wid,d,x):return 'work/'+wid+'/'+d['kind']+'/'+x['slug']
def toc_label(num,title):
    """A contents line: the part's number, then its title, unless the title already says the number
    ("July 1. July 1", "1. Chapter 1", "Appendix. Appendix"). Mirror: tocLabel() in scripts/library.js."""
    n,t=num.strip().lower(),title.strip().lower()
    numeral=re.fullmatch(r'[0-9]+|[ivxlc]+',n)
    if t==n or (numeral and re.fullmatch(r'[a-z]+ '+re.escape(n),t)) or (not numeral and re.search(r'(?<![a-z0-9])'+re.escape(n)+r'(?![a-z0-9])',t)):return title
    return num+'. '+title

def parts_list(wid,d):
    """The contents list a work page shows (static work page; the app mirrors it from data/text-pages.js)."""
    # a work that prints several books, parts or volumes names each one above its chapters (2026-12-19, owner request)
    h=''
    # a chapter link carries its own printed number, so the list draws no marker of its own (no "1. 1.")
    ol='<ol class="text-parts'+(' tp-own' if d['kind']=='ch' else '')+'">'
    for k,x in enumerate(d['items']):
        if x.get('group'):h+=('</ol>' if k else '')+'<h3>'+E(x['group'])+'</h3>'+ol
        elif not k:h+=ol
        h+='<li>'+a('/'+part_path(wid,d,x)+'/',(toc_label(x['num'],x['title']) if d['kind']=='ch' else x['title']))+'</li>'
    return '<h2>'+E(d['nouns'])+'</h2>'+h+'</ol>'
def ra_note_html(ra,libw,listing):
    """The calm context note Research wrote for a related author (Sabatier), in the editorial-note box style, with onward reading."""
    if not ra.get('note'):return ''
    also=('<p>Read also: '+oxford([a('/work/'+x+'/',libw[x]['title'])+('' if libw[x]['author'].startswith('Anonymous') else ' by '+E(libw[x]['author'])) for x in ra['readAlso']])+'.</p>') if ra.get('readAlso') else ''
    return '<div class="ef-box"><div class="ef-h">Context note</div><p>'+E(ra['note'])+'</p>'+also+('<p class="small">Listing is not endorsement. See the '+a('/policy/','Fidelity & Editorial Policy')+'.</p>' if listing else '')+'</div>'
def related_authors(out,lib,ra_badge):
    """Deep-link gaps (2026-11-09): /author/<id>/ for writers outside the Catholic communion whose books are in the reading
    room (data/library.json `relatedAuthors`, from Research). Badge, sourced bio, the works here, and a calm context note
    in the editorial-note style where Research gave one. The app keeps these static pages as the view (staticOnly())."""
    libw={w['id']:w for w in lib['works']}
    for ra in lib.get('relatedAuthors',[]):
        yrs=' ('+str(ra['born'])+'–'+str(ra['died'])+')'
        mine=[libw[x] for x in ra['workIds']]
        li=''.join('<li>'+a('/work/'+w['id']+'/',w['title'])+(' · '+a('/#/read/'+w['id']+'/'+next(e['id'] for e in w['editions'] if e.get('text')),'Read here') if any(e.get('text') for e in w['editions']) else ' (full text at the source)')+'</li>' for w in mine)
        note=ra_note_html(ra,libw,False)
        other=''.join('<li>'+a(x['url'],x['title'],True)+(' ('+str(x['year'])+')' if x.get('year') else '')+'</li>' for x in ra.get('otherWorks',[]))
        body=(crumb_html(('Related Christian writers','related/'),(ra['name'],''))
          +'<div class="page-head"><div class="eyebrow">Related Christian writer</div><h1>'+E(ra['name']+yrs)+'</h1><p class="lede">'+E(ra['bio'])+'</p></div>'
          +'<p>'+ra_badge(ra)+'</p>'+note
          +'<p class="small">Bibliotheca Catholica lists some writers outside the Catholic communion whose books are read alongside the Catholic tradition. Listing is not endorsement; see the '+a('/policy/','Fidelity & Editorial Policy')+'.</p>'
          +'<h2>In our library</h2><ul>'+li+'</ul>'+(('<h2>Other works online</h2><ul>'+other+'</ul>') if other else '')
          +'<h2>More sources</h2><ul>'+''.join('<li>'+a(x['url'],x['label'],True)+'</li>' for x in ra['sources'])+'</ul>'
          +'<h2>At a glance</h2><p>'+E('Born '+str(ra['born'])+', died '+str(ra['died'])+'. '+ra['badge']+': '+ra['tradition']+'. Sources checked '+ra['checked']+'.')+'</p>'
          +study_partner.contextual_cta('text_inline',prompt_kind='author',subject=ra['name'])
          +'<p>'+a('/related/','Related Christian writers')+' · '+a('/library/','The reading room')+'</p>')
        n=len(mine)
        d=fit([ra['desc']])
        assert 120<=len(d)<=160,(ra['id'],len(d))
        person={'@context':'https://schema.org','@type':'Person','name':ra['name'],'url':SITE+'author/'+ra['id']+'/','birthDate':iso_year(ra['born']),'deathDate':iso_year(ra['died'])}
        out['author/'+ra['id']]=(ra['name']+' · Bibliotheca Catholica',d,body,[person,crumbs(('Related Christian writers','related/'),(ra['name'],'author/'+ra['id']+'/'))])
def series_html(w,lib,TPD):
    """Deep-link gaps: the books of a series in order (data/library.json `series`), mirrored by seriesList() in scripts/library.js."""
    libw={v['id']:v for v in lib['works']};h=''
    for S in lib.get('series',[]):
        if not any(i['workId']==w['id'] for i in S['items']):continue
        li=[]
        for i in S['items']:
            v=libw.get(i['workId']);t=E(i['title'])+' ('+str(i['year'])+')'
            if v and v['id']==w['id']:t='<b>'+t+'</b>, this book'
            elif v:t=a('/work/'+v['id']+'/',i['title'])+' ('+str(i['year'])+')'
            if v and v['id'] in TPD:t+=': read here, '+str(len(TPD[v['id']]['items']))+' '+E(TPD[v['id']]['nouns'].lower())+' on their own pages'
            elif v and any(e.get('text') for e in v['editions']):t+=': read here'
            if i.get('note'):t+='. '+E(i['note'])
            if i.get('contents'):t+=' Stories: '+E(oxford(i['contents']))+'.'
            if not v:t+=' '+a('https://search.worldcat.org/search?q='+urllib.parse.quote(i['title']+' '+w['author']),'WorldCat',True)+' · '+a('https://openlibrary.org/search?q='+urllib.parse.quote(i['title']+' '+w['author']),'Open Library',True)
            li.append('<li>'+t+'</li>')
        h+='<h2>'+E(S['title'])+'</h2><ol class="series-list">'+''.join(li)+'</ol>'
    return h
# Design refresh (owner's pick, November 17, 2026: "Margin contents" with the "Chapter strip" endings; docs/DESIGN.md
# "Reading pages"): the contents sit beside the opener at the start of each part and scroll away with it (folded on phones);
# each part ends with a Continue reading block (the next part's first sentence, quoted from the hosted text), and the last
# part ends with Finis and a colophon of facts already in the records. Display only: no character of the text changes.
def first_sentence(block,limit=220):
    t=re.sub(r'\s+',' ',block.replace('_','')).strip()
    m=re.match(r'(.+?[.!?][”’"\')]*)(?=\s|$)',t)
    t=m.group(1) if m and len(m.group(1))>=20 else t
    return t if len(t)<=limit else t[:limit].rsplit(' ',1)[0]+' …'
def opening_line(B,x):
    for i in range(x['start'],x['end']+1):
        if len(re.sub(r'[^A-Za-z]','',B[i]))>=40:return first_sentence(B[i])
    return ''
def long_date(iso):
    import datetime;d=datetime.date.fromisoformat(iso);return MONTHS[d.month-1]+' '+str(d.day)+', '+str(d.year)
def part_toc(wid,w,d,k):
    n=len(d['items']);x=d['items'][k]
    li=''.join('<li><a href="/'+part_path(wid,d,y)+'/"'+(' aria-current="page"' if j==k else '')+'>'+('<span class="ch-toc-n">'+(E(y['num']) if toc_label(y['num'],y['title'])!=y['title'] and not y['title'].lower().startswith(y['num'].lower()+' ') and not y['title'].lower().startswith('appendix '+y['num'].lower()) else '')+'</span>' if d['kind']=='ch' else '')+E(y['title'])+'</a></li>' for j,y in enumerate(d['items']))
    return ('<nav class="ch-toc" aria-label="'+E(d['nouns'])+' of '+E(w['title'])+'"><p class="ch-toc-bk">'+a('/work/'+wid+'/',w['title'])+'</p><p class="ch-toc-by">'+E(w['author'])+'</p>'
            '<details class="ch-toc-d" open><summary>Contents</summary><ol>'+li+'</ol></details>'
            '<script>if(matchMedia("(max-width: 860px)").matches)document.currentScript.previousElementSibling.open=false</script>'
            '<p class="ch-toc-pos">'+E(part_label(d,x))+(part_of(d,x) if d['kind']=='ch' else ' · '+str(k+1)+' of '+str(n))+'</p></nav>')
def colophon_html(w,e,pd):
    ep=EPUBS.get(e['id']);elbl=credits_page.display_label(e)
    rows=[('Work',E(w['title'])+', by '+E(w['author'])+(' ('+E(w['date'])+')' if w.get('date') else '')+'.'),
          ('Edition',E(elbl)+( ', released '+E(e['digitalRelease']) if e.get('digitalRelease') else '')+'. '+a(e['source'],'Source record',True)+'.'),
          ('Length',E(facts_words(pd['words'])+' · '+facts_time(pd['minutes']))+'.') if pd else None,
          ('Checked',E(long_date(e['checked']))+'.') if e.get('checked') else None,
          ('Text file',E(e['text'].split('/')[-1])+', SHA-256 <code class="sha">'+E(e['sha256'])+'</code>.') if e.get('sha256') else None,
          ('Other formats',(('<a download href="'+E(epub_href(ep))+'">EPUB</a> · ') if ep else '')+(('<a download href="'+E(ep['pdf']['url'])+'">PDF</a> · ') if ep and ep.get('pdf') else '')+a('/work/'+w['id']+'/','The work page')+'.'),
          ('Type','Set in EB Garamond and Cormorant Garamond.')]
    return ('<section class="end-colophon" aria-labelledby="colophon-h"><h2 id="colophon-h">Colophon</h2>'
            +''.join('<p><b>'+k+'.</b> '+v+'</p>' for k,v in (r for r in rows if r))+'</section>')
QUOTE_FINDER_V='20261229-qf4'  # bump when scripts/quote-finder.js changes
TEXT_SEARCH_V='20261217-ts2'  # bump when scripts/text-search.js changes
def cite_attrs(w,e,d,x):
    """Paragraph links and citations (scripts/cite.js): what a citation names, as the page credits it. Each paragraph
    keeps its stable anchor, id="reading-p-N" (N: the block number in the hosted TXT), which works without JavaScript."""
    tr=[person_name(c['name']) for c in e.get('contributors') or [] if re.search('translator',c.get('role',''),re.I)]
    lead=d['noun']+' '+x['num']  # mirror: partLabel() in scripts/cite.js
    part=(lead+', “'+x['title']+'”') if re.fullmatch(r'[0-9]+|[IVXLC]+',x['num']) and not x['title'].lower().startswith(lead.lower()) else x['title']
    attrs=[('work',w['id']),('edition-id',e['id']),('author',w['author']),('title',w['title']),('part',part),('edition',(credits_page.clean_credit(e.get('editionCredit')) or credits_page.display_label(e)).rstrip('.')+', '+'v'+edition_versions.line(edition_versions.info(e['id']))[1:].rstrip('.'))]+([('translators','|'.join(tr))] if tr else [])
    return ''.join(' data-cite-'+k+'="'+E(v)+'"' for k,v in attrs)
VERSE_P=re.compile(r'<p id="reading-p-(\d+)">(\d{1,3}) ([^\s<]*)')
def verse_run(html):
    """Calm reader (December 28, 2026): in a part whose paragraphs are almost all one numbered verse each, the leading number is
    wrapped in <span class="vn"> and the paragraph gets class reading-vs, so CSS runs the verses on as one paragraph. Display
    only: every character, id and order is kept (the same rule as verseNumbers() in scripts/reader.js)."""
    ps=re.findall(r'<p [^>]*>',html)
    plain=[m for m in ps if 'reading-chapter' not in m and 'reading-title' not in m and 'reading-heading' not in m]
    hit=VERSE_P.findall(html)
    if len(plain)<6 or len(hit)<len(plain)*0.8: return html
    seen=set()
    def one(m):
        v=m.group(2);vid='';
        if v not in seen:seen.add(v);vid=' id="v'+v+'"'  # a verse link (/work/<book>/ch/<chapter>/#v26) lands on its verse; the first of a number only
        return '<p id="reading-p-'+m.group(1)+'" class="reading-vs"><span class="vw"><span class="vn"'+vid+'>'+v+'</span> '+m.group(3)+'</span>'
    return VERSE_P.sub(one,html)
def page_check_text(e):
    """One plain line from a recorded page check (edition.pageCheck: pages read in full, words in them, slips found).
    Only where a real check is recorded; the read score is never used. Mirror: pageCheckLine() in scripts/library.js."""
    c=e.get('pageCheck')
    if not c or not c.get('words'):return ''
    pct=round((1-c['slips']/c['words'])*100,2)
    return ('Page check: '+str(c['pages'])+' pages read in full against the scan, '+str(c['slips'])+(' slip' if c['slips']==1 else ' slips')
            +' in '+format(c['words'],',')+' words ('+format(pct,'.2f')+'% right). Not a full proofread.')
def page_check_html(e):
    t=page_check_text(e)
    return '<br><span class="ed-check small">'+E(t)+'</span>' if t else ''

def part_pages(out,lib,by_html,author_ld):
    TPD=json.loads((ROOT/'data/text-pages.json').read_text())['works'];libw={w['id']:w for w in lib['works']};TITLES_SEEN=set()
    for wid,d in TPD.items():
        w=libw[wid];e=with_auto_layout(with_structure(next(x for x in w['editions'] if x['id']==d['edition'])));B=text_split(e['text']);n=len(d['items'])
        for k,x in enumerate(d['items']):
            route=part_path(wid,d,x);prev=d['items'][k-1] if k else None;nxt=d['items'][k+1] if k+1<n else None
            nav=('<nav class="reader-pagination" aria-label="'+E(d['nouns'])+'">'+(a('/'+part_path(wid,d,prev)+'/',''+prev['title']).replace('<a ','<a class="btn ghost" rel="prev" ',1) if prev else '')
                 +'<span>'+E(part_label(d,x))+(part_of(d,x) if d['kind']=='ch' else ' · '+str(k+1)+' of '+str(n))+'</span>'+(a('/'+part_path(wid,d,nxt)+'/',nxt['title']+'').replace('<a ','<a class="btn" rel="next" ',1) if nxt else '')+'</nav>')
            reader='/#/read/'+wid+'/'+e['id']+'/'+str(x['section'])+'/'+str(x['heading'])
            pd=d.get('partD')
            if pd:  # Part D chapter opener (Orthodoxy pilot): it replaces the page head and buttons above the text
                numeral=bool(re.fullmatch(r'[0-9]+|[IVXLC]+',x['num']))  # a frame story's label ("Opening frame story") is not a numeral
                # a chapter with no title of its own ("Chapter 1") is said once: the heading, not label and numeral as well
                said=numeral and x['title'].strip().lower()==(d['noun']+' '+x['num']).lower()
                head_html=('<header class="ch-opener">'+('' if said else '<p class="ch-label">'+E(d['noun'] if numeral else x['num'])+'</p>'+('<p class="ch-num">'+E(x['num'])+'</p>' if numeral else ''))+'<h1>'+E(x['title'])+'</h1>'
                           +'<p class="ch-orn" aria-hidden="true">❦</p></header>')
            else:
                head_html=(''+'<div class="page-head has-art plain-band"><div class="eyebrow">'+E(w['title'])+' · '+E(part_label(d,x))+'</div><h1>'+E(x['title'])+'</h1>'
                       +'<p class="lede">'+by_html(w)+', <cite>'+a('/work/'+wid+'/',w['title'])+'</cite>, '+E(part_label(d,x,True))+(part_of(d,x) if x['num'][:1].isdigit() or d['kind']=='ch' else '')+'. About '+str(max(1,round(x['words']/200)))+' min.</p></div>'
                       +'<p class="dl-row"><a class="btn" href="'+E(reader)+'">Read in the reading room</a> '+a('/work/'+wid+'/','Work page and editions')+'</p>')
            cont=''
            if nxt:
                line=opening_line(B,nxt)
                cont=('<a class="ch-next" rel="next" href="/'+part_path(wid,d,nxt)+'/"><span class="ch-next-k">Continue reading</span>'
                      '<span class="ch-next-t">Next: '+E(toc_label(nxt['num'],nxt['title']))+'</span>'+('<span class="ch-next-f">'+E(line)+'</span>' if line else '')+'</a>')
            canons=canon_anchors.canon_anchors(B,x['start'],x['end'])
            # calm reader (December 28, 2026): the same slim oxblood bar the reading room has, above the text
            bar=('<div class="ch-bar" role="navigation" aria-label="This '+E(d['noun'].lower() if d.get('noun') else 'section')+'">'+a('/work/'+wid+'/','\u2039').replace('<a ','<a class="ch-bar-back" aria-label="About '+E(w['title'])+'" ',1)
                 +'<span class="ch-bar-t">'+E(w['title'])+' <i>\u00b7 '+E(part_label(d,x))+'</i></span>'
                 +(a('/'+part_path(wid,d,prev)+'/','Previous').replace('<a ','<a class="ch-bar-a" rel="prev" ',1) if prev else '')
                 +(a('/'+part_path(wid,d,nxt)+'/','Next').replace('<a ','<a class="ch-bar-a" rel="next" ',1) if nxt else '')
                 +'<a class="ch-bar-a ch-bar-read" href="'+E(reader)+'">Reading room</a></div>')
            body=(bar+crumb_html(('The reading room','library/'),(w['title'],'work/'+wid+'/'),(x['title'],''))
              +'<div class="ch-layout">'+part_toc(wid,w,d,k)+'<div class="ch-main">'+head_html+council_intro.box(wid,d['items'],x,TPD,route)+canon_anchors.index_html(canons,prefix='/'+route+'/')
              +'<article class="reading-text'+(' edition-designed' if pd else '')+'" aria-label="'+E(x['title'])+'"'+lang_attr(e)+cite_attrs(w,e,d,x)+'>'+verse_run(''.join(canon_anchors.mark(reading_block(e,B[i],i,True),canons[i][0]) if i in canons else reading_block(e,B[i],i,True) for i in range(x['start'],x['end']+1)))+'</article>'
              +(('<div class="ch-end"><p class="ch-orn" aria-hidden="true">'+('❦ ❦ ❦' if not nxt else '❦')+'</p><p>End of '+E(part_label(d,x))+'</p>'
                 +('' if nxt else '<p class="ch-fin">Finis</p>')+cont
                 +'<p class="ch-reader"><a href="'+E(reader)+'">Continue in the reading room</a></p></div>'
                 +('' if nxt else colophon_html(w,e,pd))) if pd else '')
              +text_notice(e)+(credits_page.colophon(e) if k==n-1 else '')+nav
              +edition_details('<p class="small text-edition">Text: '+E(w['title'])+', '+E(credits_page.display_label(e))+'. '+E(d.get('editionLine') or e.get('note',''))+'</p>',
                  '<p class="small">Source: '+E(w['author']+'. '+w['title']+'. '+credits_page.display_label(e)+'.')+' '+text_source(e)+' '+a('/rights/','How rights are checked')+'.</p>',
                  (formatting_note(e) if any(lo <= x['end'] and hi >= x['start'] for lo,hi in e.get('readerFormatting',{}).get('proseRanges',[])) else ''),
                  ('<p class="small text-auto-layout">'+E(AUTO_LABEL)+'</p>' if e.get('autoLayout') else ''),
                  '<p class="small">The reading room adds highlights, notes, find in work, and saved places. This page shows the same hosted text in one piece.</p>')
              +'<p>'+a('/work/'+wid+'/',w['title'])+' · '+a('/library/','The reading room')+'</p></div></div>')
            what='“'+x['title']+',” '+part_label(d,x,True)+(part_of(d,x) if d['kind']=='ch' else '')+' in '+w['title']+' by '+w['author']+'.'
            md=fit([what],(('The full text on one page, free, with a link into the reading room for notes and highlights.','The full text on one page, with a link into the reading room.','The full text, free to read.'),)+DESC_EXTRA)
            ld_part={'@context':'https://schema.org','@type':'Chapter' if d['kind']=='ch' else 'ShortStory','name':x['title'],'url':SITE+route+'/','position':k+1,
                     'isPartOf':{'@type':'Book','name':w['title'],'url':SITE+'work/'+wid+'/','author':author_ld(w)},'isAccessibleForFree':True,'inLanguage':e.get('language') or 'English'}
            ptitle=part_title(w,d,x,TITLES_SEEN)+' · Bibliotheca Catholica'
            if canons:  # a council page with canons: the title and description say what a reader would search for
                cn=canon_anchors.search_title(x['title'],w['id'],canons)
                if cn:
                    ptitle=cn[0]+' · Bibliotheca Catholica'
                    md=fit([cn[1]],(('Full English text, free, every canon with its own link.','Full English text, free.'),)+DESC_EXTRA)
            out[route]=(ptitle,md,body,[ld_part,crumbs(('The reading room','library/'),(w['title'],'work/'+wid+'/'),(x['title'],route+'/'))])
    return TPD

# Deep-link gaps 4 (2026-11-09): the Summa Theologiae by question and article (data/summa.json from tools/build_summa.py)
def summa_para(p,flag=None):
    """One paragraph: line breaks joined, _italics_ as <em>, a trailing ____ rule dropped. No fragment ids: a bare #id
    would reach the app's hash router (route(), canonical, and page_view all read location.hash). A Supplement
    paragraph the OCR clean-up could not settle (flag) is marked, with the doubtful words and a link to its scan page."""
    p=re.sub(r'(\n_{5,})+$','',p).strip()
    h=re.sub(r'_([^_\n]+?)_',r'<em>\1</em>',E(' '.join(p.split())))
    if not flag:return '<p>'+h+'</p>'
    pages=', '.join(str(n) for n in flag['pages'])
    return ('<p class="ocr-flag">'+h+' <span class="small ocr-note">[OCR uncertain: '+E(', '.join(w for w in flag['words'] if w!='article title') or 'heading')
            +'. '+a(flag['scan'],'Check the scan',True)+', image '+E(pages)+'.]</span></p>')
# Well-known articles and the Summa answer guides, linked from /summa/ so the deep pages are reached by a short path.
SUMMA_START=((('1','q2','a3'),),(('1','q13','a11'),),(('1','q3','a1'),),(('1','q75','a6'),),(('1-2','q1','a1'),),(('1-2','q2','a8'),),(('1-2','q5','a5'),),(('1-2','q18','a4'),),(('1-2','q49','a1'),),(('1-2','q52','a3'),),(('1-2','q71','a1'),),(('1-2','q91','a2'),),(('1-2','q94','a2'),),(('1-2','q109','a1'),),(('1-2','q114','a1'),),(('2-2','q1','a1'),),(('2-2','q64','a7'),),(('2-2','q40','a1'),),(('2-2','q78','a1'),),(('2-2','q110','a3'),),(('3','q1','a1'),),(('3','q75','a1'),))
def summa_start_html(S):
    from answers import summa as _sa
    idx={P['slug']:P for P in S['parts']};li=[]
    for ((ps,qs,as_),) in SUMMA_START:
        P=idx.get(ps)
        if not P:continue
        q=next((q for q in P['questions'] if 'q'+str(q['n'])==qs),None)
        x=next((x for x in q['articles'] if 'a'+str(x['n'])==as_),None) if q else None
        if x:li.append('<li>'+a('/summa/'+ps+'/'+qs+'/'+as_+'/',x['title'])+' <span class="small">('+P['token']+', q. '+str(q['n'])+', a. '+str(x['n'])+')</span></li>')
    gl=''.join('<li>'+a('/guides/'+g['slug']+'/',g['question'])+'</li>' for g in _sa.PAGES_LIST)
    return ('<h2>Well-known articles</h2><ul class="text-parts">'+''.join(li)+'</ul>'
            +'<h2>Questions answered in Aquinas’s own words</h2><ul class="text-parts">'+gl+'</ul>')

def summa_jump_html(S,cur_slug=''):
    sj_v=hashlib.sha256((ROOT/'scripts/summa-jump.js').read_bytes()).hexdigest()[:10]
    opts=[]
    for P in S['parts']:
        counts=','.join(str(len(q['articles'])) for q in P['questions'])
        sel=' selected' if P['slug']==(cur_slug or '1') else ''
        opts.append('<option value="'+E(P['slug'])+'" data-name="'+E(P['name'])+'" data-counts="'+counts+'"'+sel+'>'+E(P['name']+' ('+P['token']+')')+'</option>')
    p0=next((P for P in S['parts'] if P['slug']==(cur_slug or '1')),S['parts'][0])
    nq=len(p0['questions'])
    return ('<form class="summa-jump" id="summa-jump" action="/summa/" method="get" aria-label="Jump to a part, question, or article">'
            '<div class="sj-f sj-fp"><label for="sj-part">Part</label><select id="sj-part" name="part">'+''.join(opts)+'</select></div>'
            '<div class="sj-f"><label for="sj-q">Question</label><input id="sj-q" name="q" type="number" min="1" max="'+str(nq)+'" inputmode="numeric" placeholder="1 to '+str(nq)+'"></div>'
            '<div class="sj-f"><label for="sj-a">Article</label><input id="sj-a" name="a" type="number" min="1" inputmode="numeric" placeholder="Optional"></div>'
            '<button type="submit" class="btn ghost sj-go">Go</button>'
            '<p class="small summa-jump-msg" id="sj-msg" role="status" aria-live="polite"></p></form>'
            '<script defer src="/scripts/summa-jump.js?v='+sj_v+'"></script>')

def summa_pages(out,lib):
    S=json.loads((ROOT/'data/summa.json').read_text());w=next(x for x in lib['works'] if x['id']==S['work']);eds={e['id']:e for e in w['editions']}
    by=a('/author/thomas-aquinas/','Thomas Aquinas')
    NA='https://www.newadvent.org/summa/';CT='https://www.corpusthomisticum.org/sth0000.html'
    ld_by={'@type':'Person','name':'Thomas Aquinas','url':SITE+'author/thomas-aquinas/'}
    TEXT={}
    def blocks(ed):
        if ed not in TEXT:TEXT[ed]=text_split(eds[ed]['text'])
        return TEXT[ed]
    def para(P,B,i):return summa_para(B[i],P.get('ocrFlags',{}).get(str(i)))
    def flagged(P,lo,hi):return sum(1 for i in range(lo,hi+1) if str(i) in P.get('ocrFlags',{}))
    SUPP=next((P for P in S['parts'] if P['slug']=='supp'),None)
    ABOUT_SUPP=('<p class="supp-note"><b>About the Supplement:</b> Aquinas died in 1274 before finishing Part III. The Supplement completing it was compiled after his death from his earlier Commentary on the Sentences, traditionally attributed to his companion Reginald of Piperno. '
                'Parts I to III here come from the Project Gutenberg e-text of the English Dominican translation, and the Supplement is transcribed from the 1917, 1921, and 1922 printings of the same translation, so formatting may differ slightly.</p>')
    def qref(P,q):return P['token']+', q. '+str(q['n'])
    def aref(P,q,x):return qref(P,q)+', a. '+str(x['n'])
    def qpath(P,q):return 'summa/'+P['slug']+'/q'+str(q['n'])
    def apath(P,q,x):return qpath(P,q)+'/a'+str(x['n'])
    def na(P,q,x=None):return NA+'%d%03d.htm'%(P['newAdvent'],q['n'])+('#article'+str(x['n']) if x else '')
    def reader(P,i):return '/#/read/'+w['id']+'/'+P['edition']+'/'+str(i//35)+'/'+str(i)
    def edline(P):
        e=eds[P['edition']];elbl=credits_page.display_label(e)
        if P['slug']=='supp':
            return ('<p class="small text-edition">Text: '+E(w['title'])+', '+E(elbl)+', translated by the Fathers of the English Dominican Province. '+E(e['note'])+'</p>')
        return ('<p class="small text-edition">Text: '+E(w['title'])+', '+E(elbl)+', translated by the Fathers of the English Dominican Province. '+E(e['note'])+'</p>')
    def source(P):
        e=eds[P['edition']]
        if P['slug']=='supp':
            src=json.loads((ROOT/'data/sources'/(e['id']+'.json')).read_text())
            vols=[a(v['url'],v['titlePage']+', '+str(v['year']),True) for v in src['volumes']]
            return ('<p class="small">Source: Thomas Aquinas. Summa Theologica, Supplement to the Third Part. Internet Archive scans: '+', '.join(vols[:-1])+', and '+vols[-1]
                    +'; two curled pages of the 1921 volume are read from '+a(src['substitutePages']['url'],'another scan of the same printing',True)+'. '+E(e['rights'])
                    +' Transcription, OCR file checksums, and method: '+a('https://texts.bibliothecacatholica.com/provenance/'+e['id']+'.json','source record',True)+'.</p>')
        if 'bibliothecacatholica.com/credits' in e['source']:  # our own edition of Part I: no Gutenberg record or licence
            return ('<p class="small">Source: '+E('Thomas Aquinas. Summa Theologica, '+P['name']+'. '+e['label'].split(' (')[0]+'.')+' '+a(e['source'],'Edition record',True)+'. '+E(e['rights'])+'</p>')
        return ('<p class="small">Source: '+E('Thomas Aquinas. Summa Theologica, '+P['name']+'. '+e['label'].split(',')[0]+'.')+' '+a(e['source'],'Project Gutenberg record',True)+'. '+E(e['rights'])+' The full Project Gutenberg license is kept in the hosted text.</p>')
    other=('<p class="small">Also online, linked only: the same translation at '+a(NA,'New Advent',True)+' and the Latin text at '+a(CT,'Corpus Thomisticum',True)+'. Neither is copied here.</p>')
    pg_notice='<p class="small pg-notice">'+PG_LINE+'</p>'
    tr_notice=('<p class="small ocr-notice">The Supplement is not a Project Gutenberg text. It is Bibliotheca Catholica’s transcription of public-domain scans at the Internet Archive; '
               'obvious OCR errors were corrected, and passages marked “OCR uncertain” could not be confidently corrected, so check them against the linked scan page.</p>')
    SUPP_LINE=('<p class="small supp-line">From the Supplement, compiled after Aquinas’s death from his Commentary on the Sentences and transcribed here from the 1917 to 1922 printings. '+a('/summa/supp/','About the Supplement')+'.</p>')
    def NOTICE(P):return '' if P['slug']=='supp' else pg_notice  # end of page; the Supplement's notice is a quality label (details only)
    def DETAILS(P,extra=''):return edition_details(edline(P),source(P),tr_notice if P['slug']=='supp' else '',extra,other)
    C=[('The reading room','library/'),(w['title'],'work/'+w['id']+'/')]
    flat=[(P,q,x) for P in S['parts'] for q in P['questions'] for x in q['articles']]
    qflat=[(P,q) for P in S['parts'] for q in P['questions']]
    total_a=len(flat);total_q=len(qflat)
    # /summa/
    parts_ul='<ul class="text-parts">'+''.join('<li>'+a('/summa/'+P['slug']+'/',P['name']+' ('+P['latin']+')')+': '+str(len(P['questions']))+' questions, '+str(sum(len(q['articles']) for q in P['questions']))+' articles</li>' for P in S['parts'])+'</ul>'
    body=(crumb_html(*C,('By question and article',''))+site_copy.with_art('summa','<div class="page-head"><div class="eyebrow">Thomas Aquinas · Theology</div><h1>Summa Theologiae</h1>'
          +'<p class="lede">The whole Summa in English, one page for each of its '+str(total_q)+' questions and '+format(total_a,',')+' articles, from the four Project Gutenberg volumes in the reading room and a transcription of the Supplement.</p></div>')
          +'<p>Each article page has the objections, the reply “On the contrary,” the answer “I answer that,” and the replies to the objections, with a link into the reading room for notes and highlights. Choose a part below, then a question, then an article; for example '+a('/summa/1/q2/a3/','First Part, question 2, article 3')+', “Whether God Exists?”</p>'
          +summa_jump_html(S)
          +'<h2>The four parts and the Supplement</h2>'+parts_ul
          +'<p class="small">Aquinas left the Third Part unfinished at question 90, where the Gutenberg files end. The '+a('/summa/supp/','Supplement')+', compiled from his earlier writings after his death, completes it here in '+str(len(SUPP['questions']))+' questions, transcribed from the 1917, 1921, and 1922 printings of the same translation.</p>'
          +'<p class="small">About this text: the English Dominican translation, first printed 1911 to 1925. A sample check on November 9, 2026, compared it with printings from before 1931 at the Internet Archive. The article text matched, and it has no 1947 introduction, synopsis, or index. Where a Gutenberg title says “From the Complete American Edition”, that only records which printing the file came from.</p>'
          +summa_start_html(S)
          +'<p class="dl-row"><a class="btn" href="/work/'+w['id']+'/">Work page and editions</a> '+a('/editions/summa/','Edition guide')+'</p>'
          +study_partner.panel('summa')  # the landing page only, never question or article pages (rule 7)
          +pg_notice+edition_details(edline(S['parts'][0]),other,tr_notice)+'<p>'+a('/author/thomas-aquinas/','Thomas Aquinas')+' · '+a('/library/','The reading room')+'</p>')
    out['summa']=('Summa Theologiae by Question and Article · Bibliotheca Catholica',
        fit(['The Summa Theologiae of Thomas Aquinas in English, one free page for each of its %d questions and %s articles.'%(total_q,format(total_a,','))],(('Read in the reading room too.',''),)+DESC_EXTRA),
        body,[{'@context':'https://schema.org','@type':'Book','name':'Summa Theologiae','url':SITE+'summa/','author':ld_by,'isAccessibleForFree':True,'inLanguage':'English','hasPart':[{'@type':'Book','name':'Summa Theologiae, '+P['name'],'url':SITE+'summa/'+P['slug']+'/'} for P in S['parts']]},crumbs(*C,('By question and article','summa/'))])
    for pi,P in enumerate(S['parts']):
        B=blocks(P['edition']);CP=C+[('Summa',  'summa/'),(P['name'],'summa/'+P['slug']+'/')]
        tq={}
        for t in P['treatises']:
            for n in t['questions']:tq[n]=t
        li=[];last=None
        for q in P['questions']:
            t=tq.get(q['n'])
            if t is not last and t:li.append('</ol><h3>'+E(t['title'])+'</h3><ol class="text-parts" start="'+str(q['n'])+'">')
            last=t or last
            li.append('<li>'+a('/'+qpath(P,q)+'/',q['title'])+' <span class="small">('+str(len(q['articles']))+(' article' if len(q['articles'])==1 else ' articles')+')</span></li>')
        pro=''
        if P.get('prologue'):
            pro='<h2>Prologue</h2>'+''.join(para(P,B,i) for i in range(P['prologue'][0],P['prologue'][1]+1))
        nav='<nav class="reader-pagination" aria-label="Parts">'+(a('/summa/'+S['parts'][pi-1]['slug']+'/',''+S['parts'][pi-1]['name']).replace('<a ','<a class="btn ghost" rel="prev" ',1) if pi else '')+'<span>'+('Part '+str(pi+1)+' of 4' if P['slug']!='supp' else 'Supplement to the Third Part')+'</span>'+(a('/summa/'+S['parts'][pi+1]['slug']+'/',S['parts'][pi+1]['name']+'').replace('<a ','<a class="btn" rel="next" ',1) if pi<len(S['parts'])-1 else '')+'</nav>'
        na_=sum(len(q['articles']) for q in P['questions'])
        body=(crumb_html(*C,('Summa','summa/'),(P['name'],''))+'<div class="page-head has-art plain-band"><div class="eyebrow">Summa Theologiae · '+E(P['token'])+'</div><h1>'+E(P['name'])+' <span class="small">('+E(P['latin'])+')</span></h1>'
              +'<p class="lede">'+by+', <cite>'+a('/summa/','Summa Theologiae')+'</cite>. '+str(len(P['questions']))+' questions, '+str(na_)+' articles.</p></div>'
              +'<p class="dl-row"><a class="btn" href="'+E(reader(P,P['start']))+'">Read in the reading room</a> '+a('/work/'+w['id']+'/','Work page and editions')+'</p>'
              +summa_jump_html(S,P['slug'])
              +(ABOUT_SUPP+'<p class="small">'+str(len(P['ocrFlags']))+' passages in the Supplement are marked “OCR uncertain” where the scan could not be read with confidence; each links to its scan page.</p>' if P['slug']=='supp' else '')
              +nav+pro+'<h2>Questions</h2><ol class="text-parts">'+''.join(li)+'</ol>'+('<p class="small">Aquinas left the Third Part unfinished here, at question 90, where the Gutenberg files end. The '+a('/summa/supp/','Supplement')+' completes it.</p>' if P['slug']=='3' else '')+NOTICE(P)+nav.replace('aria-label="Parts"','aria-label="Parts, end of list"')+DETAILS(P))
        body=body.replace('<ol class="text-parts"></ol>','')
        out['summa/'+P['slug']]=('Summa Theologiae, '+P['name']+' ('+P['latin']+') · Bibliotheca Catholica',
            fit(['The %s of the Summa Theologiae (%s) by Thomas Aquinas in English: %d questions and %d articles, each on its own free page.'%(P['name'],P['latin'],len(P['questions']),na_)],DESC_EXTRA),
            body,[{'@context':'https://schema.org','@type':'Book','name':'Summa Theologiae, '+P['name'],'url':SITE+'summa/'+P['slug']+'/','author':ld_by,'isPartOf':{'@type':'Book','name':'Summa Theologiae','url':SITE+'summa/'},'isAccessibleForFree':True,'inLanguage':'English'},crumbs(*CP)])
    # Summa Design A, "Disputation": a book-style opener, and a centred rubric over
    # each part of an article. The paragraphs, their words, and their order are unchanged; only the rubrics are added.
    DISP=(('obj',re.compile(r'^(Objection|Obj\.)\s*([0-9]+|[ivxl]+)\b'),'Objections'),('sed',re.compile(r'^_?On the contrary'),'On the contrary'),
          ('resp',re.compile(r'^_?I answer that'),'I answer that'),('reply',re.compile(r'^_?Reply (to )?Obj'),'Replies to the objections'))
    def disputation(P,B,lo,hi):
        out,cur=[],None
        for i in range(lo,hi+1):
            k=next(((key,lab) for key,rx,lab in DISP if rx.match(B[i].lstrip())),None)
            if k and (cur is None or k[0]!=cur):
                if cur is not None:out.append('</section>')
                out.append('<section class="disp disp-'+k[0]+'"><h2 class="disp-label">'+k[1]+'</h2>');cur=k[0]
            elif cur is None:
                out.append('<section class="disp">');cur=''
            out.append(para(P,B,i))
        return ''.join(out)+('</section>' if cur is not None else '')
    def opener(label,title,num=None):
        return ('<header class="ch-opener summa-opener"><p class="ch-label">'+E(label)+'</p>'+('<p class="ch-num">'+str(num)+'</p>' if num else '')
                +'<h1>'+E(title)+'</h1><p class="ch-orn" aria-hidden="true">❦</p></header>')
    for k,(P,q) in enumerate(qflat):
        B=blocks(P['edition']);CQ=C+[('Summa','summa/'),(P['name'],'summa/'+P['slug']+'/'),('Question '+str(q['n']),qpath(P,q)+'/')]
        pv=qflat[k-1] if k else None;nx=qflat[k+1] if k+1<len(qflat) else None
        lab=lambda PQ:PQ[0]['token']+', q. '+str(PQ[1]['n'])
        nav=('<nav class="reader-pagination" aria-label="Questions">'+(a('/'+qpath(*pv)+'/',''+lab(pv)).replace('<a ','<a class="btn ghost" rel="prev" ',1) if pv else '')
             +'<span>'+E(P['token'])+', question '+str(q['n'])+' of '+str(len(P['questions']))+'</span>'+(a('/'+qpath(*nx)+'/',lab(nx)+'').replace('<a ','<a class="btn" rel="next" ',1) if nx else '')+'</nav>')
        pro=''.join(para(P,B,i) for i in range(q['prologue'][0],q['prologue'][1]+1))
        arts='<ol class="text-parts">'+''.join('<li>'+a('/'+apath(P,q,x)+'/',x['title'])+'</li>' for x in q['articles'])+'</ol>'
        body=(crumb_html(*C,('Summa','summa/'),(P['name'],'summa/'+P['slug']+'/'),('Question '+str(q['n']),''))
              +opener(P['name']+' · Question',q['title'],q['n'])
              +(SUPP_LINE if P['slug']=='supp' else '')+'<article class="reading-text summa-a" aria-label="'+E('Question '+str(q['n']))+'">'+pro+'</article>'
              +'<h2 class="q-contents-h">'+('The article' if len(q['articles'])==1 else 'The '+str(len(q['articles']))+' articles')+'</h2>'+arts.replace('<ol class="text-parts">','<ol class="text-parts q-contents">',1)
              +'<div class="ch-end summa-end"><p>'+by+', <cite>'+a('/summa/','Summa Theologiae')+'</cite>, '+a('/summa/'+P['slug']+'/',P['name'])+', question '+str(q['n'])+'.</p>'
              +'<p><a href="'+E(reader(P,q['heading']))+'">Read in the reading room</a> · '+a(na(P,q),'This question at New Advent',True)+'</p></div>'
              +NOTICE(P)+nav+study_partner.contextual_cta('text_inline',prompt_kind='summa',subject=qref(P,q)+': '+q['title'])+DETAILS(P))
        out[qpath(P,q)]=('Summa Theologiae '+qref(P,q)+': '+q['title']+' · Bibliotheca Catholica',
            fit(['Summa Theologiae, %s, question %d: %s.'%(P['name'],q['n'],q['title'].rstrip('?.')),'The question’s opening and its %d article%s, by Thomas Aquinas, free in English.'%(len(q['articles']),'' if len(q['articles'])==1 else 's')],DESC_EXTRA),
            body,[{'@context':'https://schema.org','@type':'Chapter','name':'Question '+str(q['n'])+'. '+q['title'],'url':SITE+qpath(P,q)+'/','position':q['n'],'isPartOf':{'@type':'Book','name':'Summa Theologiae, '+P['name'],'url':SITE+'summa/'+P['slug']+'/','author':ld_by},'isAccessibleForFree':True,'inLanguage':'English'},crumbs(*CQ)])
    for k,(P,q,x) in enumerate(flat):
        B=blocks(P['edition'])
        pv=flat[k-1] if k else None;nx=flat[k+1] if k+1<len(flat) else None
        lab=lambda T:T[0]['token']+', q. '+str(T[1]['n'])+', a. '+str(T[2]['n'])
        nav=('<nav class="reader-pagination" aria-label="Articles">'+(a('/'+apath(*pv)+'/',''+lab(pv)).replace('<a ','<a class="btn ghost" rel="prev" ',1) if pv else '')
             +'<span>Article '+str(x['n'])+' of '+str(len(q['articles']))+'</span>'+(a('/'+apath(*nx)+'/',lab(nx)+'').replace('<a ','<a class="btn" rel="next" ',1) if nx else '')+'</nav>')
        text=''.join(para(P,B,i) for i in range(x['start'],x['end']+1));nf=flagged(P,x['heading'],x['end'])
        fl=('<p class="small ocr-count">'+('One passage' if nf==1 else str(nf)+' passages')+' on this page '+('is' if nf==1 else 'are')+' marked “OCR uncertain”; check '+('it' if nf==1 else 'them')+' against the scan.</p>') if nf else ''
        body=(crumb_html(*C,('Summa','summa/'),(P['name'],'summa/'+P['slug']+'/'),('Question '+str(q['n']),qpath(P,q)+'/'),('Article '+str(x['n']),''))
              +opener(P['name']+' · Question '+str(q['n'])+' · Article '+str(x['n']),x['title'])
              +(SUPP_LINE if P['slug']=='supp' else '')+'<article class="reading-text summa-a" aria-label="'+E(aref(P,q,x))+'">'+disputation(P,B,x['start'],x['end'])+'</article>'
              +'<div class="ch-end summa-end"><p class="ch-orn" aria-hidden="true">❦</p><p>End of Article '+str(x['n'])+'</p>'
              +'<p>'+by+', <cite>'+a('/summa/','Summa Theologiae')+'</cite>, '+a('/summa/'+P['slug']+'/',P['name'])+', '+a('/'+qpath(P,q)+'/','question '+str(q['n'])+', '+q['title'])+', article '+str(x['n'])+'. About '+str(max(1,round(x['words']/200)))+' min.</p>'
              +'<p><a href="'+E(reader(P,x['heading']))+'">Read in the reading room</a> · '+a(na(P,q,x),'This article at New Advent',True)+'</p></div>'
              +NOTICE(P)+nav+study_partner.contextual_cta('text_inline',prompt_kind='summa',subject=aref(P,q,x)+': '+x['title'])+DETAILS(P,fl))
        if (P['slug'],q['n'],x['n'])==('1',2,1):
            assert re.search(r'Q\. 3, Art\. 4',text)
            body+='<aside><h2>References in this article</h2>'+a('/summa/1/q3/a4/','I, q. 3, a. 4 · Whether essence and existence are the same in God?')+'</aside>'
        out[apath(P,q,x)]=('Summa Theologiae '+aref(P,q,x)+': '+x['title']+' · Bibliotheca Catholica',
            fit(['Summa Theologiae, %s, question %d, article %d: %s'%(P['name'],q['n'],x['n'],x['title'] if x['title'].endswith(('?','.')) else x['title']+'.'),'The objections, the answer, and the replies by Thomas Aquinas, free in English.'],DESC_EXTRA),
            body,[{'@context':'https://schema.org','@type':'Article','headline':x['title'][:110],'name':aref(P,q,x)+': '+x['title'],'url':SITE+apath(P,q,x)+'/','author':ld_by,'isPartOf':{'@type':'Chapter','name':'Question '+str(q['n'])+'. '+q['title'],'url':SITE+qpath(P,q)+'/'},'isAccessibleForFree':True,'inLanguage':'English'},
                  crumbs(*C,('Summa','summa/'),(P['name'],'summa/'+P['slug']+'/'),('Question '+str(q['n']),qpath(P,q)+'/'),('Article '+str(x['n']),apath(P,q,x)+'/'))])
    return S
# Edition covers (design C; tools/covers.py, data/covers.json)
def hosted_ed(w):return next((e for e in w['editions'] if e.get('text')),None)
def cover_img(e,cls,wd,lazy=True):
    if not e or not (ROOT/'assets/covers'/(e['id']+'.webp')).exists():return ''
    return '<img class="'+cls+'" src="/assets/covers/'+E(e['id'])+'.webp" width="'+str(wd)+'" height="'+str(round(wd*1.5))+'"'+(' loading="lazy"' if lazy else '')+' decoding="async" alt="" aria-hidden="true">'
def facts_words(n):return 'about '+format(int(n/1000+0.5)*1000,',')+' words'
def facts_time(m):
    m=int(m/10+0.5)*10;h,r=divmod(m,60)  # half up, as Math.round in scripts/library.js
    return 'about '+((str(h)+(' hour' if h==1 else ' hours')) if h else '')+(' ' if h and r else '')+((str(r)+' minutes') if r else '')+' of reading'

OWN_NUM=re.compile(r'^(?:[IVXLC]+|\d+)[.)]\s')

def work_about_html(w):
    """Optional unique copy, opening excerpt, and contents for a work page. Only works
    that record about, excerpt, or contents in data/library.json receive this block."""
    parts=[]
    if w.get('about'):
        parts.append('<section class="work-about"><h2>About this work</h2>'+''.join('<p>'+E(p)+'</p>' for p in w['about'])+'</section>')
    ex=w.get('excerpt')
    if ex and ex.get('text'):
        paras=re.split(r'\n\s*\n', ex['text'].strip())
        if ex.get('verse'):
            body=''.join('<p>'+E(para).replace('\n','<br>\n')+'</p>' for para in paras if para.strip())
        else:
            body=''.join('<p>'+E(re.sub(r'\s+',' ',para).strip())+'</p>' for para in paras if para.strip())
        lang=(' lang="'+E(ex['lang'])+'"') if ex.get('lang') else ''
        credit=('<p class="small excerpt-credit">'+E(ex['note'])+'</p>') if ex.get('note') else ''
        parts.append('<section class="work-excerpt"><h2>From the text</h2><blockquote'+lang+'>'+body+'</blockquote>'+credit+'</section>')
    if w.get('contents'):
        # QA low (#178): several catalogue lists carry their own chapter numerals ("I. ...", "1. ..."); those lists drop the
        # bullet so each entry shows one marker. Mirrored in scripts/library.js (OWN_NUM).
        own=' class="own-numbers"' if any(OWN_NUM.match(c) for c in w['contents']) else ''
        parts.append('<section class="work-contents"><h2>Contents</h2><ul'+own+'>'+''.join('<li>'+E(c)+'</li>' for c in w['contents'])+'</ul></section>')
    return ''.join(parts)

def part_d_html(w,pd,acts=''):
    """Part D title page (Orthodoxy pilot), static mirror of work() in scripts/library.js: facts line, the reading actions, and About this edition."""
    if not pd:return acts
    return ('<p class="work-facts">'+E(facts_words(pd['words'])+' · '+facts_time(pd['minutes']))+'</p>'+acts+
            '<h2>About this edition</h2><p>'+E(pd['about'])+'</p>')
LIBRIVOX=json.loads((ROOT/'data/librivox.json').read_text())['work'] if (ROOT/'data/librivox.json').exists() else {}
# Our own recordings (tools/build_audio.py) replace LibriVox for a work that has one, as audioFor() does in scripts/library.js.
AUDIO=json.loads((ROOT/'data/audio.json').read_text())['work'] if (ROOT/'data/audio.json').exists() else {}
def _way(label,body):return '<li class="way"><h3>'+label+'</h3><div class="way-body">'+body+'</div></li>' if body else ''
def reading_actions(w,PE,pd):
    """Reading actions (owner-approved design, December 6, 2026; docs/DESIGN.md "Editions"): static mirror of work() in
    scripts/library.js. One filled Read button at the top; Listen, Download, Find in a library, and Buy in print last (beside its one
    disclosure line, rules 3 and 7) sit in their own open section lower on the page (Micah, December 18, 2026: no "More ways to read" toggle).
    Returns (actions, ways)."""
    e=next((x for x in w['editions'] if x.get('text') and not x.get('retired')),None)
    recs=AUDIO.get(w['id']) or LIBRIVOX.get(w['id'],[])
    listen=('<p>'+' · '.join(('<a href="/#/read/'+E(w['id'])+'/'+E(e['id'])+'">Listen here · '+E(r['title'].replace('Read by ','read by '))+'</a>' if r.get('own') and e else '<a href="'+E(r['url'])+'" target="_blank" rel="noopener" title="'+E(r['title']+(' · '+r['time'] if r.get('time') else ''))+'">'+('Reading '+str(i+1) if i else 'LibriVox recording')+(' ('+E(r['lang'])+')' if r.get('lang') and r['lang']!='English' else '')+'</a>') for i,r in enumerate(recs))+'</p>') if recs else ''
    dl=[]
    if e and e['id'] in EPUBS:dl.append('<a download href="'+E(epub_href(EPUBS[e['id']]))+'">EPUB</a>')
    if e and e['id'] in EPUBS and EPUBS[e['id']].get('pdf'):dl.append('<a download href="'+E(EPUBS[e['id']]['pdf']['url'])+'">PDF</a>')
    if e:dl.append('<a download href="/'+E(txt_download(e))+'">Plain text</a>')
    # A work published as several books (the Summa, one per part): a line per book, each with its own files. Mirror: work() in scripts/library.js.
    by_part=[E(EPUBS[x['id']]['part'])+': <a download href="'+E(epub_href(EPUBS[x['id']]))+'">EPUB</a>'+(' · <a download href="'+E(EPUBS[x['id']]['pdf']['url'])+'">PDF</a>' if EPUBS[x['id']].get('pdf') else '')+' · <a download href="/'+E(txt_download(x))+'">Plain text</a>'
             for x in w['editions'] if x.get('text') and not x.get('retired') and EPUBS.get(x['id'],{}).get('part')] if e and EPUBS.get(e['id'],{}).get('part') else None
    download=('<p>'+('<br>'.join(by_part)+'<br>' if by_part else ' · '.join(dl)+(' · ' if e and e['id'] in EPUBS else ''))+(a('/guides/epub-on-your-device/','EPUB help') if e and e['id'] in EPUBS else '')+'</p>') if dl else ''
    q=urllib.parse.quote(w['title']+' '+(w.get('author') or ''))
    buy=PE['works'][w['id']]['html'].replace('<h2>Buy in print</h2>','') if w['id'] in PE['works'] else ''
    rows='<ul class="rows ways">'+_way('Listen',listen)+_way('Download',download)+_way('Buy in print',buy)+'</ul>'
    if not e or w.get('status')=='not-yet-available':return '<section class="more-ways"><h2>Ways to read</h2>'+rows+'</section>',''
    read='<a class="btn" href="/#/read/'+E(w['id'])+'/'+E(e['id'])+'">'+('Read' if pd else 'Read here')+'</a>'
    names=[n for n,v in (('Listen',listen),('download',download),('print copies',buy)) if v]  # the heading names only what is offered, as in work() in scripts/library.js
    wh=oxford(names) if names else 'Ways to read'
    return '<div class="work-cta'+(' work-choices' if pd else '')+'">'+read+'</div>','<section class="more-ways ways-open"><h2>'+wh[0].upper()+wh[1:]+'</h2>'+rows+'</section>'
def summa_work_html(S):
    return ('<h2>By question and article</h2><p>'+a('/summa/','The whole Summa, one page per question and article')+': '+', '.join(a('/summa/'+P['slug']+'/',P['name']) for P in S['parts'][:-1])+', and '+a('/summa/'+S['parts'][-1]['slug']+'/',S['parts'][-1]['name'])+'.</p>')
HOME_TEMPLATE=ROOT/'tools/templates/index.html'
STUDY_TEMPLATE=ROOT/'tools/templates/study/index.html'
SITEMAP_MAX=45000  # URLs per sitemap file; the protocol allows 50,000 URLs and 50 MB
def write_sitemaps(root,urls,limit=SITEMAP_MAX):
    """sitemap.xml lists every URL while they fit in one file. Past the limit it becomes a sitemap index of
    sitemap-1.xml, sitemap-2.xml, and so on (robots.txt keeps naming sitemap.xml). Returns the files written.
    tools/check_baseline.py and tools/assemble_dist.py read both forms; sitemap_urls() below gives tests the URLs."""
    X='<?xml version="1.0" encoding="UTF-8"?>\n';NS=' xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    urlset=lambda us:X+'<urlset'+NS+''.join('  <url><loc>'+E(u)+'</loc></url>\n' for u in us)+'</urlset>\n'
    for old in root.glob('sitemap-*.xml'):old.unlink()
    if len(urls)<=limit:
        (root/'sitemap.xml').write_text(urlset(urls));return ['sitemap.xml']
    names=[]
    for n in range(0,len(urls),limit):
        names.append('sitemap-%d.xml'%(n//limit+1));(root/names[-1]).write_text(urlset(urls[n:n+limit]))
    (root/'sitemap.xml').write_text(X+'<sitemapindex'+NS+''.join('  <sitemap><loc>'+E(SITE+f)+'</loc></sitemap>\n' for f in names)+'</sitemapindex>\n')
    return ['sitemap.xml']+names
def sitemap_urls(root=ROOT):
    """Every page URL in the sitemap, whether sitemap.xml is one file or an index of several."""
    locs=lambda f:[html.unescape(u) for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>',(root/f).read_text(encoding='utf-8'))]
    top=locs('sitemap.xml')
    if '<sitemapindex' not in (root/'sitemap.xml').read_text(encoding='utf-8'):return top
    return [u for f in top for u in locs(f.rsplit('/',1)[1])]
def author_same_as(au):
    """Deduplicated Wikidata and English Wikipedia URLs for Person.sameAs JSON-LD."""
    if not au:return []
    out=[]
    if au.get('qid'):out.append('https://www.wikidata.org/wiki/'+au['qid'])
    for l in au.get('links') or []:
        u=(l.get('url') or '').strip()
        if u.startswith('https://en.wikipedia.org/wiki/') and u not in out:
            out.append(u)
    return out
def main():
    tpl=(HOME_TEMPLATE if HOME_TEMPLATE.exists() else ROOT/'index.html').read_text();global GA_TAG;GA_TAG=ga_tag(tpl);hub=json.loads((ROOT/'data/catholic-hub.json').read_text())
    lib=json.loads((ROOT/'data/library.json').read_text());guide=jsvar('data/guide.js','GUIDE_DATA')
    for w in lib['works']:
        e=hosted_ed(w)
        if e and (ROOT/'assets/covers'/(e['id']+'-og.jpg')).exists():COVER_OG[w['id']]=(e['id'],'Cover of '+w['title']+' by '+w['author']);flags=load_flags();plans=json.loads((ROOT/'data/reading-plans.json').read_text())['plans']
    skip_auth=set(flags.get('hubAuthors',[]))
    eras={e['id']:e['label'] for e in hub['eras']}
    out={}  # route -> html
    SD=json.loads((ROOT/'data/saints.json').read_text());saints=SD['saints'];prayer_cards.set_saints(saints)
    saints_by_author={x['author_id']:x for x in saints if x['tier']==1 and x.get('author_id')}
    libw={w['id']:w for w in lib['works']}
    FOLD=set(json.loads((ROOT/'data/authors-folded.json').read_text())['ids'])  # pages folded into /authors/ (December 31, 2026)
    auth_ids={x['id'] for x in hub['authors'] if x['id'] not in skip_auth and x['id'] not in FOLD}
    HUBQ={x['id']:x for x in hub['authors']}  # Book JSON-LD: the author's Wikidata item
    # Phase A item 3: onward links between work, author, edition-guide, reading-list, and saint pages (all from existing data)
    gid={e['id']:e for e in guide['editions']}
    guides_for,lists_for,saints_for={}, {}, {}
    for ed in guide['editions']:
        for wid in ed.get('workIds') or []:guides_for.setdefault(wid,[]).append(ed)
    list_guides={}
    for L in guide['lists']:
        for i in L['items']:
            for wid in (i.get('workIds') or [])+(gid[i['e']].get('workIds') or [] if i.get('e') in gid else []):
                if L not in lists_for.setdefault(wid,[]):lists_for[wid].append(L)
            if i.get('e') in gid and L not in list_guides.setdefault(i['e'],[]):list_guides[i['e']].append(L)
    for x in saints:
        if x['id'] in skip_auth:continue
        for wid in (x.get('reading_room_works') or [])+(x.get('works_about') or []):
            if x not in saints_for.setdefault(wid,[]):saints_for[wid].append(x)
    for b in SD['shelf']:
        for sid in b.get('about') or []:
            x=next((y for y in saints if y['id']==sid and y['id'] not in skip_auth),None)
            if x and b.get('work_id') and x not in saints_for.setdefault(b['work_id'],[]):saints_for[b['work_id']].append(x)
    s_href=lambda x:'/author/'+x['author_id']+'/' if x['tier']==1 and x.get('author_id') else '/saints/'+x['id']+'/'
    def s_about(x):
        """Books about a saint, as list items: the shelf's lives (lives_about), then library works (works_about) the page
        does not already carry. Mirrors livesBlock() in scripts/saints.js, without the month volumes."""
        seen=set(x.get('reading_room_works') or []);li=[]
        for b in SD['shelf']:
            if x['id'] in (b.get('about') or []):
                seen.add(b.get('work_id'));li.append('<li>'+(a('/work/'+b['work_id']+'/',b['title']) if b.get('work_id') in libw else a(b['url'],b['title'],True))+'</li>')
        for wid in x.get('works_about') or []:
            if wid in libw and wid not in seen:
                seen.add(wid);li.append('<li>'+a('/work/'+wid+'/',libw[wid]['title'])+(' (novel)' if wid in (SD.get('novels') or []) else '')+', '+E(libw[wid]['author'])+'</li>')
        return ''.join(li)
    # Full-year saints calendar (facts only, optional; tools/saints_calendar.py, docs/SAINTS-CALENDAR.md): day pages
    # /saints/calendar/<MM-DD>/ with ONE merged list per day, and day links on guide saints. No file, no change.
    import saints_calendar as SC
    CAL=SC.load(ROOT)
    if CAL is not None:SC.validate(CAL,{x['id'] for x in saints})
    def cal_line(saint_id):
        x=next((y for y in saints if y['id']==saint_id),None)
        days=SC.guide_days(CAL,x) if CAL and x else []
        return '<p>Saints calendar: '+', '.join(a('/saints/calendar/'+d+'/',SC.fmt_day(d)) for d in days)+'.</p>' if days else ''
    import saints_profile as SPF
    def profile_extra(x):
        """Patronage and facts (from the facts-only calendar) and the "In their own words" line, as in scripts/saints.js."""
        out=''
        f=SPF.facts(CAL,saints,x['id']) if CAL else None
        if f:
            bits=[k.capitalize()+' '+f[k] for k in('born','died','beatified','canonized') if f.get(k)]
            if bits:out+='<p>'+E(' · '.join(bits))+'</p>'
            if f.get('patron'):out+='<p>Patronage: '+E(', '.join(f['patron']))+'</p>'
            if f.get('disagree'):out+='<p>'+E(f['disagree'])+'</p>'
            if bits or f.get('patron'):out+='<p>Facts from the calendar credited on the '+a('/resources/','Resources')+' page.</p>'
        w=SPF.words(x['id'])
        if w and w['work'] in libw:
            out+='<h2>In their own words</h2><blockquote><p>“'+E(w['quote'])+'”</p></blockquote><p>'+E(libw[w['work']]['title'])+' · '+a('/'+SPF.reader_href(w),'Read it in the text')+'</p>'
        return out
    shelf_works={b['work_id'] for b in SD['shelf'] if b.get('work_id') in libw}
    def same_author(w):
        k=w.get('authorId') or w['author']
        return [v for v in lib['works'] if v['id']!=w['id'] and (v.get('authorId') or v['author'])==k]
    head=lambda eyebrow,h1,lede:'<div class="page-head"><div class="eyebrow">'+E(eyebrow)+'</div><h1>'+E(h1)+'</h1><p class="lede">'+E(lede)+'</p></div>'
    authors=[x for x in hub['authors'] if x['id'] not in skip_auth]
    # Counts in prose come from the data, never typed in (P0, November 29, 2026): /, /about/, /library/, and the
    # the saints descriptions all read this one dict; hosted = editions with a text, not retired (tools/hosted_counts.py).
    counts={'authors':len(authors),'saints':len(saints),'works':len(lib['works']),'hosted':sum(1 for w in lib['works'] for e in w['editions'] if e.get('text') and not e.get('retired')),'editions':sum(len(w['editions']) for w in lib['works']),'hosted_works':sum(1 for w in lib['works'] if any(e.get('text') and not e.get('retired') for e in w['editions']))}
    SECTIONS['saints']=(SECTIONS['saints'][0],'A sourced guide to %d saints: feast days as Vatican News lists them, the writers in the library, saints of legend, and the old lives of the saints.'%counts['saints'])
    # Phase A item 2: authors with no hosted work get tools/author_pages.py sections instead of the Wikipedia excerpt
    import author_pages as AP
    hosted_auth={w['authorId'] for w in lib['works'] if w.get('authorId') and any(e.get('text') for e in w['editions'])}
    AUTHOR_NOTES={
        'antonin-dalmace-sertillanges':(
            '<section class="au-editorial"><h2>About his work</h2>'
            '<p>Antonin-Dalmace Sertillanges, O.P. (1863 to 1948), known in the world as Antonin-Gilbert Sertillanges and often cited simply as Antonin Sertillanges, was a French Dominican philosopher and Thomist theologian. He taught moral philosophy at the Institut Catholique de Paris, served on the editorial staff of the <em>Revue thomiste</em>, and contributed to the twentieth-century revival of Thomism alongside Jacques Maritain and Étienne Gilson.</p>'
            '<p>His best-known book, <em>La vie intellectuelle</em> (1921), grew out of practical counsel on study, solitude, reading, and prayer as a Christian vocation. Readers searching for <em>The Intellectual Life</em> can read the full original French edition free on Bibliotheca Catholica at '+a('/work/la-vie-intellectuelle-sertillanges/','La vie intellectuelle')+'. Later English translations, including <em>The Intellectual Life</em> and <em>Foundations of Thomistic Philosophy</em>, are evaluated separately under U.S. copyright rules before any English edition is hosted here.</p>'
            '</section>'
        ),
    }
    AX=jsvar('data/authorx.js','AUTHORX')['by'];BSID=AP.bookshop_id(ROOT);DISCL=AP.disclosure(ROOT);PE=print_editions()
    for au in [x for x in authors if x['id'] not in FOLD]:
        desc=au.get('desc') or au.get('wikiDesc') or ''
        lede=desc
        # v18: the Wikipedia excerpt is its own block with the credit CC BY-SA 4.0 asks for (article link, license link, "shortened")
        wk=next((l['url'] for l in au.get('links') or [] if 'wikipedia.org/wiki/' in l.get('url','')),None)
        wiki_block=''
        if au.get('extract') and au['extract'] not in desc:
            wt=urllib.parse.unquote(wk.split('/wiki/')[1]).replace('_',' ') if wk else au['name']
            wiki_block=('<blockquote class="extract"><p>'+E(au['extract']+('…' if len(au['extract'])>=595 else ''))+'</p></blockquote>'
              '<p class="small wiki-credit"><a href="/credits/#wiki-'+E(au['id'])+'" aria-label="Text credit: Wikipedia excerpt, CC BY-SA 4.0">Text credit</a></p>')  # rule 11: the full attribution is on /credits/
        works=''.join('<li>'+a(w['url'],w['title'],True)+'</li>' for w in au.get('works') or [] if w.get('url'))
        mine=[w for w in lib['works'] if w.get('authorId')==au['id']]
        iso_link=''
        au_guides=[e for e in guide['editions'] if e.get('aid')==au['id']]
        if au_guides:iso_link=('<h2>Edition guides</h2><ul>'+''.join('<li>'+a('/editions/'+e['id']+'/',e['t'])+'</li>' for e in au_guides)+'</ul>')+iso_link
        official=[]
        if au['id'] not in hosted_auth:
            wiki_block=''  # no Wikipedia excerpt; the Wikipedia link stays in More sources
            n_online=sum(1 for w in au.get('works') or [] if w.get('url'))
            intro='<p class="au-intro">'+E(AP.intro(au,eras.get(au.get('era'),''),len(au_guides),n_online))+'</p>'
            lib_html=('<h2>In our library (read at the source)</h2><ul>'+''.join('<li>'+a('/work/'+w['id']+'/',w['title'])+'</li>' for w in mine)+'</ul>') if mine else ''
            gd_html=''
            if au_guides:
                buys=0;li=[]
                for e in au_guides:
                    btn=[]
                    for pk in (e.get('picks') or []) if AP.AUTHOR_GUIDE_BOOKSHOP_BUTTONS and BSID else []:
                        if re.fullmatch(r'97[89]\d{10}',pk.get('isbn') or ''):
                            btn.append('<a class="buy-b bs" href="https://bookshop.org/a/'+BSID+'/'+pk['isbn']+'" target="_blank" rel="noopener sponsored">Bookshop.org: '+E(pk.get('lbl') or pk.get('tr') or e['t'])+(' ('+E(pk['pub'])+')' if pk.get('pub') else '')+'</a>')
                    buys+=len(btn)
                    li.append('<li>'+a('/editions/'+e['id']+'/',e['t'])+(': '+E(e['why']) if e.get('why') else '')+('<div class="buy">'+''.join(btn)+'</div>' if btn else '')+'</li>')
                gd_html='<h2>Edition guides</h2><ul>'+''.join(li)+'</ul>'+(DISCL if buys else '')
            official=AP.official(au,AX.get(au['id'],{}))
            of_html=('<h2>Official site, talks, and podcasts</h2><ul>'+''.join('<li>'+a(u,t,True)+'</li>' for t,u,k in official)+'</ul>') if official else ''
            body=head(eras.get(au.get('era'),'Catholic author'),au['name']+years(au),lede)+intro+AP.books_html(au,E,a)+lib_html+(('<h2>Works online</h2><ul>'+works+'</ul>') if works else '')+gd_html+of_html+'<p>'+a('/authors/','All authors')+'</p>'
        else:
          body=head(eras.get(au.get('era'),'Catholic author'),au['name']+years(au),lede)+wiki_block+AUTHOR_NOTES.get(au['id'],'')+(('<h2>Read here</h2><ul class="cover-list">'+''.join('<li>'+cover_img(hosted_ed(w),'list-cover',48)+a('/work/'+w['id']+'/',w['title'])+'</li>' for w in mine)+'</ul>') if mine else '')+(('<h2>Works online</h2><ul>'+works+'</ul>') if works else '')+iso_link+'<p>'+a('/authors/','All authors')+'</p>'
        if au['id'] in site_copy.author_art_all():body=body.replace('<div class="page-head">','<div class="page-head has-art">'+site_copy.author_art_figure(au['id']),1)  # data/author-art.json: an author with an approved painting opens on the split band
        if au['id'] in PE['authors']:body=body.replace('<p>'+a('/authors/','All authors')+'</p>',PE['authors'][au['id']]['html']+'<p>'+a('/authors/','All authors')+'</p>')  # affiliate preview: Browse TAN Books
        sa=saints_by_author.get(au['id'])
        if sa:body=body.replace('<p>'+a('/authors/','All authors')+'</p>','<h2>Saint</h2><p>'+E(s_facts(sa))+' '+a('/saints/','Saints & Hagiography')+'</p>'+profile_extra(sa)+cal_line(sa['id'])+prayer_cards.saint_block(sa['id'],'h3')+(lambda sh,ab:('<h2>Writings in shared volumes</h2><ul>'+sh+'</ul>' if sh else '')+('<h2>Read about this saint</h2><ul>'+ab+'</ul>' if ab else ''))(''.join('<li>'+a('/work/'+w+'/',libw[w]['title'])+'</li>' for w in sa.get('reading_room_works',[]) if w in libw and libw[w].get('authorId')!=au['id']),s_about(sa))+'<p>'+a('/authors/','All authors')+'</p>')
        # v17: facts already in the data (era, century, vocations from tags, Doctor of the Church) and the curated links
        era=eras.get(au.get('era'));tags=[TAGL[t] for t in au.get('tags',[]) if t in TAGL]
        facts=[]
        if era:facts.append('Era: '+era+(' ('+ORDINAL(au['century'])+' century)' if isinstance(au.get('century'),int) and au['century']>0 and au.get('era')!=ORDINAL(au['century'])+'-century' else '')+'.')  # v18.2: the century once
        if tags:facts.append(oxford(tags)[0].upper()+oxford(tags)[1:]+'.')
        if au.get('doctor'):facts.append('Doctor of the Church.')
        nv=name_variant(au)
        if nv:facts.append('Also known as '+nv+'.')
        # never isidore.co folder listings or raw files (rights rule 10): book pages and outside sites only
        shown={u for t,u,k in official}
        more=[a(l['url'],l['label'],True) for l in au.get('links') or [] if l.get('url') and l['url'] not in shown and not re.search(r'isidore\.co/(CalibreLibrary/|get/|calibre/get)',l['url'])]
        if au.get('qid'):more.append(a('https://www.wikidata.org/wiki/'+au['qid'],'Wikidata '+au['qid'],True))
        extra=('<h2>At a glance</h2><p>'+E(' '.join(facts))+'</p>' if facts else '')+(('<h2>More sources</h2><ul>'+''.join('<li>'+x+'</li>' for x in more)+'</ul>') if more else '')
        body=body.replace('<p>'+a('/authors/','All authors')+'</p>',extra+study_partner.contextual_cta('text_inline',prompt_kind='author',subject=au['name'])+'<p>'+a('/authors/','All authors')+' · '+a('/timeline/','Timeline')+(' · '+a('/doctors/','Doctors of the Church') if au.get('doctor') else '')+'</p>')
        body=crumb_html(('Authors','authors/'),(au['name'],''))+once_each(body)
        role=desc or au.get('wikiDesc') or ''
        # the page's own offer, in the words of what it shows: hosted titles, else the counts its intro lists (never invented)
        mine_t=[w['title'] for w in mine] if au['id'] in hosted_auth else []
        offer=()
        if mine_t:offer=(('Read here: '+oxford(mine_t[:2])+('' if len(mine_t)<=2 else ', and '+str(len(mine_t)-2)+' more')+'.','Read here: '+oxford(mine_t[:2])+'.','Read here: '+mine_t[0]+'.'),)
        else:
            oc=[x for x in ((len(au_guides),'edition guide','edition guides'),(sum(1 for w in au.get('works') or [] if w.get('url')),'work to read at outside sources','works to read at outside sources')) if x[0]]
            if oc:offer=(('Lists '+oxford([str(n)+' '+(o if n==1 else m) for n,o,m in oc])+'.','Lists '+str(oc[0][0])+' '+(oc[0][1] if oc[0][0]==1 else oc[0][2])+'.',str(oc[0][0])+' '+(oc[0][1] if oc[0][0]==1 else oc[0][2])+'.'),)
        d=fit([au['name']+years_plain(au)+':',(role.rstrip('.')+'.') if role else 'Catholic author.'],
              (('Also known as '+nv+'.',) if nv else ())+offer+(
               ((era+('' if not tags else ', '+oxford(tags))+'.',) if era else ((oxford(tags)[0].upper()+oxford(tags)[1:]+'.',) if tags else ())),
               ('Biography and links to read their works online.','Biography and works online.'))+DESC_EXTRA)
        person={'@context':'https://schema.org','@type':'Person','name':au['name'],'url':SITE+'author/'+au['id']+'/'}
        if role:person['description']=role
        if iso_year(au.get('born')) and au.get('dshow')!='Anonymous work':person['birthDate']=iso_year(au['born'])
        if iso_year(au.get('died')) and au.get('dshow')!='Anonymous work':person['deathDate']=iso_year(au['died'])
        same=author_same_as(au)
        if same:person['sameAs']=same
        a_title=au['name']+(' ('+nv+')' if nv and len(au['name']+nv)<=50 else '')  # the second name form, when the title stays short
        out['author/'+au['id']]=(a_title+' · Bibliotheca Catholica',d,body,[person,crumbs(('Authors','authors/'),(au['name'],'author/'+au['id']+'/'))])
    def work_related(w):
        r=[]
        for ed in guides_for.get(w['id'],[]):r.append('Edition guide: '+a('/editions/'+ed['id']+'/',ed['t']))
        for x in saints_for.get(w['id'],[]):
            h=s_href(x)
            if h!='/author/'+str(w.get('authorId'))+'/':r.append(('Author page: ' if h.startswith('/author/') else 'Saint: ')+a(h,x['name']))
        sa=same_author(w)
        if sa:r.append('More by '+E(w['author'])+': '+', '.join(a('/work/'+v['id']+'/',v['title']) for v in sa[:8]))
        if w['id'] in shelf_works:r.append(a('/saints/books/','The hagiography shelf'))
        if len(r)<2:  # few onward links: up to six other works of the same category, in library order
            cat=[v for v in lib['works'] if v['category']==w['category'] and v['id']!=w['id'] and v not in sa][:6]
            if cat:r.append('More in '+E(w['category'])+': '+', '.join(a('/work/'+v['id']+'/',v['title']) for v in cat))
        return ('<h2>Related</h2><ul>'+''.join('<li>'+x+'</li>' for x in r)+'</ul>') if r else ''
    RA={x:ra for ra in lib.get('relatedAuthors',[]) for x in ra['workIds']}  # work id -> related author (deep-link gaps)
    ra_badge=lambda ra:'<span class="ef-badge tradition-badge" title="'+E(ra['evidence'])+'">'+E(ra['badge']+' · '+ra['tradition'])+'</span>'
    related_authors(out,lib,ra_badge)
    def byline(w):
        if w.get('authorId') in auth_ids:return a('/author/'+w['authorId']+'/',w['author'])
        if w['id'] in RA:return a('/author/'+RA[w['id']]['id']+'/',w['author'])+' '+ra_badge(RA[w['id']])
        return E(w['author'])
    TPD=part_pages(out,lib,lambda w:(a('/author/'+w['authorId']+'/',w['author']) if w.get('authorId') in auth_ids else E(w['author'])),
                   lambda w:dict({'@type':'Person','name':w['author']},**({'url':SITE+'author/'+w['authorId']+'/'} if w.get('authorId') in auth_ids else {})))
    SUMMA=summa_pages(out,lib) if (ROOT/'data/summa.json').exists() else None
    SUMMA_ED={P['edition']:P for P in (SUMMA['parts'] if SUMMA else [])}
    for w in lib['works']:
        ed_li=lambda e:'<li>'+E(credits_page.display_label(e))+''.join(' · '+E(c['role'])+': '+E(c['name']) for c in e.get('contributors',[]) if 'translat' in c['role'].lower())+((' · '+E(e['retired']['reason'])) if e.get('retired') else (' · '+a('/#/read/'+w['id']+'/'+e['id'],'Read here')+(' · '+a('/summa/'+SUMMA_ED[e['id']]['slug']+'/','Questions & articles') if e['id'] in SUMMA_ED else '') if e.get('text') else ''))+(' · <a download href="'+E(epub_href(EPUBS[e['id']]))+'">EPUB (this edition)</a>'+(' · <a download href="'+E(EPUBS[e['id']]['pdf']['url'])+'">PDF (this edition)</a>' if EPUBS[e['id']].get('pdf') else '') if e['id'] in EPUBS else '')+R2L.edition_links(e['id'])+page_check_html(e)+'</li>'
        live_eds=[e for e in w['editions'] if not e.get('retired')];ret_eds=[e for e in w['editions'] if e.get('retired')]
        eds='<ul>'+''.join(ed_li(e) for e in live_eds)+'</ul>'+(('<details class="ed-details retired-editions"><summary>Earlier '+('edition' if len(ret_eds)==1 else 'editions')+', kept for reference</summary><ul>'+''.join(ed_li(e) for e in ret_eds)+'</ul></details>') if ret_eds else '')
        d=w.get('description') or (w['title']+' by '+w['author']+': free reading edition with source, credits, and rights notes.')
        hosted=any(e.get('text') and not e.get('retired') for e in w['editions'])
        by=byline(w)
        WAYS=reading_actions(w,PE,TPD.get(w['id'],{}).get('partD'))
        ra=RA.get(w['id']);ra_note=ra_note_html(ra,libw,True) if ra and w['id'] in ra.get('noteWorks',[]) else ''
        live_hosted=[e for e in live_eds if e.get('text')]
        trans_names=[]
        for e in live_hosted:
            for c in e.get('contributors',[]):
                if c.get('role')=='translator' and c.get('name'):
                    tn=person_name(re.sub(r'\s+',' ',c['name']).replace('\u2014',', ').replace('\u2013','-').strip())
                    if tn and tn not in trans_names:trans_names.append(tn)
        has_epub=any(e['id'] in EPUBS for e in live_hosted)
        has_latin=any((ROOT/'data/parallel'/(e['id']+'.json')).exists() for e in live_hosted) or (any(e.get('language')=='Latin' for e in live_hosted) and any(e.get('language')=='English' for e in live_hosted))
        answer_html=''
        if hosted:
            e0=live_hosted[0]
            clean_desc=re.sub(r'\s+',' ',d).replace('\u2014',', ').replace('\u2013','-').strip()
            ed_label=re.sub(r'\s+',' ',credits_page.display_label(e0) or e0['id']).replace('\u2014',', ').replace('\u2013','-').strip()
            lead=w['title']+' by '+w['author']+' is available to read free online at Bibliotheca Catholica in a verified public-domain edition ('+ed_label+')'
            if trans_names:lead+=', translated by '+oxford(trans_names)
            bits=[lead+'.']
            extras=[]
            if has_latin:extras.append('parallel Latin')
            if has_epub:extras.append('free EPUB download')
            if extras:bits.append('Includes '+oxford(extras)+'.')
            if clean_desc and clean_desc!=w['title']:bits.append(clean_desc.rstrip('.')+'.')
            answer_html='<p class="answer-summary">'+E(' '.join(bits))+'</p>'
        body=crumb_html(('The reading room','library/'),(w['title'],''))+head(w['category']+' · '+w['tradition'],w['title'],w['author']+'. '+d).replace('<div class="page-head">','<div class="page-head work-head has-cover'+(' has-art' if ('work-'+w['id']) in site_copy.PAGE_ART else '')+'">'+(site_copy.art_figure('work-'+w['id']) if ('work-'+w['id']) in site_copy.PAGE_ART else '')+cover_img(hosted_ed(w),'work-cover',220,False),1 if hosted else 0)+answer_html+(museum_editions.work_line(museum_editions.by_work()[w['id']]) if w['id'] in museum_editions.by_work() else '')+'<p>By '+by+'. '+('Not yet available online.' if w.get('status')=='not-yet-available' else E(str(len(live_eds))+(' edition' if len(live_eds)==1 else ' editions')+(', with a text you can read on this site.' if hosted else ', each linked at its source.')))+'</p>'+ra_note+work_about_html(w)+part_d_html(w,TPD.get(w['id'],{}).get('partD'),WAYS[0])+'<h2>Reading editions &amp; sources</h2>'+eds+WAYS[1]+(parts_list(w['id'],TPD[w['id']]) if w['id'] in TPD else '')+(summa_work_html(SUMMA) if SUMMA and w['id']==SUMMA['work'] else '')+series_html(w,lib,TPD)+work_related(w)+(study_partner.book_panel(w['id']) if w['id'] in study_partner.BOOK_WORKS else '')+'<p>'+a('/library/','The reading room')+' · '+a('/rights/','Rights badges')+'</p>'
        book={'@context':'https://schema.org','@type':'Book','name':w['title'],'url':SITE+'work/'+w['id']+'/','author':{'@type':'Person','name':w['author']},'description':d,'genre':w['category']}
        if w.get('authorId') in auth_ids:book['author']['url']=SITE+'author/'+w['authorId']+'/'
        au_same=author_same_as(HUBQ.get(w.get('authorId')))
        if au_same:book['author']['sameAs']=au_same  # Wikidata item + English Wikipedia URL where recorded
        if trans_names:book['translator']={'@type':'Person','name':trans_names[0]} if len(trans_names)==1 else [{'@type':'Person','name':t} for t in trans_names]
        elif w['id'] in RA:book['author']['url']=SITE+'author/'+RA[w['id']]['id']+'/'
        langs=sorted({e['language'] for e in w['editions'] if e.get('language')})
        if langs:book['inLanguage']=langs[0] if len(langs)==1 else langs
        if hosted:book['isAccessibleForFree']=True
        if live_hosted and edition_credit.kind(live_hosted[0]):book.update(edition_credit.jsonld(w,live_hosted[0]))  # creditText, publisher, isBasedOn, translator: credited editions only
        md=fit([w['title']+' by '+w['author']+':',d.rstrip('.')+'.'],(('Read it free online, with source and rights notes.','Read it free online.') if hosted else ('Editions and sources, with rights notes.','Editions and sources.'),)+DESC_EXTRA)
        if w['id']=='jerome-isaiah-prologue':
            body=body.replace('<h2>Reading editions &amp; sources</h2>',
                '<p>The Latin edition is the prologue only. No English translation published before 1931 is known. The second edition is an English translation made for this site with a language model; no person has reviewed it, so read it against the Latin beside it. The line <i lang="la">ignoratio Scripturarum, ignoratio Christi est</i> has a stable page at '+a('/work/jerome-isaiah-prologue/ignoratio-scripturarum/','/work/jerome-isaiah-prologue/ignoratio-scripturarum/')+'.</p>'
                +'<h2>Reading editions &amp; sources</h2>')
        if hosted:
            if has_latin and has_epub:w_tag='(Free Online, Parallel Latin & EPUB)'
            elif has_latin:w_tag='(Free Online, Parallel Latin)'
            elif has_epub:w_tag='(Free Online & EPUB)'
            else:w_tag='(Free Online)'
            w_title=w['title']+' by '+w['author']+' '+w_tag+' · Bibliotheca Catholica'
        else:
            w_title=w['title']+' · Bibliotheca Catholica'
        out['work/'+w['id']]=(w_title,md,body,[book,crumbs(('The reading room','library/'),(w['title'],'work/'+w['id']+'/'))])
    # Original-scan pages (R2, Round 8 Job B3): books not yet transcribed whose scan is uploaded and verified; none while the bucket is empty
    for it in R2L.scan_pages():
        sr=R2L.scan_page(it,'/work/'+it['workId']+'/' if it.get('workId') in libw else None)
        out[sr[0]]=(sr[1],sr[2],sr[3],[crumbs(('The reading room','library/'),(it['title'],sr[0]+'/'))],sr[5])
    # Stable Media URL for Jerome's line (a path, not a hash fragment: the app router would swallow a fragment).
    if 'jerome-isaiah-prologue' in libw:
        jw=libw['jerome-isaiah-prologue']; je=next(x for x in jw['editions'] if x.get('text'))
        quote='ignoratio Scripturarum, ignoratio Christi est'
        passage='Si enim juxta apostolum Paulum (II Cor. I, 24) Christus Dei virtus est, Deique sapientia; et qui nescit Scripturas, nescit Dei virtutem ejusque sapientiam: ignoratio Scripturarum, ignoratio Christi est.'
        jbody=(crumb_html(('The reading room','library/'),(jw['title'],'work/jerome-isaiah-prologue/'),(quote,''))
            +head('A line from Jerome',quote+'.','From the prologue to the Commentary on Isaiah, in the 1845 Migne Latin text.')
            +'<p>Jerome is writing to Eustochium at the opening of his commentary on Isaiah. After recalling Christ as the power and wisdom of God, he adds:</p>'
            +'<blockquote><p lang="la">'+E(passage)+'</p></blockquote>'
            # The English words are the hosted translation's own rendering of the last clause (data/texts/cc-pl24-1845-isaiah-prologue-en-r2.txt).
            +'<p>In English, the last clause reads “Ignorance of the Scriptures is ignorance of Christ.” This is from the site’s machine-assisted translation, which no person has reviewed.</p>'
            +'<p>The sentence stands in the '+a('/work/jerome-isaiah-prologue/','work page')+' and in the full prologue, which you can '+a('/#/read/'+jw['id']+'/'+je['id'],'read here')+'.</p>'
            +'<p>No English translation published before 1931 is known. An English translation made for this site with a language model, not reviewed by a person, can be '+a('/#/read/'+jw['id']+'/'+jw['editions'][-1]['id'],'read beside the Latin')+'.</p>'
            +'<p>'+a('/work/jerome-isaiah-prologue/','Commentary on Isaiah, Prologue')+' · '+a('/library/','The reading room')+'</p>')
        jd=fit([quote+".","A line from the prologue to Jerome's Commentary on Isaiah, in the 1845 Migne Latin text."],(("Read the Latin sentence in context, with a link to the full prologue.","The Latin sentence, with a link to the full prologue."),))
        out['work/jerome-isaiah-prologue/ignoratio-scripturarum']=(quote+' · Bibliotheca Catholica',jd,jbody,[crumbs(('The reading room','library/'),(jw['title'],'work/jerome-isaiah-prologue/'),(quote,'work/jerome-isaiah-prologue/ignoratio-scripturarum/'))])
    def ed_related(ed):
        r=[]
        if ed.get('aid') in auth_ids:r.append('Author: '+a('/author/'+ed['aid']+'/',ed.get('a') or ed['aid']))
        for wid in ed.get('workIds') or []:
            if wid in libw:r.append('In the reading room: '+a('/work/'+wid+'/',libw[wid]['title']))
        return ('<h2>Related</h2><ul>'+''.join('<li>'+x+'</li>' for x in r)+'</ul>') if r else ''
    def ed_read_here(ed):
        """Our own hosted copy first (mirrors guideCopies() in app.js): workIds and hostedIds works with a text, or the Scripture shelf."""
        h=''
        if ed.get('hostedShelf'):
            h+='<p class="dl-row"><a class="btn" href="/#/library/'+urllib.parse.quote(ed['hostedShelf'])+'">Read here</a> Douay-Rheims Bible, each book listed on the '+E(ed['hostedShelf'])+' shelf</p>'
        for wid in (ed.get('workIds') or [])+(ed.get('hostedIds') or []):
            e=hosted_ed(libw[wid]) if wid in libw else None
            if e:h+='<p class="dl-row"><a class="btn" href="/#/read/'+wid+'/'+e['id']+'">Read here</a> '+a('/work/'+wid+'/',libw[wid]['title'])+'</p>'
        return h
    for ed in guide['editions']:
        # affiliate preview (2026-11-09): a Bookshop.org link for each pick with a verified ISBN-13 (never an ebook pick), then the disclosure
        isbn_ok=lambda p:p.get('access')!='ebook' and bool(re.fullmatch(r'97[89]\d{10}',p.get('isbn') or ''))
        bs=lambda p:bool(BSID) and isbn_ok(p)
        picks=''.join('<li><b>'+E(p.get('lbl',''))+':</b> '+E(p.get('tr',''))+(' ('+E(p['pub'])+')' if p.get('pub') else '')+(' ISBN '+p['isbn']+'.' if isbn_ok(p) else '')+(' <a class="buy-b bs" href="https://bookshop.org/a/'+BSID+'/'+p['isbn']+'" target="_blank" rel="noopener sponsored">Bookshop.org</a>' if bs(p) else '')+'</li>' for p in ed.get('picks',[]))
        body=head('Editions & Translations · '+ed.get('cat',''),ed['t'],(ed.get('a')+'. ' if ed.get('a') else '')+ed.get('why',''))+ed_read_here(ed)+'<ol class="ed-picks">'+picks+'</ol>'+(PE['disclosure'] if any(bs(p) for p in ed.get('picks',[])) else '')+('<p>Also good: '+E(ed['alt'])+'</p>' if ed.get('alt') else '')+ed_related(ed)+'<p>'+a('/editions/','All edition guides')+'</p>'
        body=crumb_html(('Editions & Translations','editions/'),(ed['t'],''))+body
        md=fit(['Which edition of '+ed['t']+(' by '+ed['a'] if ed.get('a') else '')+' to read:',ed.get('why','').rstrip('.')+'.'],(('Recommended translations, free texts, and print copies.','Translations, free texts, and print copies.','Translations compared.'),('Compare translations at Bibliotheca Catholica.','At Bibliotheca Catholica.')))
        out['editions/'+ed['id']]=(ed['t']+': Editions & Translations · Bibliotheca Catholica',md,body,[crumbs(('Editions & Translations','editions/'),(ed['t'],'editions/'+ed['id']+'/'))])
    for L in []:  # Reading Lists left on December 30, 2026: the strongest are shelves in the Reading Room (data/library.json "guided"); old addresses redirect (_redirects)
        items=''.join('<li>'+list_item_title(i,gid,libw)+(': '+E(i['b']) if i.get('b') else '')+'</li>' for i in L['items'])
        if L.get('season'):
            # Reading paths for the liturgical seasons (tools/seasonal_paths.py, docs/READING-GUIDES.md): hosted texts in a suggested
            # order, the season's next dates (this page is rebuilt on every deploy), where to begin, and the other seasons.
            wl=seasonal_paths.when_line(L)
            body=(site_copy.with_art('season-'+L['id'],head('A reading path for the season',L['t'],L.get('sub',''))).replace('<div class="page-head">','<div class="page-head season-head">',1).replace('<div class="page-head has-art">','<div class="page-head has-art season-head">',1)
              +('<p class="season-when">'+E(wl)+'</p>' if wl else '')+(site_copy.season_plate(L['id']) if L['id'] in site_copy.SEASON_PLATE else '')+'<p class="season-start">'+E(L['start'])+'</p>'
              +'<ol class="season-path">'+''.join('<li><span class="season-t">'+', '.join(a('/work/'+w['id']+'/',w['title'])+('' if w['author'].startswith('Douay-Rheims') else ', '+E(w['author'])) for w in [libw[x] for x in i['workIds']])+'</span>: <span class="season-b">'+E(i['b'])+'</span></li>' for i in L['items'])+'</ol>'
              +''.join('<p class="season-see">'+a('/'+r+'/',t)+'</p>' for r,t in L.get('see') or [])
              +'<p class="season-nav">'+' · '.join(E(x['t']) if x is L else a('/reading/'+x['id']+'/',x['t']) for x in guide['lists'] if x.get('season'))+'</p>'
              +'<p>'+a('/reading/','All reading lists')+'</p>')
            md=fit(['Reading for '+L['t']+':',L.get('sub','').rstrip('.')+'.'],((str(len(L['items']))+' books to read free online, in a suggested order.',str(len(L['items']))+' books to read free online.'),)+DESC_EXTRA)
            out['reading/'+L['id']]=(L['t']+': a reading path for the season · Bibliotheca Catholica',md,crumb_html(('Reading Lists','reading/'),(L['t'],''))+body,[crumbs(('Reading Lists','reading/'),(L['t'],'reading/'+L['id']+'/'))])
            continue
        body=head('Reading list',L['t'],L.get('sub',''))+'<ol>'+items+'</ol>'+study_partner.contextual_cta('reading_guide_box',prompt_kind='reading',subject=L['t'])+'<p>'+a('/reading/','All reading lists')+'</p>'
        md=fit([L['t']+', a Catholic reading list:',L.get('sub','').rstrip('.')+'.'],((str(len(L['items']))+' books, with edition guides and free texts.',str(len(L['items']))+' books.'),)+DESC_EXTRA)
        out['reading/'+L['id']]=(L['t']+' · Reading Lists · Bibliotheca Catholica',md,crumb_html(('Reading Lists','reading/'),(L['t'],''))+body,[crumbs(('Reading Lists','reading/'),(L['t'],'reading/'+L['id']+'/'))])
    # v20 dated reading plans (data/reading-plans.json from tools/build_reading_plans.py); see docs/READING-GUIDES.md
    for P in plans:
        out['reading/'+P['id']]=(P['t']+' '+str(P['year'])+': a daily reading plan · Bibliotheca Catholica',PLAN_DESC[P['id']],plan_html(P),[crumbs(('The reading room','library/'),(P['t'],'reading/'+P['id']+'/'))])
    SAINT_ART=json.loads((ROOT/'data/saints-art.json').read_text())
    for x in saints:
        if x['tier']==1 and x['id'] not in SAINT_ART:continue  # writers' pages are their author pages, unless the saint has the painted page (data/saints-art.json)
        L=[]
        if x.get('catholic_encyclopedia'):L.append(a(x['catholic_encyclopedia']['url'],'Catholic Encyclopedia (New Advent)',True))
        if x['feasts']['vatican_news']:L.append(a(x['feasts']['vatican_news'][0]['source_url'],'Vatican News',True))
        if x.get('wikipedia'):L.append(a(x['wikipedia'],'Wikipedia',True))
        L.append(a(x['wikidata'],'Wikidata '+x['qid'],True))
        rw=''.join('<li>'+a('/work/'+w+'/',libw[w]['title'])+'</li>' for w in x.get('reading_room_works',[]) if w in libw)
        ws=s_about(x)
        body=head(s_status(x)+(' · '+s_years(x) if s_years(x) else ''),x['name'],s_facts(x))
        if x['id'] not in SAINT_ART:body=body.replace('<div class="page-head">','<div class="page-head has-art plain-band">',1)  # the simple saint look opens on the plain band; painted saints keep their own page
        body+=profile_extra(x)+'<p>'+' · '.join(L)+'</p>'+cal_line(x['id'])+('<h2>Read here</h2><ul>'+rw+'</ul>' if rw else '')+prayer_cards.saint_block(x['id'])+('<h2>Read about this saint</h2><ul>'+ws+'</ul>' if ws else '')+'<p>'+a('/saints/','Saints & Hagiography')+'</p>'
        d=s_desc(x,[libw[w]['title'] for w in x.get('reading_room_works',[]) if w in libw],[libw[w]['title'] for w in x.get('works_about',[]) if w in libw])
        out['saints/'+x['id']]=(x['name']+' · Saints · Bibliotheca Catholica',d,crumb_html(('Saints & Hagiography','saints/'),(x['name'],''))+body,[j for j in (saint_ld(x),crumbs(('Saints & Hagiography','saints/'),(x['name'],'saints/'+x['id']+'/'))) if j])
    sh=''.join('<li>'+a(b['url'],b['title'],True)+' by '+E(b['author'])+'; '+E(b['edition'] or b['imprint'])+(' (novel)' if b.get('fiction') else '')+'</li>' for b in SD['shelf'])
    out['saints/books']=('The hagiography shelf · Saints · Bibliotheca Catholica','Public-domain lives of the saints, with editions and rights checked: Butler, Baring-Gould, the Golden Legend, the Little Flowers of St. Francis, and more.',head('Saints & Hagiography','The hagiography shelf','Public-domain lives of the saints, each with its edition, imprint, and rights evidence.')+'<ul>'+sh+'</ul>'+site_copy.acta_source()+'<p>'+a('/saints/','Saints & Hagiography')+'</p>',[crumbs(('Saints & Hagiography','saints/'),('The hagiography shelf','saints/books/'))])
    out['saints/about']=('Saints: sources and method · Bibliotheca Catholica','Where the Bibliotheca Catholica saints guide gets its facts, how feast dates are labelled by source, and what the CatholicSaints.Info links mean.',head('Saints & Hagiography','Sources & method','Every fact links its source. Feast dates are labelled by where they come from: Vatican News “Saint of the day”, the General Roman Calendar where it has been checked against the Missal, and other calendars recorded in Wikidata.')+'<p>'+a('/saints/','Saints & Hagiography')+'</p>',[crumbs(('Saints & Hagiography','saints/'),('Sources & method','saints/about/'))])
    if CAL is not None:
        CAL_N={}
        for md in SC.ALL_DAYS:
            t,dc,body,CAL_N[md]=SC.day_page(md,SC.merged_day(md,CAL,saints,s_href),a)
            out['saints/calendar/'+md]=(t,fit([dc,'One list of the saints kept on this day, with short facts and a note where calendars disagree.'],DESC_EXTRA),crumb_html(('Saints & Hagiography','saints/'),(SC.fmt_day(md),''))+body,[crumbs(('Saints & Hagiography','saints/'),(SC.fmt_day(md),'saints/calendar/'+md+'/'))])
        cal_body=site_copy.with_art('saints-calendar',head('Sancti · the calendar','Saints calendar','Saints, blesseds, and feasts for every day of the year.'))+study_partner.calendar_mention()+SC.months_html(CAL_N,a)+'<p>'+a('/saints/','Saints & Hagiography')+' · '+a('/saints/about/','Sources & method')+' · '+a('/resources/','Resources')+'</p>'
        out['saints/calendar']=('Saints calendar · Bibliotheca Catholica','The full-year saints calendar at Bibliotheca Catholica: every day of the year, with short facts and a note wherever calendars disagree.',crumb_html(('Saints & Hagiography','saints/'),('Calendar',''))+cal_body,[crumbs(('Saints & Hagiography','saints/'),('Calendar','saints/calendar/'))])
    for k,(t,d) in SECTIONS.items():
        extra=''
        if k in('scripture','magisterium','resources','prayers'):
            rows=[r for r in hub['resources'] if r['section']==k]
            friends=''.join(site_copy.friends_card(r) for r in rows if r['category']=='Friends of the library') if k=='resources' else ''
            if k=='resources':rows=[r for r in rows if r['category']!='Friends of the library']
            if k in('prayers','resources'):  # Pray audit (2026-11-30): one heading per category, as in the app, not one long list of links
                cats=list(dict.fromkeys(r['category'] for r in rows))
                extra=''.join('<h2>'+E(c)+'</h2><ul>'+''.join(resource_li(r) for r in rows if r['category']==c)+'</ul>' for c in cats)
            elif k=='magisterium':extra=council_subjects.hosted_documents_html(lib)  # Church Documents: the documents we host, no outside links (Micah, Dec 30)
            else:extra='<ul>'+''.join(resource_li(r, ask=(k=='magisterium')) for r in rows)+'</ul>'
            if k=='prayers':extra=saint_prayers.LANDING+'<p>For today’s Mass readings in the current lectionary, the Hours, or a parish near you, see '+a('/resources/','Resources')+'.</p>'
            if k=='resources':
                from library_desk import magisterium_html
                extra=friends+extra+magisterium_html()+site_copy.references_saints_credit()
        if k=='magisterium':extra+=study_partner.panel('magisterium')+site_copy.GUIDES_LINE  # below the free resources (rule 7, 2026-11-19); the research guides (December 21, 2026)
        if k=='scripture':
            extra=('<section class="panel"><h2>Hosted Patristic &amp; Classic Commentaries</h2><ul>'
                +'<li>'+a('/work/catena-aurea-luke/','Catena Aurea on St. Luke (Part I)')+' by St. Thomas Aquinas</li>'
                +'<li>'+a('/work/catena-aurea-john-part-1/','Catena Aurea on St. John (Part I)')+' and '+a('/work/catena-aurea-john-part-2/','Part II')+' by St. Thomas Aquinas</li>'
                +'<li>'+a('/work/on-christian-doctrine/','On Christian Doctrine')+' by St. Augustine of Hippo</li>'
                +'<li>'+a('/work/jerome-isaiah-prologue/','Commentary on Isaiah, Prologue')+' by St. Jerome (parallel Latin and English)</li>'
                +'<li>The whole Douay-Rheims Bible is hosted here, one book at a time (all 73 are in the reading room under Scripture). Four to begin with: '+a('/work/book-of-wisdom-douay-rheims/','Wisdom')+', '+a('/work/ecclesiasticus-douay-rheims/','Ecclesiasticus')+', '+a('/work/book-of-job-douay-rheims/','Job')+', and '+a('/work/book-of-proverbs-douay-rheims/','Proverbs')+'</li>'
                +'<li>'+a('/guides/scripture-and-tradition/','Scripture and Tradition in the Church Fathers and Councils')+' (topic hub)</li>'
                +'</ul></section>')+extra
        if k=='timeline':
            extra='<p>Authors are placed by their principal-work century; additional saints use sourced life dates. Undated and legendary figures remain outside the dated sequence. Writings by a person and biographies about them are listed separately in the interactive timeline.</p><p>'+a('/saints/','Saints & Hagiography')+' · '+a('/library/','Reading room')+'</p>'
            for au in sorted(authors,key=lambda x:(x.get('century') or 999,x['name'])):
                mine=[w for w in lib['works'] if w.get('authorId')==au['id']]
                sa=saints_by_author.get(au['id'])
                extra+='<h2>'+(E(au['name']) if au['id'] in FOLD else a('/author/'+au['id']+'/',au['name']))+'</h2><p>'+E(str(au.get('century','Unplaced'))+' century · principal work')+(' · '+E(s_status(sa)) if sa else '')+'</p>'
                if mine:extra+='<ul>'+''.join('<li>'+a('/work/'+w['id']+'/',w['title'])+'</li>' for w in mine)+'</ul>'
            extra+='<h2>Additional saints and traditional figures</h2><ul>'+''.join('<li>'+a(s_href(x),x['name'])+', '+E(s_status(x))+(' · '+E(s_flag(x)) if s_flag(x) else '')+'</li>' for x in saints if not x.get('author_id') and x['id'] not in skip_auth)+'</ul>'
        elif k=='related':extra='<h2>Writers with their own pages</h2><ul>'+''.join('<li>'+a('/author/'+ra['id']+'/',ra['name']+' ('+str(ra['born'])+'–'+str(ra['died'])+')')+' · '+E(ra['badge']+' · '+ra['tradition'])+'</li>' for ra in lib.get('relatedAuthors',[]))+'</ul>'
        elif k=='authors':extra='<ul>'+''.join('<li'+(' id="'+E(x['id'])+'"' if x['id'] in FOLD else '')+'>'+(E(x['name']+years(x))+(' '+E(x.get('desc') or '') if x.get('desc') else '') if x['id'] in FOLD else a('/author/'+x['id']+'/',x['name']+years(x)))+'</li>' for x in authors)+'</ul>'
        elif k=='library':extra='<h2>All works in the reading room</h2><ul>'+''.join('<li>'+a('/work/'+w['id']+'/',w['title'])+' by '+E(w['author'])+(' <span class="small muted">· hosted here</span>' if any(e.get('text') and not e.get('retired') for e in w['editions']) else '')+'</li>' for w in lib['works'])+'</ul>'
        elif k=='editions':extra='<ul>'+''.join('<li>'+a('/editions/'+e['id']+'/',e['t'])+'</li>' for e in guide['editions'])+'</ul>'
        elif k=='saints':extra=site_copy.SAINTS_TODAY+prayer_cards.LANDING_LINE+saints_wall.html(json.loads((ROOT/'data/saints-wall.json').read_text())['tiles'],{x['id']:x['name'] for x in saints},lambda i:s_href({x['id']:x for x in saints}[i]))+'<ul class="saint-list">'+''.join('<li class="saint-row">'+s_thumb(x)+a(s_href(x),x['name'])+', '+E(s_status(x))+(' · Vatican News: '+E(s_vn(x)) if x['feasts']['vatican_news'] else '')+(' · '+E(s_flag(x)) if s_flag(x) else '')+'</li>' for x in sorted(saints,key=s_sort))+'</ul>'+(SC.months_html(CAL_N,a) if CAL is not None else '')+'<p>'+a('/saints/books/','The hagiography shelf')+' · '+a('/saints/about/','Sources & method')+'</p>'
        elif k=='reading':
            # The Advent plan is listed first through December 24, 2026, then last as a past plan (dated blocks, tools/site_copy.py).
            plan_ul='<ul>'+''.join('<li>'+a('/reading/'+P['id']+'/',P['t']+' ('+str(len(P['days']))+' days, '+PLAN_SPAN(P)+')')+'</li>' for P in plans)+'</ul>'
            extra=site_copy.seasonal('',site_copy.ADVENT_UNTIL,'section','','<h2>Reading plans</h2>'+plan_ul)+'<h2>Reading by season</h2><ul>'+''.join('<li>'+a('/reading/'+L['id']+'/',L['t'])+': '+E(L['sub'])+'</li>' for L in guide['lists'] if L.get('season'))+'</ul><h2>Reading lists</h2><ul>'+''.join('<li>'+a('/reading/'+L['id']+'/',L['t'])+'</li>' for L in guide['lists'] if not L.get('season'))+'</ul>'+site_copy.seasonal(site_copy.LENT_FROM,'','section','','<h2>Past reading plans</h2>'+plan_ul)
        elif k=='doctors':extra='<ul>'+''.join('<li>'+a('/author/'+x['id']+'/',x['name']+years(x))+'</li>' for x in authors if x.get('doctor'))+'</ul>'
        elif k=='support':
            extra=('<div class="sup-grid">'
                   '<div class="sup-card"><h2>Donate with PayPal</h2><p>Give once, or set up a monthly gift that keeps the library growing.</p><a class="btn sup-btn sup-pp" data-support="paypal" href="https://www.paypal.com/donate/?hosted_button_id=D48R9YU7SH43A" target="_blank" rel="noopener">Donate with PayPal</a><p class="small muted">Choose one-time or monthly on the PayPal page.</p></div>'
                   '<div class="sup-card"><h2>Buy Me a Coffee</h2><p>A small one-time gift, or a monthly membership, through Buy Me a Coffee.</p><a class="btn ghost sup-btn" data-support="bmc" href="https://buymeacoffee.com/bibliothecacatholica" target="_blank" rel="noopener">Give on Buy Me a Coffee</a><p class="small muted">Payments are handled on the Buy Me a Coffee page.</p></div>'
                   '</div>'
                   '<p class="small muted sup-fine">Bibliotheca Catholica is an independent project. Payments are handled by PayPal and Buy Me a Coffee, and we never see your card details. Our only website is bibliothecacatholica.com, and we are not affiliated with lookalike domains or other projects of a similar name.</p>')
        if k in study_partner.ASK_ROUTES and k!='home':
            extra=(extra or '')+study_partner.ask_block(k)
        intro='<p class="section-intro">'+E(INTRO[k])+'</p>' if k in INTRO else ''
        if k=='library':intro='<p class="section-intro lib-counts">'+E(library_counts(counts))+'</p>'+intro+'<p class="section-intro lib-classics">Looking for the writers the Church read? See '+a('/classics/','the classics shelf')+'.</p>'
        if k=='magisterium':intro='<h2 class="cd-head-h">The teachings</h2>'+council_subjects.teaching_cards()+'<h2 class="cd-head-h">The councils</h2>'+councils_page.MAGISTERIUM_LINK+'<h2 class="cd-head-h">The documents we host</h2>'  # the four teachings as painted arches, then the councils, then the documents we host (Micah, Dec 30)
        hd=d
        if k=='reading':  # painted opening (December 23, 2026): a one-sentence lede under the title, the fuller description follows the opening
            hd='Choose a path, start with one book, and follow its reading links.';intro='<p class="section-intro">'+E(d)+'</p>'+intro
        out[k]=(t+' · Bibliotheca Catholica',fit([d],DESC_EXTRA),(council_subjects.landing_hero(t,hd) if k=='magisterium' else site_copy.with_art(k,head('Bibliotheca Catholica',t,hd)))+intro+extra,[crumbs((t,k+'/'))])
    # /data/: a Dataset record for the CC0 open data (December 21, 2026), from data/open/manifest.json, so search engines
    # can list the downloads; the page itself stays the same.
    om=ROOT/'data/open/manifest.json'
    if om.exists() and 'data' in out:
        M=json.loads(om.read_text());dist=[]
        for x in M.get('datasets',[]):
            for fmt,mime in (('json','application/json'),('csv','text/csv')):
                if x.get(fmt):dist.append({'@type':'DataDownload','name':x['name']+'.'+fmt,'encodingFormat':mime,'contentUrl':SITE+x[fmt]})
        dset={'@context':'https://schema.org','@type':'Dataset','name':M.get('title','Bibliotheca Catholica open data'),'description':INTRO['data'],
              'url':SITE+'data/','license':'https://creativecommons.org/publicdomain/zero/1.0/','isAccessibleForFree':True,
              'creator':{'@id':SITE+'#organization'},'publisher':{'@id':SITE+'#organization'},'distribution':dist}
        if M.get('generated'):dset['dateModified']=M['generated']
        t,d,b,lds=out['data'][:4];out['data']=(t,d,b,list(lds)+[dset])+tuple(out['data'][4:])
    if flags.get('policy_html'):
        out['policy']=('Fidelity & Editorial Policy · Bibliotheca Catholica','Bibliotheca Catholica is faithful to the Magisterium. Listing is not endorsement; flagged records carry calm context notes. Privacy and how to report a concern.',flags['policy_html'],[crumbs(('Fidelity & Editorial Policy','policy/'))])
    # v16 rights pages: same HTML as the app (data/rights-pages.js, written by tools/build_rights.py from tools/rights_pages.py)
    rp=json.loads((ROOT/'data/rights-pages.js').read_text().strip()[len('window.RIGHTS_PAGES='):-1])
    out['rights']=('Rights & Permissions · Bibliotheca Catholica','What the five Bibliotheca Catholica rights badges mean, how each status is decided, and when downloads are shown. Not legal advice.',rp['rights'],[crumbs(('Rights & Permissions','rights/'))])
    out['takedown']=('Takedown requests · Bibliotheca Catholica','How a rights holder can ask Bibliotheca Catholica to remove a text, a link, or a record’s file links, and how to send a counter-notice. Not legal advice.',rp['takedown'],[crumbs(('Takedown requests','takedown/'))])
    out['credits']=('Sources and credits · Bibliotheca Catholica','Where every hosted book, portrait, and Wikipedia excerpt at Bibliotheca Catholica comes from: rights basis, evidence, source records, checksums, and credits.',credits_page.page_html(lib,hub,site_copy.HERO_CREDIT),[crumbs(('Sources and credits','credits/'))])
    # Museum Editions preview (tools/museum_editions.py, data/museum-editions.json): static pages only
    mlibw={w['id']:w for w in lib['works']}
    if museum_editions.load():
        out['museum-editions']=('Museum Editions · Bibliotheca Catholica','A small, curated line of hosted Catholic texts, each with a cover from a museum painting (one exception is noted), a title page, and a free printable card.',museum_editions.index_page(mlibw),[crumbs(('Museum Editions','museum-editions/'))])
        for m in museum_editions.load():
            mw=mlibw[m['workId']]
            ah=m['art']['holder'].split(',')[0]
            mdesc=next((c for c in (mw['title']+' by '+mw['author']+': the same text with a cover from '+m['art']['title']+' ('+ah+'), a title page, and a free printable card.',
                mw['title']+': the same text with a cover from '+m['art']['title']+' ('+ah+'), a title page, and a free printable card.',
                mw['title']+': the same text with a museum cover from '+ah+', a title page, and a free printable card.',
                mw['title']+': the same text with a museum cover, a title page, and a free printable card.') if 120<=len(c)<=160),mw['title']+': the same text with a museum cover, a title page, and a free printable card from open-access art.')
            if m['art'].get('unsourced'):mdesc=mw['title']+' by '+mw['author']+': the same text with a cover picture whose artist is unknown, a museum plate, a title page, and a free printable card.'
            out['museum-editions/'+m['workId']]=(mw['title']+' (Museum edition) · Bibliotheca Catholica',mdesc,museum_editions.edition_page(m,mw),[crumbs(('Museum Editions','museum-editions/'),(mw['title'],'museum-editions/'+m['workId']+'/'))])
    # Prayer cards (tools/prayer_cards.py, data/prayer-cards.json): static page only
    if prayer_cards.load():
        out['prayer-cards']=('Prayer cards: pray with the saints · Bibliotheca Catholica','Free printable prayer cards for the saints: a museum painting on the front and a short prayer, copied exactly from a named source, on the back.',prayer_cards.index_page({w['id']:w for w in lib['works']}),[crumbs(('Prayer cards','prayer-cards/'))])
    # Paintings brought to light (tools/forgotten_paintings.py, data/forgotten-paintings.json): static page only
    _fpbad=forgotten_paintings.validate()
    if _fpbad:raise SystemExit('forgotten paintings: '+'; '.join(_fpbad))
    out['paintings-brought-to-light']=('Paintings brought to light: little-known sacred paintings · Bibliotheca Catholica','Little-known sacred paintings from small churches, private collections and overlooked museums, shown full size with painter, holder and license.',forgotten_paintings.index_page(),[crumbs(('Paintings brought to light','paintings-brought-to-light/'))])
    if saint_prayers.load():
        saint_prayers.validate({w['id']:w for w in lib['works']},{c['id'] for c in prayer_cards.load()})
        out['prayers-of-the-saints']=('Prayers of the saints, by the moment you need them · Bibliotheca Catholica','Prayers of the saints gathered by the moment you need them, each copied exactly from a named printing, with an honest note on whether the saint wrote it.',saint_prayers.index_page(prayer_cards.load()),[crumbs(('Prayers of the saints','prayers-of-the-saints/'))])
    out['licensing']=('Licensing & credits · Bibliotheca Catholica','How Bibliotheca Catholica is licensed: code AGPL, open data CC0, site writing CC BY 4.0, texts public domain in the US, plus Wikipedia and portrait credits.',rp['licensing'],[crumbs(('Licensing & credits','licensing/'))])
    # Steering C (2026-11-03) help guides: same HTML as the app (data/guides.js, written by tools/build_guides.py from tools/guide_pages.py)
    gj=json.loads((ROOT/'data/guides.js').read_text().strip()[len('window.GUIDES='):-1]);sys.path.insert(0,str(ROOT/'tools'));import guide_pages
    for k,g in gj.items():
        out['guides/'+k]=(g['title']+' · Bibliotheca Catholica',guide_pages.PAGES[k]['desc'],g['html'],list(guide_pages.PAGES[k].get('jsonld') or [])+[crumbs((g['title'],'guides/'+k+'/'))])
    # v19 Rites & Liturgy: same HTML as the app (data/rites.js, written by tools/build_rites.py from tools/rites_pages.py),
    # with the map inlined and shaded for the default layer so the pages work without JavaScript
    sys.path.insert(0,str(ROOT/'tools'));import rites_pages
    rj=json.loads((ROOT/'data/rites.js').read_text().strip()[len('window.RITES_DATA='):-1])
    for k,pg in rj['pages'].items():
        route='rites/'+k if k else 'rites'
        cr=[('Rites & Liturgy','rites/')]+([(pg['h1'] if k!='sources' else 'Sources and method',route+'/')] if k else [])
        out[route]=(pg['title']+' · Bibliotheca Catholica',pg['desc'],rites_pages.expand(pg['html'],rj),[crumbs(*cr)])
    out['classics']=(classics_page.TITLE+' · Bibliotheca Catholica',classics_page.DESC,site_copy.with_art('classics',classics_page.head()+classics_page.shelf()),[crumbs((classics_page.TITLE,'classics/'))])
    out['disclosure']=(site_copy.DISCLOSURE_TITLE+' · Bibliotheca Catholica',site_copy.DISCLOSURE_DESC,disclosure_html(),[crumbs((site_copy.DISCLOSURE_TITLE,'disclosure/'))])
    out['about']=('About the library · Bibliotheca Catholica','About Bibliotheca Catholica: what the free Catholic library holds, where its texts come from, the hosting rule, rights badges, editorial policy, and goals.',site_copy.about_page(counts),[crumbs(('About the library','about/'))])
    out['about/magisterium-ai']=('Why we use Magisterium AI · Bibliotheca Catholica','Why Bibliotheca Catholica links to Magisterium AI, that we are independent and not endorsed, and that answers should be checked against the sources.',crumb_html(('About the library','about/'),('Why we use Magisterium AI',''))+study_partner.why_page(),[crumbs(('About the library','about/'),('Why we use Magisterium AI','about/magisterium-ai/'))])
    directory=head('Find a text','Search and browse the library','Use the search box for interactive results. Without JavaScript, browse the titles and authors below, or use your browser’s Find command.')
    directory+='<h2>Selected reading editions</h2><ul class="search-browse">'+''.join('<li>'+a('/work/'+w['id']+'/',w['title'])+' by '+E(w['author'])+'</li>' for w in sorted(lib['works'],key=lambda w:w['title'].casefold()))+'</ul>'
    directory+='<h2>Authors</h2><ul class="search-browse">'+''.join('<li>'+(E(au['name']) if au['id'] in FOLD else a('/author/'+au['id']+'/',au['name']))+'</li>' for au in sorted(authors,key=lambda au:au['name'].casefold()))+'</ul>'
    directory+='<p>'+a('/saints/','Saints & Hagiography')+' · '+a('/editions/','Editions & Translations')+' · '+a('/library/','The reading room')+'</p>'
    out['councils']=(councils_page.TITLE+' · Bibliotheca Catholica',councils_page.DESC,crumb_html(('Church Documents','magisterium/'),(councils_page.TITLE,''))+councils_page.body(lib)+study_partner.panel('councils'),[crumbs(('Church Documents','magisterium/'),(councils_page.TITLE,'councils/'))])
    out['councils/subjects']=(council_subjects.TITLE+' · Bibliotheca Catholica',council_subjects.DESC,crumb_html(('Church Documents','magisterium/'),('The Ecumenical Councils','councils/'),(council_subjects.TITLE,''))+council_subjects.body(),[crumbs(('Church Documents','magisterium/'),('The Ecumenical Councils','councils/'),(council_subjects.TITLE,'councils/subjects/'))])
    for _pg in council_subjects.page_ids():
        _m=council_subjects.page_meta(_pg)
        out['magisterium/'+_pg]=(_m['title']+' · Church Documents · Bibliotheca Catholica',_m['desc'],crumb_html(('Church Documents','magisterium/'),(_m['title'],''))+council_subjects.page_body(_pg),[crumbs(('Church Documents','magisterium/'),(_m['title'],'magisterium/'+_pg+'/'))])
    # Search inside the hosted texts (scripts/text-search.js; the index is data/search/ from tools/build_text_search.py).
    n_ed=sum(1 for w in lib['works'] for e in w['editions'] if e.get('text') and not e.get('retired'))
    ts=(head('Search the reading room','Search inside the texts','Find a word or phrase in the '+str(n_ed)+' editions hosted here. Put a phrase in quotation marks to find it exactly. Each result opens the book at that paragraph.')
        +'<form class="ts-form" id="ts-form" role="search" action="/search-texts/" method="get"><label for="ts-q">Words or a phrase</label>'
        +'<div class="toolbar"><input type="search" id="ts-q" name="q" maxlength="200" autocomplete="off" spellcheck="false"><button class="btn" type="submit">Search</button></div></form>'
        +'<noscript><p class="callout">Searching inside the texts needs JavaScript. Without it, open a book and use your browser’s Find command, or browse the '+a('/search/','title and author directory')+'.</p></noscript>'
        +'<p class="result-meta" id="ts-meta" role="status" aria-live="polite"></p><ol class="ts-list" id="ts-out"></ol><p id="ts-more-p" hidden><button class="btn ghost" type="button" id="ts-more">Show more</button></p>'
        +'<details class="panel"><summary>How this search works</summary><p>The search runs in your browser. The site keeps a list of the paragraphs where each word appears; your search loads only the small parts of that list it needs, and each snippet is read from the hosted text file itself. Very common words (such as “the” and “of”) are not listed, but a phrase in quotation marks is still matched word for word. Nothing you type is sent to another site.</p>'
        +'<p>To search titles, authors, and saints instead, use '+a('/search/','Search and browse')+'.</p></details>'
        +'<script defer src="/scripts/text-search.js?v='+TEXT_SEARCH_V+'"></script>')
    out['search-texts']=('Search inside the texts · Bibliotheca Catholica','Search the full text of every edition hosted at Bibliotheca Catholica for a word or phrase, with a snippet and a link to the exact paragraph.',
                         crumb_html(('Search and browse','search/'),('Search inside the texts',''))+ts,[crumbs(('Search and browse','search/'),('Search inside the texts','search-texts/'))])
    # Quote finder (scripts/quote-finder.js): paste a line, see the exact paragraph, a close match marked as such, or nothing.
    qf=(head('Search the reading room','Quote finder','Paste a line you have seen quoted. We look for it, word for word, in the '+str(n_ed)+' editions hosted here, and link the exact paragraph.')
        +'<form class="ts-form qf-form" id="qf-form" role="search" action="/quote-finder/" method="get"><label for="qf-q">The line</label>'
        +'<textarea id="qf-q" name="q" rows="3" maxlength="500" spellcheck="false"></textarea><p><button class="btn" type="submit">Find this line</button></p></form>'
        +'<noscript><p class="callout">The quote finder needs JavaScript. Without it, try '+a('/search-texts/','Search inside the texts')+' and put the line in quotation marks.</p></noscript>'
        +'<p class="result-meta" id="qf-meta" role="status" aria-live="polite"></p><ol class="ts-list qf-list" id="qf-out"></ol>'
        +'<section id="qf-mag" class="qf-mag" aria-labelledby="qf-mag-h" hidden><h2 id="qf-mag-h" class="qf-mag-h"><a href="https://www.magisterium.com/" target="_blank" rel="noopener">Powered by Magisterium AI</a></h2>'
        +'<p class="small">Not in the books we host? These passages come from Magisterium AI’s search of Church documents and other Catholic sources, shown here as it returned them. They are not from our editions, and we have not checked them against a book: compare each with the source it names.</p><ol class="ts-list qf-list" id="qf-mag-out"></ol></section>'
        +'<p class="small" id="qf-priv-note" hidden>If nothing in our books matches your line, even closely, the line (and nothing else) is sent to Magisterium AI’s search to look for other sources. Magisterium AI is a separate service; Bibliotheca Catholica is independent and is not endorsed by it.</p>'
        +'<p class="qf-sharebar"><button class="btn ghost" type="button" id="qf-share" hidden>Copy link to this search</button><span class="small" id="qf-share-st" role="status" aria-live="polite"></span></p>'
        +'<div id="qf-ask" hidden>'+study_partner.contextual_cta('search_helper')+'</div>'
        +'<details class="panel"><summary>What this can and cannot tell you</summary><p>The finder compares your line with the text of each hosted edition, ignoring capitals, accents, and punctuation but not wording. An exact match means the words appear in that edition in that order. A close match is shown only as a lead and is marked, because a changed word can change the meaning. When nothing is found, the line may still be real: it may come from a book we do not host, or from another translation. The finder never calls a quotation genuine or false. <span id="qf-priv">Nothing you type leaves your browser.</span></p>'
        +'<p>Every paragraph in a hosted book can be linked or cited: choose the small paragraph mark that appears beside it. See also '+a('/quotes/','Quotations checked')+', well-known sayings checked against the books.</p></details>'
        +'<script defer src="/scripts/text-search.js?v='+TEXT_SEARCH_V+'"></script><script defer src="/scripts/cite.js?v='+hashlib.sha256((ROOT/'scripts/cite.js').read_bytes()).hexdigest()[:10]+'"></script><script defer src="/scripts/quote-finder.js?v='+QUOTE_FINDER_V+'"></script>')
    out['quote-finder']=('Quote finder · Bibliotheca Catholica','Paste a quotation and see if it appears word for word in our hosted texts, with the edition and a link to the paragraph. Close matches are marked as such.',
                         crumb_html(('Search and browse','search/'),('Quote finder',''))+qf,[crumbs(('Search and browse','search/'),('Quote finder','quote-finder/'))])
    # Quotations checked (tools/quote_checks.py): a verdict page per well-known saying, computed from the text-search index.
    if (ROOT/'data/search/manifest.json').exists():
        import quote_checks
        qdata,qrows,qn=quote_checks.compute_all()
        out['quotes']=('Quotations checked · Bibliotheca Catholica','Well-known sayings credited to saints and authors, checked against the hosted texts: found word for word, close, or not found in the books we host.',
                       crumb_html(('Search and browse','search/'),('Quotations checked',''))+quote_checks.index_page(qrows,qn),[crumbs(('Search and browse','search/'),('Quotations checked','quotes/'))])
        for qit,qres in qrows:
            out['quotes/'+qit['id']]=(qit['name']+': \u201c'+qit['saying'][:70].rstrip(' ,.;')+('\u2026' if len(qit['saying'])>70 else '')+'\u201d · Bibliotheca Catholica',
                                      quote_checks.description(qit,qres['status']),
                                      crumb_html(('Quotations checked','quotes/'),(qit['name'],''))+quote_checks.quote_page(qit,qres,qn),[crumbs(('Quotations checked','quotes/'),(qit['name'],'quotes/'+qit['id']+'/'))])
    directory=directory.replace('<h2>Selected reading editions</h2>','<p>'+a('/search-texts/','Search inside the texts')+': find a word or phrase in the hosted editions. '+a('/quote-finder/','Quote finder')+': paste a line to see where it appears. '+a('/quotes/','Quotations checked')+': well-known sayings and what the books show.</p><h2>Selected reading editions</h2>',1)
    out['search']=('Search and browse · Bibliotheca Catholica','Search Bibliotheca Catholica for people and titles, or browse the plain directory of selected reading editions and Catholic authors without JavaScript.',directory,[crumbs(('Search and browse','search/'))])
    widget_html=(
        '<section class="guide-page bc-widget-shell" style="max-width:460px;margin:0 auto;padding:18px 20px;background:#FBF8F1;border:2px solid #D8CFC0;border-radius:10px;font-family:Georgia,serif;color:#241E17">'
        '<div style="font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#7A6A55;margin-bottom:6px">Saint of the Day</div>'
        '<h1 id="bc-sotd-title" style="font-size:22px;line-height:1.28;margin:0 0 8px;color:#241E17">Liturgical Calendar</h1>'
        '<p id="bc-sotd-meta" style="font-size:14px;line-height:1.5;margin:0 0 12px;color:#5C4E3C">View today\'s feast, saint observances, and Mass reading citations on the full calendar.</p>'
        '<ul id="bc-sotd-list" style="margin:0 0 14px;padding-left:18px;font-size:14px;line-height:1.5;color:#241E17"></ul>'
        '<div style="border-top:1px solid #E6DFD2;padding-top:10px;display:flex;justify-content:space-between;align-items:center;gap:12px;font-size:12px;color:#6E604C">'
        '<a href="https://bibliothecacatholica.com/saints/calendar/" target="_blank" rel="noopener" style="color:#5C4E3C;text-decoration:underline">Full Calendar</a>'
        '<span>Powered by <a href="https://bibliothecacatholica.com/" target="_blank" rel="noopener" style="color:#241E17;font-weight:600;text-decoration:none">Bibliotheca Catholica</a></span>'
        '</div>'
        '<script>(function(){'
        'var d=new Date(),mm=String(d.getMonth()+1).padStart(2,"0"),dd=String(d.getDate()).padStart(2,"0"),key=mm+"-"+dd;'
        'var months=["January","February","March","April","May","June","July","August","September","October","November","December"];'
        'var t=document.getElementById("bc-sotd-title"),m=document.getElementById("bc-sotd-meta"),ul=document.getElementById("bc-sotd-list");'
        'fetch("/data/saint-of-the-day.json").then(function(r){return r.json()}).then(function(j){'
        'var e=j&&j.days&&j.days[key];if(!e)return;'
        'if(t)t.textContent=(e.principal&&e.principal.name)||"Saint of the Day";'
        'if(m){var rank=e.principal&&e.principal.rank?e.principal.rank.replace(/-/g," "):"";'
        'm.textContent=months[d.getMonth()]+" "+d.getDate()+(rank?" · "+rank.charAt(0).toUpperCase()+rank.slice(1):"");}'
        'if(ul&&e.observances){ul.innerHTML="";e.observances.slice(0,4).forEach(function(o){if(!o||!o.name)return;var li=document.createElement("li");li.textContent=o.name;ul.appendChild(li);});}'
        '}).catch(function(){});'
        '})();</script>'
        '</section>'
    )
    out['widgets/saint-of-the-day']=(
        'Saint of the Day Embeddable Widget · Bibliotheca Catholica',
        'Free embeddable Catholic Saint of the Day widget for parishes, schools, blogs, and Newman Centers. Zero ads, zero tracking, updated daily.',
        widget_html,
        [crumbs(('Saint of the Day Widget','widgets/saint-of-the-day/'))],
    )
    cite_html=(
        '<div class="guide-page"><div class="page-head"><div class="eyebrow">Free Study Tool</div>'
        '<h1>Free Catholic Citation and Quote Card Generator</h1>'
        '<p class="lede">Cost: $0, free, no account required (checked December 2026). Pick any verified public-domain work hosted on Bibliotheca Catholica to generate Chicago, MLA, and Turabian citations, or download a clean parchment PNG Quote Card for X, Instagram, or Substack.</p></div>'
        '<section class="guide-section">'
        '<div style="display:grid;gap:14px;max-width:740px">'
        '<label style="display:grid;gap:6px"><strong>Hosted work</strong>'
        '<select id="bc-cite-work" style="padding:10px 12px;border:1px solid #C7B9A3;border-radius:6px;background:#FBF8F1;color:#241E17;font-size:16px">'
        '<option value="">Loading verified editions...</option></select></label>'
        '<label style="display:grid;gap:6px"><strong>Chapter, book, or article (optional)</strong>'
        '<input id="bc-cite-part" type="text" placeholder="Example: Book I, ch. 1 or I, q. 2, a. 3" style="padding:10px 12px;border:1px solid #C7B9A3;border-radius:6px;background:#FFFFFF;color:#241E17;font-size:16px"></label>'
        '<label style="display:grid;gap:6px"><strong>Quote excerpt (optional, for PNG Quote Card)</strong>'
        '<textarea id="bc-cite-quote" rows="4" placeholder="Paste a verified sentence from the hosted edition..." style="padding:10px 12px;border:1px solid #C7B9A3;border-radius:6px;background:#FFFFFF;color:#241E17;font-size:16px;font-family:Georgia,serif"></textarea></label>'
        '<div style="padding:14px 16px;background:#FBF8F1;border:1px solid #D8CFC0;border-radius:8px">'
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:6px"><strong>Chicago</strong><button type="button" class="btn ghost" data-cite-copy="bc-cite-chicago">Copy</button></div>'
        '<p id="bc-cite-chicago" style="margin:0;font-size:15px;line-height:1.5">Select a hosted work above to generate a citation.</p></div>'
        '<div style="padding:14px 16px;background:#FBF8F1;border:1px solid #D8CFC0;border-radius:8px">'
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:6px"><strong>MLA</strong><button type="button" class="btn ghost" data-cite-copy="bc-cite-mla">Copy</button></div>'
        '<p id="bc-cite-mla" style="margin:0;font-size:15px;line-height:1.5"></p></div>'
        '<div style="padding:14px 16px;background:#FBF8F1;border:1px solid #D8CFC0;border-radius:8px">'
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:6px"><strong>Turabian</strong><button type="button" class="btn ghost" data-cite-copy="bc-cite-turabian">Copy</button></div>'
        '<p id="bc-cite-turabian" style="margin:0;font-size:15px;line-height:1.5"></p></div>'
        '<div style="padding:14px 16px;background:#F2ECE0;border:1px solid #C7B9A3;border-radius:8px">'
        '<strong>Parchment PNG Quote Card (1200x675)</strong>'
        '<p id="bc-cite-preview" style="margin:8px 0 12px;font-family:Georgia,serif;font-size:15px;white-space:pre-line;color:#5C4E3C"></p>'
        '<button type="button" class="btn" id="bc-cite-png">Download PNG Quote Card</button></div>'
        '</div>'
        '<p style="margin-top:20px">Want to verify a quotation before citing it? Use our <a href="/guides/catholic-quote-verification-hub/">Catholic Quote Verification Hub</a> or <a href="/quote-finder/">Quote finder</a>. For parishes and educators, see the <a href="/guides/parish-ocia-and-educator-kit/">Parish, OCIA, and Educator Resource Kit</a>.</p>'
        '</section>'
        '<script src="/scripts/cite.js"></script>'
        '<script src="/scripts/cite-tool.js"></script>'
        '</div>'
    )
    out['cite']=(
        'Free Catholic Citation and Quote Card Generator · Bibliotheca Catholica',
        'Generate free Chicago, MLA, and Turabian citations and 1200x675 parchment PNG quote cards for verified Catholic primary sources. No account required.',
        cite_html,
        [crumbs(('Citation Generator','cite/'))],
    )
    extra_pages=ROOT/'tools/static_extra.json'
    if extra_pages.exists():
        for k,v in json.loads(extra_pages.read_text()).items():out[k]=(v['title'],v['desc'],v['body'])
    # remove the previous run's output (listed in the manifest), then write this run's pages
    man=ROOT/'docs/static-pages.txt'
    if man.exists():
        for line in man.read_text().split():
            f=ROOT/line
            if f.name=='index.html' and f.exists():f.unlink()
            d=f.parent
            while d!=ROOT and d.exists() and not any(d.iterdir()):d.rmdir();d=d.parent
    # Build the shared template first, so every entry page gets the same copy token, date, and build ID.
    write_home(tpl,counts,build_info.snapshot(hub,lib))
    tpl=(ROOT/'index.html').read_text()
    # Phase A item 3: a hash route that has a pre-rendered page becomes its real path (#/policy -> /policy/), so crawlers follow it.
    # Hash routes with no static page (#/read/...) stay, each beside a real fallback link.
    unhash=lambda body:re.sub(r'href="/?#/([a-z0-9/-]+?)/?"',lambda m:'href="/'+m.group(1)+'/"' if m.group(1) in out else m.group(0),body)
    for route,v in out.items():
        t,d,body=v[:3];body=unhash(body);f=ROOT/route/'index.html';f.parent.mkdir(parents=True,exist_ok=True);f.write_text(page(tpl,route,t,d,body,noindex=len(v)>4 and v[4],jsonld=v[3] if len(v)>3 else ()))
    man.write_text(''.join(r+'/index.html\n' for r in sorted(out)))
    # The Study Desk left on December 30, 2026 (verse lookup is in Search, citations on book pages): /study/ redirects to /search/ (_redirects).
    study=ROOT/'study/index.html'
    if study.exists():
        study.unlink()
        try:study.parent.rmdir()
        except OSError:pass
    urls=[SITE]+[SITE+r+'/' for r in sorted([r for r in out if not (len(out[r])>4 and out[r][4])])]  # noindex pages stay out
    write_sitemaps(ROOT,urls)
    (ROOT/'robots.txt').write_text(
        '# Bibliotheca Catholica\n'
        '# LLM index: '+SITE+'llms.txt\n'
        '# Full LLM index: '+SITE+'llms-full.txt\n\n'
        'User-agent: OAI-SearchBot\nAllow: /\nDisallow: /data/texts/\nDisallow: /drafts/\nDisallow: /cdn-cgi/\n\n'
        'User-agent: Claude-SearchBot\nAllow: /\nDisallow: /data/texts/\nDisallow: /drafts/\nDisallow: /cdn-cgi/\n\n'
        'User-agent: Claude-User\nAllow: /\nDisallow: /data/texts/\nDisallow: /drafts/\nDisallow: /cdn-cgi/\n\n'
        'User-agent: PerplexityBot\nAllow: /\nDisallow: /data/texts/\nDisallow: /drafts/\nDisallow: /cdn-cgi/\n\n'
        'User-agent: Googlebot\nAllow: /\nDisallow: /data/texts/\nDisallow: /drafts/\nDisallow: /cdn-cgi/\n\n'
        'User-agent: *\nAllow: /\nDisallow: /data/texts/\nDisallow: /drafts/\nDisallow: /cdn-cgi/\n\n'
        'Sitemap: '+SITE+'sitemap.xml\n'
    )
    (ROOT/'404.html').write_text('''<!doctype html><html lang="en"><head>
'''+GA_TAG+'''<meta charset="utf-8"><title>Not found · Bibliotheca Catholica</title><meta name="robots" content="noindex">
<script>(function(){var p=location.pathname.replace(/^\\/+|\\/+$/g,'').replace(/\\/index\\.html$/,'');
if(p&&/^[A-Za-z0-9._~%\\/-]+$/.test(p)){location.replace('/#/'+p+location.search);return}location.replace('/#/404')})();</script></head>
<body><p>Page not found. <a href="/">Go to Bibliotheca Catholica</a>.</p></body></html>
''')
    print(len(out),'pages;',len(urls),'sitemap URLs')
    import build_llms_full;build_llms_full.build(ROOT)
    import build_drafts;build_drafts.build()
    import build_feeds;build_feeds.main()  # feed.xml, opds.xml, opensearch.xml, manifest.webmanifest
if __name__=='__main__':main()
