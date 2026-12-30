#!/usr/bin/env python3
"""Machine-readable doors into the library, written at deploy next to sitemap.xml (never committed):

  feed.xml              Atom feed of recently added works (data/library.json `added`), for feed readers
  opds.xml              OPDS 1.2 acquisition catalog of every published EPUB (data/epubs.json), for e-reader apps
  opensearch.xml        OpenSearch description, so a browser can search the site from its address bar
  manifest.webmanifest  web app manifest, so the site can be added to a home screen

Nothing listed in data/editorial-flags.json appears in either feed. Dates come from the data, so the output is
deterministic.  Run after tools/build_static.py:
    python3 tools/build_feeds.py
"""
import html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];SITE='https://bibliothecacatholica.com/';E=html.escape
NAME='Bibliotheca Catholica';FEED_MAX=60
OPDS_TYPE='application/atom+xml;profile=opds-catalog;kind=acquisition'
OUTPUTS=('feed.xml','opds.xml','opensearch.xml','manifest.webmanifest')
LANG={'English':'en','Latin':'la','French':'fr','German':'de','Italian':'it','Spanish':'es'}

def load(name):return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))
def flagged_ids():
    p=ROOT/'data/editorial-flags.json'
    if not p.exists():return set()
    f=json.loads(p.read_text(encoding='utf-8'))
    return set(f.get('books',{}))|set(f.get('works',{}) if isinstance(f.get('works'),dict) else f.get('works',[]))
def stamp(day):return day+'T00:00:00Z'
def hosted(w):return [e for e in w.get('editions',[]) if e.get('text') and not e.get('retired')]
def work_url(w):return SITE+'work/'+w['id']+'/'
def author_xml(w):return '<author><name>'+E(w.get('author') or 'Unknown')+'</name></author>'

def atom_feed(lib,flags):
    works=[(i,w) for i,w in enumerate(lib['works']) if w.get('added') and hosted(w) and w['id'] not in flags]
    works.sort(key=lambda x:(x[1]['added'],-x[0]),reverse=True)
    works=[w for _,w in works[:FEED_MAX]]
    updated=stamp(works[0]['added']) if works else stamp(lib.get('checked','2026-01-01'))
    out=['<?xml version="1.0" encoding="UTF-8"?>','<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">',
         '<title>'+NAME+': recently added</title>','<subtitle>Books newly added to the reading room, free to read online.</subtitle>',
         '<id>'+SITE+'feed.xml</id>','<link rel="self" type="application/atom+xml" href="'+SITE+'feed.xml"/>',
         '<link rel="alternate" type="text/html" href="'+SITE+'library/"/>','<updated>'+updated+'</updated>',
         '<icon>'+SITE+'assets/favicon.svg</icon>']
    for w in works:
        out.append('<entry><title>'+E(w['title'])+'</title><id>'+work_url(w)+'</id><link rel="alternate" type="text/html" href="'+work_url(w)+'"/>'
                   '<updated>'+stamp(w['added'])+'</updated><published>'+stamp(w['added'])+'</published>'+author_xml(w)+
                   (('<category term="'+E(w['category'],quote=True)+'"/>') if w.get('category') else '')+
                   '<summary>'+E(w.get('description') or (w['title']+', by '+(w.get('author') or 'an unknown author')+'.'))+'</summary></entry>')
    out.append('</feed>')
    return '\n'.join(out)+'\n',len(works)

def cover_path(eid):
    for rel in ('assets/cover-art/'+eid+'.jpg','assets/covers/'+eid+'-epub.jpg'):
        if (ROOT/rel).is_file():return rel
    return None

