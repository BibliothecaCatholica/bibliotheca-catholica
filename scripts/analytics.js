/* Bibliotheca Catholica: GA4 event helper (v14; v18 page paths; real-path page views 2026-11-09; hash routes 2026-11-21).
 * Uses only the existing Google tag (G-HFG445Y1LT) in <head>. No other tracking IDs, no Google Tag Manager,
 * no personal data. Every call is guarded with typeof gtag==='function' and wrapped in try/catch, so analytics
 * can never break the reader. Notes, highlights, quotes, and other free text are never sent; the only free text
 * is the search term, trimmed, lowercased, and cut to 100 characters, sent only on the search event. Page views carry a
 * normalized route (pagePath) that never includes a search term or filter, and every event is preceded by
 * gtag('set') with the term-free page_title and page_location for the route (v18.1). See AGENTS.md, "Google Analytics (GA4)".
 * Host gate: track() is a no-op unless location.hostname is bibliothecacatholica.com or www.bibliothecacatholica.com (pages.dev mirrors send nothing).
 */
(function(root){
'use strict';
var EVENTS=['page_view','search','open_text','reader_section','listen_play','listen_complete','outbound_click','filter_use','support_click','theme_toggle','saint_open','listen_open','magisterium_affiliate_click','study_prompt_copied','bundle_interest_click'];
var MAX=100;
function str(v){return String(v==null?'':v)}
function cleanTerm(s){return str(s).replace(/\s+/g,' ').trim().toLowerCase().slice(0,MAX)}
function clean(params){var out={};if(!params||typeof params!=='object')return out;Object.keys(params).forEach(function(k){var v=params[k];
  if(v==null||v==='')return;if(typeof v==='number'){if(isFinite(v))out[k]=v;return}if(typeof v==='boolean'){out[k]=v;return}
  if(k==='page_location'||k==='page_path'){out[k]=str(v).slice(0,500);return}out[k]=str(v).slice(0,MAX)});return out}
/* track(name, params): the only way the site sends a GA4 event. Returns true when an event was handed to gtag. */
function allowedHost(){try{var h=(root.location&&root.location.hostname||'').toLowerCase();return h==='bibliothecacatholica.com'||h==='www.bibliothecacatholica.com'}catch(e){return false}}
function track(name,params){try{if(!allowedHost())return false;if(typeof gtag!=='function')return false;if(EVENTS.indexOf(name)<0)return false;if(name==='page_view')reset('listen_open');
  var c=context();if(c)gtag('set',{page_title:c.title,page_location:c.location});gtag('event',name,clean(params));return true}catch(e){return false}}
/* context(): the term-free page title and location for the current route. Set before every event (v18.1), so the
   search, outbound_click, and GA's own enhanced-measurement events never fall back to a document title or URL that
   holds free text. */
function context(){try{var L=root.location;if(!L)return null;var d=root.document,path=pagePath(L.hash,root.BC_BOOT);
  return {path:path,title:pageTitle(path,d&&d.title),location:pageLocation(path)}}catch(e){return null}}
function domain(url){try{return new URL(url,'https://bibliothecacatholica.com/').hostname.replace(/^www\./,'').toLowerCase()}catch(e){return ''}}
var PUB_HOSTS=null;
function pubHosts(){if(PUB_HOSTS)return PUB_HOSTS;PUB_HOSTS={};try{var P=(root.AFFILIATES&&root.AFFILIATES.publishers)||{};Object.keys(P).forEach(function(k){var d=domain(P[k].search||'');if(d)PUB_HOSTS[d]=k})}catch(e){}return PUB_HOSTS}
/* linkKind(domain, hints): 'bookshop', 'affiliate', 'publisher', 'substack', 'audio', 'official', 'source', or 'other', in that order
   of precedence (analytics spec 2026-11-03). hints: {publisher:key, substack:bool, source:bool (the link has data-open-text)}.
   Each host matches itself and its subdomains. */
/* AFFILIATE_HOSTS: affiliate referral hosts (lddy.no is the TAN Books LeadDyno link, QA click-tracking plan 2026-11-09; magisterium.com is the Magisterium AI Pro referral, 2026-11-19) */
var AFFILIATE_HOSTS=['lddy.no','magisterium.com'],AUDIO_HOSTS=['librivox.org'],OFFICIAL_HOSTS=['vatican.va','usccb.org','vaticannews.va'],
  SOURCE_HOSTS=['isidore.co','gutenberg.org','newadvent.org','ccel.org','archive.org','documentacatholicaomnia.eu','tertullian.org','dbu.edu','sourcebooks.fordham.edu'];
function hostIn(d,list){for(var i=0;i<list.length;i++){var h=list[i];if(d===h||d.slice(-h.length-1)==='.'+h)return true}return false}
function linkKind(d,hints){hints=hints||{};d=str(d).toLowerCase();
  if(d==='bookshop.org'||/\.bookshop\.org$/.test(d))return 'bookshop';
  if(hostIn(d,AFFILIATE_HOSTS))return 'affiliate';
  if(hints.publisher||pubHosts()[d])return 'publisher';
  if(hints.substack||d==='substack.com'||/\.substack\.com$/.test(d))return 'substack';
  if(hostIn(d,AUDIO_HOSTS))return 'audio';
  if(hostIn(d,OFFICIAL_HOSTS))return 'official';
  if(hints.source||hostIn(d,SOURCE_HOSTS))return 'source';
  return 'other'}
function publisherKey(d){return pubHosts()[str(d).toLowerCase()]||''}
/* work id from the current route (#/work/<id> or #/read/<id>/...) */
function routeWork(hash){var m=/^#\/(?:work|read)\/([a-z0-9-]+)/i.exec(str(hash));return m?m[1]:''}
/* pagePath(hash, boot): the path a page_view reports, in the site's real path form with a trailing slash (GA ga-path fix,
   QA 2026-11-09, owner-approved): /author/karl-adam/, /work/confessions/, /library/, /work/orthodoxy/ch/01-.../. GA4 takes
   Page path from the URL path of page_location and ignores everything after '#', so the old hash form (/#/author/x)
   counted every view as '/'. For every page with a static entry page this is the path of its <link rel=canonical>
   (canonicalFor() in app.js and build_static.py use the same /<route>/ form). One form per view whatever URL served it
   (/#/author/x and /work/y/#/author/x both give /author/x/; a static page with no hash uses its BC_BOOT route). App-only
   routes keep the same form (/read/<work>/<edition>/<section>/, /saints/calendar/11-09/, /isidore/book/N/). Search and
   Isidore Index filters are free text, so they collapse to /search/ and /isidore/; a segment that is not a plain slug
   ends the path. */
var ORIGIN='https://bibliothecacatholica.com';
function isRouteHash(hash){return /^#\//.test(str(hash))}
/* A hash is a route only when it starts with '#/' (#/library, #/work/x). Plain anchors
   (/study/#cite, /policy/#privacy, /credits/#ed-…) are not routes: pagePath ignores them
   and uses the page's BC_BOOT path, so clicks and page views stay on /study/ or /policy/. */
function pagePath(hash,boot){var h=isRouteHash(hash)?str(hash):'';var raw=h.replace(/^#\/?/,'');if(!raw)raw=str(boot);raw=raw.split('?')[0];
  var p=raw.split('/').filter(Boolean),out=[];
  if(!p.length)return '/';
  if(p[0]==='search')return '/search/';
  if(p[0]==='isidore'||p[0]==='books'){if(p[1]==='book'&&/^\d+$/.test(p[2]||''))return '/isidore/book/'+p[2]+'/';if(p[1]==='folders')return '/isidore/folders/';return '/isidore/'}
  for(var i=0;i<p.length&&i<6;i++){if(!/^[a-z0-9_.-]{1,80}$/i.test(p[i]))break;out.push(p[i])}
  return out.length?'/'+out.join('/')+'/':'/'}
/* pageLocation(path, search): ORIGIN + path (+ the kept utm query; a path that still holds a '#' gets the query before it). Only the landing page_view passes location.search (app.js gaPageView()); from
   it only utm_source, utm_medium, utm_campaign, and utm_content are kept, each trimmed and cut to 100 characters. utm_term,
   gclid, lookup, q, and every other parameter are dropped, so no search term can reach page_location (spec 2026-11-03). */
var UTM_KEEP=['utm_source','utm_medium','utm_campaign','utm_content'];
function utmQuery(search){var q=str(search).replace(/^\?/,''),got={},out=[];if(!q)return '';
  q.split('&').forEach(function(kv){var i=kv.indexOf('='),k,v;if(i<1)return;try{k=decodeURIComponent(kv.slice(0,i).replace(/\+/g,' '));v=decodeURIComponent(kv.slice(i+1).replace(/\+/g,' '))}catch(e){return}
    if(UTM_KEEP.indexOf(k)<0||got.hasOwnProperty(k))return;v=v.replace(/\s+/g,' ').trim().slice(0,MAX);if(v)got[k]=v});
  UTM_KEEP.forEach(function(k){if(got.hasOwnProperty(k))out.push(k+'='+encodeURIComponent(got[k]))});return out.length?'?'+out.join('&'):''}
/* The kept tags go in the query string (ORIGIN/work/y/?utm_source=x; before any '#'), because GA4 reads campaign tags only
   from the query string of page_location; tags after the '#' are part of the fragment and the visit counts as Direct
   (QA 2026-11-03, owner-approved fix 2026-11-09). */
function pageLocation(path,search){path=path||'/';var q=search?utmQuery(search):'',i=path.indexOf('#');return i<0?ORIGIN+path+q:ORIGIN+path.slice(0,i)+q+path.slice(i)}
/* hashUtm(hash): links that put the tags after the '#' (/#/library?utm_source=x) still count. Splits the hash's own query
   into its utm_ pairs (query, '?'-prefixed, raw) and the hash without them (hash; any other hash parameters stay). */
function hashUtm(hash){var h=str(hash),i=h.indexOf('?');if(i<0)return {query:'',hash:h,changed:false};
  var route=h.slice(0,i),keep=[],utm=[];
  h.slice(i+1).split('&').forEach(function(kv){if(!kv)return;var k=kv.split('=')[0],dk;try{dk=decodeURIComponent(k.replace(/\+/g,' '))}catch(e){dk=k}
    if(/^utm_/i.test(dk))utm.push(kv);else keep.push(kv)});
  if(!utm.length)return {query:'',hash:h,changed:false};
  var out=route+(keep.length?'?'+keep.join('&'):'');if(out==='#')out='';
  return {query:'?'+utm.join('&'),hash:out,changed:true}}
/* landingSearch(search, hash): what the landing page_view hands to pageLocation(): location.search, then any utm_ tags
   from the hash (a tag in location.search wins; utmQuery() keeps the first of each, the same four, each cut to 100). */
function landingSearch(search,hash){var a=str(search).replace(/^\?/,''),b=hashUtm(hash).query.replace(/^\?/,'');
  var q=[a,b].filter(Boolean).join('&');return q?'?'+q:''}
/* stripHashUtm(): after the landing page_view, remove utm_ tags from the hash with history.replaceState (no reload, no
   hashchange, no new history entry), so later page views, copied links, and bookmarks do not carry them. */
function stripHashUtm(){try{var L=root.location,H=root.history;if(!L||!H||typeof H.replaceState!=='function')return false;
  var h=hashUtm(L.hash);if(!h.changed)return false;H.replaceState(H.state==null?null:H.state,'',str(L.pathname)+str(L.search)+h.hash);return true}catch(e){return false}}
/* campaignUrl(route, tags): the one way to build a tagged link to this site (for posts, newsletters, and docs). route is a
   hash route ('#/library'), a path ('/work/orthodoxy/'), or a full site URL; tags holds utm_source, utm_medium,
   utm_campaign, and utm_content (any other key is ignored). The tags always go before the '#':
   https://bibliothecacatholica.com/?utm_source=x&utm_medium=social#/library */
function campaignUrl(route,tags){var r=str(route||'/'),u=new URL(r.charAt(0)==='#'?ORIGIN+'/'+r:r,ORIGIN+'/'),h=hashUtm(u.hash);
  if(h.changed)u.hash=h.hash;tags=tags||{};UTM_KEEP.forEach(function(k){var v=tags[k];if(v!=null&&str(v).trim())u.searchParams.set(k,str(v).trim().slice(0,MAX))});return u.href}
/* pageTitle(path, docTitle): search and Index routes get a fixed title; elsewhere the document title, which on
   those routes is built from catalog data only. */
var SITE_NAME='Bibliotheca Catholica';
function pageTitle(path,docTitle){if(path==='/search/')return 'Search · '+SITE_NAME;if(path==='/isidore/')return 'The Isidore Index · '+SITE_NAME;
  return str(docTitle||SITE_NAME).slice(0,MAX)}
/* once(key): true the first time a key is seen in a scope; reset(scope) forgets it */
var SEEN={};
function once(scope,key){var s=SEEN[scope]||(SEEN[scope]={});if(s[key])return false;s[key]=1;return true}
function reset(scope){delete SEEN[scope]}
/* BC_CLICK_KINDS: a page outside app.js may set window.BC_CLICK_KINDS (for example ['affiliate'] on /study/, owner-approved
   2026-11-19) so that only outbound_click events of those link kinds are sent there, and nothing else from this handler. */
function copyPrompt(txt){if(!txt)return;if(root.navigator&&root.navigator.clipboard&&root.navigator.clipboard.writeText){root.navigator.clipboard.writeText(txt).catch(function(){})}else if(root.document){var ta=root.document.createElement('textarea');ta.value=txt;ta.style.position='fixed';ta.style.opacity='0';root.document.body.appendChild(ta);ta.select();try{root.document.execCommand('copy')}catch(err){}root.document.body.removeChild(ta)}}
function onClick(e){try{var pb=e.target&&e.target.closest?e.target.closest('.study-prompt-copy[data-study-prompt]'):null;
  if(pb){copyPrompt(pb.getAttribute('data-study-prompt'));var orig=pb.textContent;pb.textContent='Copied!';clearTimeout(pb._t);pb._t=setTimeout(function(){pb.textContent=orig||'Copy Study Prompt'},1800);
    var pcp=(context()&&context().path)||(root.location&&root.location.pathname)||'/';track('study_prompt_copied',{page_path:pcp,cta_position:pb.getAttribute('data-cta-position')||'inline'});return}
  var t=e.target&&e.target.closest?e.target.closest('a[href]'):null;if(!t)return;var only=root.BC_CLICK_KINDS;
  var sup=t.closest('[data-support]');if(sup&&!only)track('support_click',{target:sup.getAttribute('data-support')});
  var bun=t.closest('[data-bundle-interest]');if(bun&&!only)track('bundle_interest_click',{page_path:(context()&&context().path)||'/',bundle_id:bun.getAttribute('data-bundle-interest')||'lent-2027',cta_position:bun.getAttribute('data-cta-position')||'work_editions',cta_variant:bun.getAttribute('data-cta-variant')||'offline_study_callout'});
  var href=t.getAttribute('href')||'';if(!/^https?:\/\//i.test(href))return;var d=domain(href);if(!d||d==='bibliothecacatholica.com')return;
  var ot=t.getAttribute('data-open-text');
  var kind=linkKind(d,{publisher:t.getAttribute('data-pub'),substack:!!t.closest('#ss-out'),source:!!ot});
  if(t.hasAttribute('data-magisterium-cta')||hostIn(d,['magisterium.com'])){var cp=(context()&&context().path)||(root.location&&root.location.pathname)||'/';
    track('magisterium_affiliate_click',{page_path:cp,cta_position:t.getAttribute('data-cta-position')||'inline',cta_variant:t.getAttribute('data-cta-variant')||'default'})}
  if(only){if(only.indexOf&&only.indexOf(kind)>=0)track('outbound_click',{link_domain:d,link_kind:kind});return}
  if(ot)track('open_text',{work_id:ot,text_source:'external',link_domain:d});
  /* listen_open (librivox): a work-page Listen link (class listen-btn) to LibriVox, once per work per page view */
  if(kind==='audio'&&t.classList&&t.classList.contains('listen-btn')){var L=root.location||{},wid=routeWork(L.hash)||routeWork('#/'+str(root.BC_BOOT));
    if(wid&&once('listen_open',wid))track('listen_open',{work_id:wid,listen_source:'librivox'})}
  track('outbound_click',{link_domain:d,link_kind:kind})}catch(err){}}
var api={utmQuery:utmQuery,hashUtm:hashUtm,campaignUrl:campaignUrl,landingSearch:landingSearch,stripHashUtm:stripHashUtm,hostIn:hostIn,AFFILIATE_HOSTS:AFFILIATE_HOSTS,EVENTS:EVENTS,MAX_TERM:MAX,allowedHost:allowedHost,track:track,cleanTerm:cleanTerm,clean:clean,domain:domain,linkKind:linkKind,publisherKey:publisherKey,routeWork:routeWork,isRouteHash:isRouteHash,pagePath:pagePath,pageLocation:pageLocation,pageTitle:pageTitle,context:context,once:once,reset:reset,onClick:onClick};
root.BCAnalytics=api;
if(root.document&&root.document.addEventListener)root.document.addEventListener('click',onClick,true);
if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