def opds_feed(lib,epubs,flags):
    rows=[]
    for w in lib['works']:
        if w['id'] in flags:continue
        for e in hosted(w):
            ep=epubs.get(e['id'])
            if ep:rows.append((w,e,ep))
    rows.sort(key=lambda r:(r[0]['title'].lower(),r[2].get('part') or '',r[1]['id']))
    updated=stamp(max([w.get('added') or '' for w,_,_ in rows]+[lib.get('checked') or '2026-01-01']))
    out=['<?xml version="1.0" encoding="UTF-8"?>',
         '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/terms/" xmlns:opds="http://opds-spec.org/2010/catalog" xml:lang="en">',
         '<title>'+NAME+'</title>','<subtitle>Every EPUB in the reading room, free to download.</subtitle>','<id>'+SITE+'opds.xml</id>',
         '<link rel="self" type="'+OPDS_TYPE+'" href="'+SITE+'opds.xml"/>','<link rel="start" type="'+OPDS_TYPE+'" href="'+SITE+'opds.xml"/>',
         '<link rel="alternate" type="text/html" href="'+SITE+'library/"/>',
         '<link rel="search" type="application/opensearchdescription+xml" href="'+SITE+'opensearch.xml"/>',
         '<updated>'+updated+'</updated>','<author><name>'+NAME+'</name><uri>'+SITE+'</uri></author>','<icon>'+SITE+'assets/favicon.svg</icon>']
    for w,e,ep in rows:
        title=w['title']+((': '+ep['part']) if ep.get('part') else '')
        href=ep.get('url') or SITE+ep['path']
        day=w.get('added') or e.get('checked') or lib.get('checked') or '2026-01-01'
        x=['<entry><title>'+E(title)+'</title><id>urn:sha256:'+ep['sha256']+'</id>'+author_xml(w)+'<updated>'+stamp(day)+'</updated>',
           '<dc:language>'+LANG.get(e.get('language'),'en')+'</dc:language>']
        if w.get('date'):x.append('<dc:issued>'+E(str(w['date']))+'</dc:issued>')
        if e.get('editionCredit') or e.get('label'):x.append('<dc:source>'+E(e.get('editionCredit') or e['label'])+'</dc:source>')
        if e.get('rights'):x.append('<rights>'+E(e['rights'])+'</rights>')
        if w.get('category'):x.append('<category term="'+E(w['category'],quote=True)+'" label="'+E(w['category'],quote=True)+'"/>')
        if w.get('description'):x.append('<summary>'+E(w['description'])+'</summary>')
        c=cover_path(e['id'])
        if c:x.append('<link rel="http://opds-spec.org/image" type="image/jpeg" href="'+SITE+c+'"/><link rel="http://opds-spec.org/image/thumbnail" type="image/jpeg" href="'+SITE+c+'"/>')
        x.append('<link rel="http://opds-spec.org/acquisition/open-access" type="application/epub+zip" href="'+E(href,quote=True)+'" length="'+str(ep['size'])+'"/>')
        if ep.get('pdf'):x.append('<link rel="http://opds-spec.org/acquisition/open-access" type="application/pdf" href="'+E(ep['pdf']['url'],quote=True)+'" length="'+str(ep['pdf']['size'])+'"/>')
        x.append('<link rel="alternate" type="text/html" href="'+work_url(w)+'"/></entry>')
        out.append(''.join(x))
    out.append('</feed>')
    return '\n'.join(out)+'\n',len(rows)

def opensearch():
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<OpenSearchDescription xmlns="http://a9.com/-/spec/opensearch/1.1/">\n'
            '<ShortName>'+NAME+'</ShortName>\n<Description>Search the Bibliotheca Catholica reading room, saints, and sources.</Description>\n'
            '<InputEncoding>UTF-8</InputEncoding>\n<Image width="64" height="64" type="image/svg+xml">'+SITE+'assets/favicon.svg</Image>\n'
            '<Url type="text/html" method="get" template="'+SITE+'search/?lookup={searchTerms}"/>\n</OpenSearchDescription>\n')

def manifest():
    return json.dumps({
        'name':NAME,'short_name':'Bibliotheca','description':'A free Catholic library: our own editions of books to read and keep.',
        'id':'/','start_url':'/','scope':'/','display':'standalone','lang':'en',
        'background_color':'#faf6ec','theme_color':'#8b1e2d',
        'icons':[{'src':'/assets/icons/icon-192.png','sizes':'192x192','type':'image/png','purpose':'any'},
                 {'src':'/assets/icons/icon-512.png','sizes':'512x512','type':'image/png','purpose':'any'},
                 {'src':'/assets/icons/icon-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'},
                 {'src':'/assets/favicon.svg','sizes':'any','type':'image/svg+xml','purpose':'any'}],
        'shortcuts':[{'name':'Reading room','url':'/library/'},{'name':'Search','url':'/search/'}],
    },indent=1)+'\n'

def main():
    lib=load('library.json');epubs=load('epubs.json')['epubs'] if (ROOT/'data/epubs.json').exists() else {};flags=flagged_ids()
    feed,n=atom_feed(lib,flags);opds,m=opds_feed(lib,epubs,flags)
    (ROOT/'feed.xml').write_text(feed,encoding='utf-8');(ROOT/'opds.xml').write_text(opds,encoding='utf-8')
    (ROOT/'opensearch.xml').write_text(opensearch(),encoding='utf-8');(ROOT/'manifest.webmanifest').write_text(manifest(),encoding='utf-8')
    print(n,'feed entries;',m,'OPDS entries')

if __name__=='__main__':main()
