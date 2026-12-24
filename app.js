(function(){
'use strict';
var D=window.HUB_DATA; var $=function(s,r){return (r||document).querySelector(s)}; var main=$('#main');
if(!D||!window.BCLibrary||!window.BCSearch||!window.BCSaints||!window.BCTimeline||!window.BCRights){if(window.BCBoot)window.BCBoot.fail();return}
/* the footer's catalog date is written by the build (tools/build_info.snapshot); the app no longer overwrites it */
var ERA={};D.eras.forEach(function(e,i){e.i=i;ERA[e.id]=e});
var A=D.authors.slice().sort(function(a,b){return (ERA[a.era].i-ERA[b.era].i)||((a.born||a.died||0)-(b.born||b.died||0))});
var AID={};A.forEach(function(a){AID[a.id]=a});
var SECTIONS={scripture:{t:'Sacred Scripture',e:'Verbum Dei',d:'Bibles in English, Latin, and the original languages; commentaries ancient and modern; daily readings.',g:'✠'},
 magisterium:{t:'Magisterium',e:'Documents of the Church',d:'Catechisms, ecumenical councils, papal encyclicals, canon law, and doctrinal documents, straight from the source.',g:'☩'},
 references:{t:'References',e:'Instrumenta',d:'Encyclopedias, dictionaries, the Summa, patristic collections, liturgy, chant, saints, and apologetics.',g:'R'},
 media:{t:'Podcasts & Media',e:'Fides ex auditu',d:'The major Catholic podcasts, YouTube channels, radio and TV networks, and news outlets.',g:'♪'},
 libraries:{t:'Libraries & Institutions',e:'Bibliothecae',d:'The great Catholic digital libraries, archives, learning institutes, publishers, and homeschool programs.',g:'L'},
 prayers:{t:'Prayers & Devotions',e:'Ora et labora',d:'The common prayers of the Church, the Rosary, daily readings, the saint of the day, prayer apps, and parish finders.',g:'✝'}};
var PR=window.PRAYERS||null;
var TAGL={father:'Church Father',doctor:'Doctor of the Church',saint:'Saint',pope:'Pope',martyr:'Martyr',bishop:'Bishop',cardinal:'Cardinal',theologian:'Theologian',philosopher:'Philosopher',mystic:'Mystic',apologist:'Apologist',novelist:'Novelist',poet:'Poet',historian:'Historian',spiritual:'Spiritual writer',monastic:'Monastic',scripture:'Scripture scholar',convert:'Convert',founder:'Founder',preacher:'Preacher',liturgist:'Liturgist',scientist:'Scientist',journalist:'Journalist',canonist:'Canonist',catechist:'Catechist'};
var TAGF=['doctor','father','saint','pope','martyr','theologian','philosopher','mystic','spiritual','apologist','scripture','historian','novelist','poet','monastic','convert','founder','liturgist','scientist'];
/* GA4 events go only through window.BCAnalytics.track (scripts/analytics.js): guarded, try/catch, no personal data */
function track(n,p){try{if(window.BCAnalytics)window.BCAnalytics.track(n,p)}catch(e){}}
function cleanTerm(q){try{return window.BCAnalytics?window.BCAnalytics.cleanTerm(q):''}catch(e){return ''}}
function gaOnce(sc,k){try{return window.BCAnalytics?window.BCAnalytics.once(sc,k):false}catch(e){return false}}
function gaReset(sc){try{if(window.BCAnalytics)window.BCAnalytics.reset(sc)}catch(e){}}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
var FOLD={'ł':'l','Ł':'L','ø':'o','Ø':'O','đ':'d','Đ':'D','ð':'d','Ð':'D','þ':'th','Þ':'Th','æ':'ae','Æ':'Ae','œ':'oe','Œ':'Oe','ß':'ss','ı':'i','ħ':'h','Ħ':'H'};
/* norm: case, accents, and (v18.2) letters that do not decompose, such as ł, ø, đ, æ, œ, and ß, fold to plain ASCII */
function norm(s){return String(s||'').replace(/[łŁøØđĐðÐþÞæÆœŒßıħĦ]/g,function(c){return FOLD[c]}).replace(/\b([a-z])\.\s*([a-z])\./gi,'$1$2').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
/* isoNorm: the Isidore Index search also treats ? and _ like . (catalog dates such as 1248?-1309 appear as 1248_-1309 in folder names) */
function isoNorm(s){return norm(s).replace(/[?_]/g,'.')}
function roman(n){var r='',m=[[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']];m.forEach(function(p){while(n>=p[0]){r+=p[1];n-=p[0]}});return r}
function ord(n){var s=['th','st','nd','rd'],v=n%100;return n+(s[(v-20)%10]||s[v]||s[0])}
function dates(a){if(a.dshow)return a.dshow;if(a.born&&a.died){var c=a.died<1000?'c. ':'';return c+a.born+' – '+a.died}if(a.born&&!a.died)return 'b. '+a.born;if(a.died)return 'd. '+a.died;return ''}
function initial(n){var s=n.replace(/^(St\.|Pope|Bishop|Fr\.|Dr\.|Mother|Dom|Bl\.)\s+/,'');return s.charAt(0)}
/* v18 portraits: shown only with a credit from the file page (tools/fetch_portrait_credits.py). The author page shows every
   credited portrait with its credit line; list thumbnails show only those that need no attribution (imgCredit.pd). */
function portraitOk(a,full){return !!(a.img&&a.imgCredit&&(full||a.imgCredit.pd))}
/* Design part 2 (owner decision 2026-11-14): list thumbnails come from the self-hosted public-domain set
   (tools/fetch_portraits.py, data/portraits.json, ids in SITE_COPY.portraits); person pages keep the larger
   Wikimedia image with its credit. Fixed width and height so lists never jump; an initial otherwise. */
var PORTRAITS={};((window.SITE_COPY||{}).portraits||[]).forEach(function(id){PORTRAITS[id]=1});
function thumb(id,name,px,cls){px=px||48;return '<span class="'+(cls||'pt')+'" style="--pt:'+px+'px" aria-hidden="true">'+(id&&PORTRAITS[id]?'<img src="/assets/portraits/'+esc(id)+'.webp" width="'+px+'" height="'+px+'" loading="lazy" decoding="async" alt="">':'<span class="pt-i">'+esc(initial(name||'?'))+'</span>')+'</span>'}
window.BCPortrait=thumb;
/* Person pages: the self-hosted thumbnail (or the initial) shows at once; the larger credited Wikimedia image is laid
   over it and fades in only once it has loaded, so the portrait is never an empty circle. */
function avatar(a,cls,full){if(!full)return thumb(a.id,a.name,62,cls||'avatar');var ok=portraitOk(a,full);
  return '<span class="'+(cls||'avatar')+' av-full">'+(PORTRAITS[a.id]?'<img class="av-base" src="/assets/portraits/'+esc(a.id)+'.webp" width="160" height="160" alt="">':'<span class="pt-i">'+esc(initial(a.name))+'</span>')+(ok?'<img class="av-hi" alt="" width="160" height="160" decoding="async" src="'+esc(a.img)+'" onload="this.classList.add(\'on\')" onerror="this.remove()">':'')+'</span>'}
function portraitCredit(a){if(!portraitOk(a,1))return '';
  /* Rule 11 (owner, November 15, 2026): the full portrait credit (artist, license and link, file page) is on /credits/; the author page links to it. */
  return '<p class="small muted au-credit"><a href="/credits/#portrait-'+esc(a.id)+'">Image credit</a></p>'}
var PD_LICENSE=/^(public domain|pd|cc0|no restrictions)$/i;
function wikiTitle(u){try{return decodeURIComponent(u.split('/wiki/')[1]||'').replace(/_/g,' ')}catch(e){return ''}}
var CC_BY_SA='https://creativecommons.org/licenses/by-sa/4.0/';
/* v18 (rights rule 10): an Isidore author name opens an Isidore Index search, where each record's rights badge decides its links; never a raw isidore.co folder listing */
/* v18.2: an Isidore Index author link searches the name as the books carry it (hub.isidore `a`, else `n`) and shows all subjects */
function isoName(i){return typeof i==='string'?i:(i.a||i.n)}
function isoAuthorHref(i){return '#/isidore/author='+encodeURIComponent(isoName(i))}
var ISO_NOTE='Bibliotheca Catholica does not host, and does not vouch for, any file at isidore.co.';
function host(u){try{return new URL(u).hostname.replace(/^www\./,'')}catch(e){return ''}}
function fav(u){var h=host(u);if(!h)return '';var ch=h.replace(/^[^a-z0-9]+/i,'').charAt(0).toUpperCase()||'B';return '<span class="fav-wrap" aria-hidden="true"><span class="fav fav-fb">'+esc(ch)+'</span><img class="fav fav-img" loading="lazy" alt="" src="https://www.google.com/s2/favicons?domain='+encodeURIComponent(h)+'&sz=64" onload="if(this.naturalWidth>16)this.classList.add(\'on\')" onerror="this.remove()"></span>'}
function badges(a,max){var t=a.tags.filter(function(x){return TAGL[x]});t.sort(function(x,y){return TAGF.indexOf(x)-TAGF.indexOf(y)});return '<div class="badges">'+t.slice(0,max||4).map(function(x){return '<span class="badge '+x+'">'+esc(x==='doctor'?'Doctor':TAGL[x])+'</span>'}).join('')+'</div>'}
var TAN_REFERRAL='https://lddy.no/1qbrw';
function extRel(u){return u===TAN_REFERRAL?'noopener sponsored':'noopener'}
function rcard(r,sect){if(r.url===TAN_REFERRAL)return '<div class="rcard"><div class="rc-top">'+fav('https://tanbooks.com/')+'<h3>'+esc(r.name)+'</h3></div><p>'+esc(r.desc)+'</p><p class="buy-tan"><a class="buy-b" href="'+esc(r.url)+'" target="_blank" rel="noopener sponsored">Browse TAN Books</a></p></div>';
 var inner='<div class="rc-top">'+fav(r.url)+'<h3>'+esc(r.name)+'</h3></div><p>'+esc(r.desc)+'</p><div class="host">'+esc(host(r.url))+'</div>';
 var ask=sect==='magisterium'&&/^(?:[a-z0-9-]+\.)*vatican\.va$/i.test(host(r.url))&&window.SITE_COPY&&window.SITE_COPY.askButton;
 if(ask)return '<div class="rcard rcard-ask"><a href="'+esc(r.url)+'" target="_blank" rel="noopener">'+inner+'</a>'+window.SITE_COPY.askButton+'</div>';
 return '<a class="rcard" href="'+esc(r.url)+'" target="_blank" rel="noopener">'+inner+'</a>'}
/* P1 (2026-11-29): a group link (data-nav lists its sections) is underlined for any of its sections; aria-current marks only the
   link to the page actually shown */
function setNav(k){var r='/'+String(location.hash.replace(/^#\/?/,'')||window.BC_BOOT||'').split('?')[0].replace(/\/+$/,'')+'/';
  document.querySelectorAll('.mainnav a').forEach(function(a){var g=a.dataset.nav,active=!!(g&&k&&(' '+g+' ').indexOf(' '+k+' ')>=0),here=k!==''&&a.getAttribute('href')===r;if(g)a.classList.toggle('on',active);if(here&&!g)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});$('#mainnav').classList.remove('open');$('#menuBtn').setAttribute('aria-expanded','false');$('#menuBtn').setAttribute('aria-label','Open menu');if(!/^#\/?search/.test(location.hash)&&String(location.pathname||'').indexOf('/search')!==0&&typeof searchOpen==='function')searchOpen(false)}

/* P2 (2026-11-29): a Copy button beside each sample Magisterium AI question. Added only when the clipboard is available
   (without JavaScript the questions are plain text to select); a <button>, not a link, so analytics.js sends nothing. */
function copyQs(root){if(!(navigator.clipboard&&navigator.clipboard.writeText)&&!(document.queryCommandSupported&&document.queryCommandSupported('copy')))return;Array.prototype.forEach.call(root.querySelectorAll('.study-partner-qs li'),function(li){if(li.querySelector('.sp-copy'))return;var q=li.textContent.trim(),b=document.createElement('button');
  b.type='button';b.className='sp-copy';b.textContent='Copy';b.dataset.q=q;b.setAttribute('aria-label','Copy the question: '+q);li.appendChild(document.createTextNode(' '));li.appendChild(b)})}
function copyText(t){/* the Clipboard API, else a hidden textarea and execCommand (older browsers, embedded views) */
  function legacy(){var ta=document.createElement('textarea'),ok=false;ta.value=t;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();try{ok=document.execCommand('copy')}catch(e){}ta.remove();return ok?Promise.resolve():Promise.reject(Error('copy'))}
  return navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(t).catch(legacy):legacy()}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.sp-copy');if(!b)return;var st=$('#sp-copy-status');
  function reset(){setTimeout(function(){b.textContent='Copy';b.classList.remove('done')},2500)}
  copyText(b.dataset.q).then(function(){b.textContent='Copied';b.classList.add('done');if(st)st.textContent='Question copied. Paste it into Magisterium AI.';reset()}).catch(function(){b.textContent='Select the text to copy';if(st)st.textContent='Could not copy. Select the question and copy it.';reset()})});
var PLAIN_BAND_KEYS=['about','editions','rights','credits','support','search','takedown','licensing','policy','disclosure','data'];  /* utility pages open on the plain oxblood band; tools/build_static.py PLAIN_BAND_ROUTES is the static twin */
function render(html,k){main.innerHTML=html;oneDiscl();copyQs(main);if(k&&PLAIN_BAND_KEYS.indexOf(k)>=0){var ph=main.querySelector('.page-head:not(.has-art)');if(ph)ph.className+=' has-art plain-band'}if(window.BCSeason)window.BCSeason(main);setNav(k);window.scrollTo(0,0);document.title=(k?($('.page-head h1')||{}).textContent||'':'')+(k?' · ':'')+'Bibliotheca Catholica'}

/* ---------- search index ---------- */
var IDX=[];
A.forEach(function(a){IDX.push({type:'Author',t:a.name,s:dates(a)+' · '+a.desc,h:'#/author/'+a.id,x:norm(a.name+' '+a.tags.join(' ')+' '+a.desc+' '+a.wikiDesc+' '+ERA[a.era].label),w:3});
  a.works.forEach(function(w){IDX.push({type:'Work',t:w.title,s:a.name+' · New Advent',h:w.url,ext:1,x:norm(w.title+' '+a.name),w:2})})});
D.resources.forEach(function(r){IDX.push({type:SECTIONS[r.section].t,t:r.name,s:r.category+' · '+r.desc,h:r.url,ext:1,x:norm(r.name+' '+r.category+' '+r.desc+' '+r.tags.join(' ')+' '+r.section),w:2.5})});
if(PR)PR.groups.forEach(function(g){g.items.forEach(function(p){IDX.push({type:'Prayer',t:p.t,s:g.t+' · '+p.en.slice(0,110)+'…',h:'#/prayers/'+p.id,x:norm(p.t+' prayer '+g.t+' '+p.en+' '+(p.la||'')),w:3})})});
function isoIdx(L){L.forEach(function(i){IDX.push({type:'Isidore Index author',t:isoName(i),s:'Author name in the isidore.co catalog: opens their books in the Isidore Index, with rights badges',h:isoAuthorHref(i),x:norm(i.n+(i.a?' '+i.a:'')),w:1})});}
var searchScope='all';
IDX=IDX.concat(window.BCLibrary.entries);
function search(q,lim){return window.BCSearch.search(IDX,q,searchScope,lim)}
function searchHref(q){return '#/search/'+encodeURIComponent(q)+'?scope='+searchScope}
function hl(s,q){var t=norm(q).split(/\s+/).filter(function(x){return x.length>1});if(!t.length)return esc(s);var src=esc(s),n='',at=[];/* v18.2: fold one character at a time so marks land on the right letters even when a fold changes length (æ to ae) */for(var j=0;j<src.length;j++){var c=src[j].replace(/[łŁøØđĐðÐþÞæÆœŒßıħĦ]/g,function(x){return FOLD[x]}).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();for(var k=0;k<c.length;k++){n+=c[k];at.push(j)}}var marks=[];t.forEach(function(k){var i=n.indexOf(k);while(i>=0){marks.push([at[i],at[i+k.length-1]+1]);i=n.indexOf(k,i+k.length)}});if(!marks.length)return src;marks.sort(function(a,b){return a[0]-b[0]});var r='',p=0;marks.forEach(function(m){if(m[0]<p)return;r+=src.slice(p,m[0])+'<mark>'+src.slice(m[0],m[1])+'</mark>';p=m[1]});return r+src.slice(p)}

/* ---------- isidore.co book catalog (lazy) ---------- */
var B=null,BWAIT=[],BLOADING=false;
/* Rights (v16): rightsOf(b) gives {status,evidence,checked}; canHost(b) is true only for public_domain_us, open_license, and
   permission_granted. Download, files, and reader links are shown ONLY when canHost(b); otherwise link to the isidore.co book page. */
var RT=window.BCRights;function rightsOf(b){return b._r||(b._r=RT.record(b.id))}function canHost(b){return RT.hostable(rightsOf(b).status)}
function loadBooks(cb){if(B){cb&&cb();return}if(cb)BWAIT.push(cb);if(BLOADING)return;BLOADING=true;
  function done(){var R=window.BOOKS_DATA;if(!R){var el=document.getElementById('books-json');if(el){try{R=JSON.parse(el.textContent)}catch(e){}}}
    if(!R){BLOADING=false;BWAIT.splice(0).forEach(function(f){try{f(true)}catch(e){}});return}
    B=prepBooks(R);addBooksToIdx();BWAIT.splice(0).forEach(function(f){f()})}
  var left=2;function one(){if(--left===0)done()}
  RT.load(one);/* rights badges (data/rights.js); if it fails, every record stays "unknown": no file links */
  if(window.BOOKS_DATA||document.getElementById('books-json')){setTimeout(one,0);return}
  var s=document.createElement('script');s.src='data/books.js';s.onload=one;s.onerror=one;document.head.appendChild(s)}
function predSub(t,id){t=String(t).normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[\\\/:*?"<>|]/g,'_');return t.slice(0,95).trim()+' ('+id+')'}
function encPath(s){return encodeURIComponent(s).replace(/[!'()*]/g,function(c){return '%'+c.charCodeAt(0).toString(16).toUpperCase()})}
var LANGN={eng:'English',lat:'Latin',fra:'French',ita:'Italian',spa:'Spanish',deu:'German',por:'Portuguese',grc:'Ancient Greek',ell:'Greek',nld:'Dutch',pol:'Polish',heb:'Hebrew',rus:'Russian',hun:'Hungarian',cat:'Catalan',ara:'Arabic',syr:'Syriac',cop:'Coptic',lit:'Lithuanian',ces:'Czech',slk:'Slovak',hrv:'Croatian',slv:'Slovenian',gle:'Irish',ina:'Interlingua',epo:'Esperanto',swe:'Swedish',dan:'Danish',nor:'Norwegian',fin:'Finnish',jpn:'Japanese',zho:'Chinese',kor:'Korean',ukr:'Ukrainian',arm:'Armenian',hye:'Armenian',chu:'Church Slavonic',und:'Undetermined',hbo:'Hebrew (Ancient)',syc:'Syriac',ile:'Interlingua (Peano)',fas:'Persian',fro:'Old & Middle French',enm:'Middle English'};
function prepBooks(R){var L=R.books.map(function(r){var o={id:r[0],t:r[1],a:r[2].map(function(i){return R.authors[i]}),y:r[3]||0,tg:r[4].map(function(i){return R.tags[i]}),se:r[5]>=0?R.series[r[5]]:'',si:r[6],f:r[7]?r[7].split('|'):[],fo:R.folders[r[8]],sub:r[9]||predSub(r[1],r[0]),lg:r[10]?r[10].split(','):[],pub:r[11]>=0?R.publishers[r[11]]:'',er:(r[12]!=null&&r[12]>=0&&R.eras)?R.eras[r[12]%100]:'',eri:r[12]>=100};
   o.an=o.a.map(function(x){return x[0]}).join(' & ');o.x=[o.t].concat(o.a.map(function(x){return x[0]}),[o.se],o.tg,[o.pub,o.y]).map(isoNorm).join(' ');/* v18.2: each field folded on its own, so initials never merge across fields ("J." then "D. C. Heath") */o.tn=norm(o.t);o.ts=o.tn.replace(/^[^a-z0-9]+/,'').replace(/^(the|a|an) /,'');return o});
  var BY={};L.forEach(function(b){b.a.forEach(function(x){if(x[1]&&AID[x[1]]){(BY[x[1]]=BY[x[1]]||[]).push(b)}})});
  var langs={},fmts={};L.forEach(function(b){b.lg.forEach(function(l){langs[l]=(langs[l]||0)+1});b.f.forEach(function(f){fmts[f]=(fmts[f]||0)+1})});
  var ids={};L.forEach(function(b){ids[b.id]=b});return {list:L,ids:ids,by:BY,langs:langs,fmts:fmts,server:R.server,base:R.base,count:R.count}}
function bookUrl(b){return B.server+'legacy/book/'+b.id+'/CalibreLibrary'}
function bookAppUrl(b){return B.server+'#book_id='+b.id+'&library_id=CalibreLibrary&panel=book_details'}
function bookFiles(b){return B.base+encPath(b.fo)+'/'+encPath(b.sub)+'/'}
function addBooksToIdx(){B.list.forEach(function(b){var ef=efOf(b.id);IDX.push({type:'Book',t:b.t,s:(ef?'Context note: '+(EFL.categories[ef.flag]||ef.flag)+' · ':'')+(b.an||'Unknown')+(b.y?' · '+b.y:'')+(b.se?' · '+b.se+(b.si?' #'+b.si:''):'')+' · Rights: '+RT.STATUSES[rightsOf(b).status].label+(canHost(b)?' · '+b.f.join(', '):''),h:'#/isidore/book/'+b.id,x:b.x,w:ef?0.75:1.5})})}
function bookAuthors(b){if(!b.a.length)return '<span class="muted">Unknown</span>';return b.a.map(function(x){return x[1]&&AID[x[1]]?'<a class="b-au linked" href="#/author/'+x[1]+'" title="Author page on this site">'+esc(x[0])+'</a>':'<a class="b-au" href="#/isidore/author='+encodeURIComponent(x[0])+'" data-author="'+esc(x[0])+'">'+esc(x[0])+'</a>'}).join(' <span class="amp">&amp;</span> ')}
var EFL=window.EDITORIAL_FLAGS||{books:{},categories:{}};
function efOf(id){return EFL.books[String(id)]||null}
function efBadge(id){var f=efOf(id);return f?' <a class="ef-badge" href="#/policy" title="This record carries an editorial context note">Context note: '+esc(EFL.categories[f.flag]||f.flag)+'</a>':''}
function efBox(id){var f=efOf(id);if(!f)return '';
  return '<aside class="ef-box" role="note" aria-label="Editorial context note"><div class="ef-h"><span class="ef-cat">'+esc(EFL.categories[f.flag]||f.flag)+'</span> Editorial context note</div><p>'+esc(f.note)+'</p>'+
   EFL.disclaimer.quotes.map(function(x){return '<blockquote class="dh-quote"><p>“'+esc(x.text)+'”</p><footer>('+esc(x.cite)+')</footer></blockquote>'}).join('')+
   '<p class="small">Source: <a href="'+esc(EFL.disclaimer.source)+'" target="_blank" rel="noopener">Dignitatis Humanae, vatican.va</a> · Listing is not endorsement: see our <a href="#/policy">Fidelity &amp; Editorial Policy</a>. This record is kept for historical study and is never featured.</p></aside>'}
function policy(){render(EFL.policy_html||'<h1>Fidelity &amp; Editorial Policy</h1>','policy')}
/* /rights, /takedown, and /licensing: HTML from tools/rights_pages.py via data/rights-pages.js (same source as the static pages) */
// Design refresh (November 17, 2026): the licensing page's "On this page" buttons scroll to a section and move focus to its heading
// (buttons, not #anchors, which the hash router would read as a route).
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-print]');if(b){window.print();return}b=e.target.closest&&e.target.closest('.lic-j');if(!b)return;var t=document.getElementById(b.dataset.jump);if(!t)return;t.scrollIntoView({block:'start'});var h=t.querySelector('h2')||t.querySelector('input');if(h)h.focus({preventScroll:true})});
/* Steering C (2026-11-03): help guides. Same HTML as the static /guides/<slug>/ page (data/guides.js from tools/guide_pages.py). */
function guidePage(k){if(!k){location.replace('#/reading');return}render('<div class="loading">Loading…</div>','');lazy('guides.js','GUIDES',function(G){var cur=(location.hash.replace(/^#\/?/,'')||(window.BC_BOOT||'')).split('?')[0];if(cur!=='guides/'+k)return;var g=G&&G[k];
  if(!g){render('<div class="empty"><h2>Not found</h2><p><a href="/guides/epub-on-your-device/">Read an EPUB on your device</a> · <a href="#/">Return home</a></p></div>','');return}render(g.html,'');document.title=g.title+' · Bibliotheca Catholica'})}
function rightsPage(k){render('<div class="loading">Loading…</div>','policy');lazy('rights-pages.js','RIGHTS_PAGES',function(P){if(location.hash.replace(/^#\/?/,'').split(/[\/?]/)[0]!==k&&!(window.BC_BOOT===k&&!location.hash))return;
  render(P&&P[k]||'<div class="empty">This page could not be loaded. <a href="/'+k+'/">Open the plain version</a>.</div>','policy');document.title=(k==='rights'?'Rights & Permissions':k==='licensing'?'Licensing & credits':'Takedown requests')+' · Bibliotheca Catholica'})}
function brow(b,q){return '<div class="brow"><div class="b-main"><a class="b-title" href="#/isidore/book/'+b.id+'" data-rights="'+rightsOf(b).status+'">'+(q?hl(b.t,q):esc(b.t))+'</a>'+efBadge(b.id)+
  '<div class="b-meta">'+bookAuthors(b)+(b.y?' <span class="dot">·</span> '+b.y:'')+(b.se?' <span class="dot">·</span> <i>'+esc(b.se)+(b.si?' #'+b.si:'')+'</i>':'')+(b.pub?' <span class="dot">·</span> <span class="muted">'+esc(b.pub)+'</span>':'')+(b.er?' <span class="dot">·</span> <span class="era-tag">'+esc(eraLabel(b.er))+'</span>':'')+'</div>'+
  (isoSubj(b).length?'<div class="b-tags">'+isoSubj(b).slice(0,4).map(function(t){return '<button class="b-tag" data-tag="'+esc(t)+'">'+esc(t)+'</button>'}).join('')+'</div>':'')+'</div>'+
  '<div class="b-side"><div class="b-fmts">'+(b.f.length?esc(b.f.slice(0,5).map(function(f){return f.replace('_',' ')}).join(' · ')):'No files listed')+(b.lg.length?'<span class="lang">'+esc(b.lg.map(function(l){return LANGN[l]||l}).join(', '))+'</span>':'')+'</div>'+
  '<div class="b-links">'+(typeof isoHostedWork==='function'&&isoHostedWork(b.id)?'<a class="b-read-here" href="/work/'+esc(isoHostedWork(b.id))+'/">Read here</a>':'')+'<a href="#/isidore/book/'+b.id+'">Details</a>'+(canHost(b)?(b.f.length?'<a href="'+esc(bookFiles(b))+'" target="_blank" rel="noopener">Files</a>':''):'<a href="'+esc(bookUrl(b))+'" target="_blank" rel="noopener">isidore.co</a>')+'</div></div></div>'}
var OFFT=/mathemat|physics|physique|computer|programming|\blie (theory|group|algebra)|^lie|differential|calculus|algebra|mechanics|electro|electric|magnetism|quantum|astronom|astrophys|cosmolog|chemistry|relativity|thermodynam|gravity|plasma|linux|unix|networking|^security$|cryptograph|artificial intelligence|machine learning|data science|data processing|bitcoin|cooking|vegan|nutrition|health & fitness|diet|amateur radio|prepper|e-commerce|software|operating systems|open source|algorithms|combinatoric|geometry|symmetry|perturbation|celestial|satisfiab|^sat$|^c$|^web$|information technology|system administration|discrete math|group theory|mathematical|analysis$|acoustics|electronics|engineering|business|leadership|self-help|personal growth|gardening|^google$|sample book|amazon\.com|intellectual property|creative commons|biology|life sciences|embryology|medical|musical instruments|vocal technique/i;
var RELT=/relig|theolog|cathol|christ|church|saint|\bst\.|bible|biblic|liturg|spiritu|prayer|pope|papa|papal|thom|aquin|dominic|mary|virgin|scholast|apolog|catech|\bmass\b|chant|canon|monast|mystic|sacrament|god|jesus|devot|council|vatican|trent|ecclesi|moral|natural law|virtue|marriage|celibacy|sermon|patrist|fathers|creed|missal|divine office|rosary|grace|faith|jesuit|franciscan|benedictine|carmelit|duhem|jaki/i;
/* P1 (2026-11-29): titles count too, so untagged off-topic books (Dutch Oven, Blender, FreeBSD, ChatGPT, Bitcoin) are hidden by
   default. OFFN and RELN are whole-word title tests on the accent-folded title; an author with a page here or a Catholic subject
   tag or title word keeps a book visible. */
var OFFN=/\b(bitcoin|cryptocurrenc\w*|crypto-?currenc\w*|blockchain|satoshi|chatgpt|copilot|gpt-?\d\w*|prompt engineering|large language models?|machine learning|deep learning|neural networks?|tensorflow|artificial intelligence|freebsd|openbsd|netbsd|linux|unix|ubuntu|debian|openssl|gnuplot|inkscape|gimp|photoshop|python|javascript|java|c\+\+|golang|perl|php|sql|html5?|css|programming|programmers?|algorithms?|software|blender|dutch oven|cook(ing|book|books)?|recipes?|baking|breakfasts|desserts|vegan|keto|nutrition|fitness|calculus|algebras?|geometry|differential equations?|lie groups?|lie algebras?|quantum|thermodynamics|electrodynamics|electromagnetism|physics|mathematics?|mathematical|statistics|probability|topology|investing|stock market|trading|startups?|marketing|e-?commerce|networking|cybersecurity|hacking|hackers?|kubernetes|docker|amateur radio|ham radio|hvac|prepper|preppers|regular expressions?|data science|computer science|computers?|operating systems?)\b/i;
var RELN=/\b(god|gods|jesus|christ|christian\w*|christendom|catholic\w*|church|churches|saints?|st\.|bible|biblical|gospels?|scriptures?|liturg\w*|spiritu\w*|pray\w*|popes?|papal|papacy|aquinas|thomis\w*|dominican\w*|mary|virgin\w*|scholastic\w*|apolog\w*|catech\w*|mass|chant|monast\w*|monks?|nuns?|mystic\w*|sacrament\w*|devotion\w*|councils?|vatican|trent|ecclesi\w*|theolog\w*|religio\w*|faith|grace|sermons?|homil\w*|patristic\w*|fathers|creed|missal|breviary|rosary|jesuits?|franciscans?|benedictines?|carmelit\w*|soul|souls|heaven|hell|purgatory|angels?|virtues?|natural law|canon law|metaphysic\w*|duhem|jaki|summa|augustin\w*|bonaventur\w*|apostles?|holy|sacred|divine|eucharist\w*|priest\w*|bishops?|cardinal|deus|dominus|domini|sancti|sanctus|ecclesia\w*|theologia\w*|kirche|eglise|chiesa|iglesia)\b/i;
function offTopic(b){if(b._off!=null)return b._off;var t=String(b.t).normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  var offT=OFFN.test(t),rel=b.a.some(function(x){return x[1]})||RELN.test(t)||(!offT&&b.tg.some(function(x){return RELT.test(x)}));  /* RELT is a substring test ("Virtuelle" holds "virtue"), so it cannot rescue an off-topic title */
  b._off=!rel&&(offT||b.tg.some(function(x){return OFFT.test(x)}));return b._off}
/* Canonical subjects and source/format notes from the raw catalog tags (scripts/isidore-subjects.js); display only */
function isoSubj(b){if(!b._cs){var S=window.BCIsoSubjects,o=S?S.of(b.tg):{subjects:[],meta:[]};b._cs=o.subjects;b._mt=o.meta}return b._cs}
function isoMeta(b){isoSubj(b);return b._mt}
function hasSubj(b,t){return isoSubj(b).indexOf(t)>=0||b.tg.indexOf(t)>=0}
/* Curated order (the default): books by an author with a page here, then books matched to a reading-room work, then
   Catholic subjects, then English; A to Z within each */
function isoRank(b){if(b._rk==null){var s=0;if(b.a.some(function(x){return x[1]&&AID[x[1]]}))s+=4;if(isoMatched()[b.id])s+=3;if(!offTopic(b)&&isoSubj(b).some(function(t){return t!=='Science & mathematics'&&t!=='Computing & technology'&&t!=='Health, food & home'}))s+=1;if(b.lg.indexOf('eng')>=0)s+=1;b._rk=s}return b._rk}
var IMB=null;function isoMatched(){if(IMB)return IMB;IMB={};var M=(window.ISIDORE_MATCHES||{}).matches||{};Object.keys(M).forEach(function(w){(M[w]||[]).forEach(function(x){IMB[x.id]=1})});return IMB}
var IMW=null;function isoHostedWork(id){if(!IMW){IMW={};var M=(window.ISIDORE_MATCHES||{}).matches||{},L=(window.LIBRARY_DATA||{}).works||[],H={};L.forEach(function(w){if((w.editions||[]).some(function(e){return e.text&&!e.retired}))H[w.id]=1});Object.keys(M).forEach(function(wid){if(!H[wid])return;(M[wid]||[]).forEach(function(x){if(!IMW[x.id])IMW[x.id]=wid})})}return IMW[id]||''}
var BF={q:'',fmt:'',lang:'',era:'',tag:'',sort:'rel',linked:false,ontopic:true};
function bfReset(){BF.q='';BF.fmt='';BF.lang='';BF.era='';BF.tag='';BF.linked=false;BF.ontopic=true;BF.sort='rel'}
function eraLabel(id){return ERA[id]?ERA[id].label:id}
var OFF_SUBJ={'Science & mathematics':1,'Computing & technology':1,'Health, food & home':1};
function tagOffTopic(t){return !!(OFF_SUBJ[t]||OFFT.test(t))}
function books(arg){
  var qArg=false,authorArg=false;if(arg!=null&&arg!==''){var m=/^(lang|era|fmt|tag|q|author)=(.*)$/.exec(arg);bfReset();if(m&&m[1]==='author'){BF.q=m[2];BF.ontopic=false;authorArg=true}else if(m){BF[m[1]==='q'?'q':m[1]]=m[2];qArg=m[1]==='q'}else{BF.q=arg;qArg=true};if(BF.tag&&tagOffTopic(BF.tag))BF.ontopic=false}
  var open=(BF.era||BF.lang||BF.tag||BF.fmt||BF.linked||!BF.ontopic||BF.sort!=='rel')?' open':'';
  var h='<div class="page-head isx-head"><div class="eyebrow">Index Isidorianus</div><h1>The Isidore Index</h1><p class="lede">'+(window.BOOKS_COUNT||6633).toLocaleString()+' books from the <a href="https://isidore.co/calibre" target="_blank" rel="noopener">St. Isidore e-book library</a>, each with its <a href="#/rights">rights status</a>.</p><div class="isx-tabs"><a class="on" href="#/isidore">Books</a><a href="#/isidore/folders">Authors A–Z ('+D.isidoreCount.toLocaleString()+')</a></div></div>'+
   '<div class="toolbar isx-tools"><input type="search" id="bk-q" aria-label="Search the Isidore Index" placeholder="Search titles, authors, series, subjects…" value="'+esc(BF.q)+'">'+
   '<details class="isx-refine"'+open+'><summary>Refine</summary><div class="isx-sel"><label>Sort<select id="bk-sort"><option value="rel">Curated: authors with a page here first</option><option value="title">English first, A Z</option><option value="az">Title A Z (all languages)</option><option value="author">Author A Z</option><option value="old">Oldest catalog date</option><option value="new">Newest catalog date</option></select></label>'+
   '<label>Era<select id="bk-era"><option value="">All eras</option></select></label>'+
   '<label>Language<select id="bk-lang"><option value="">All languages</option></select></label>'+
   '<label>Subject<select id="bk-tag"><option value="">All subjects</option></select></label></div>'+
   '<div class="filter-row"><label>Format</label><div class="chips" id="bk-fmt"></div></div>'+
   '<div class="filter-row"><label>Show</label><div class="chips"><button class="chip'+(BF.ontopic?' on':'')+'" id="bk-ontopic" title="Hide maths, computing, cooking, and other off-topic books that share the isidore.co shelves">Catholic &amp; related subjects only</button><button class="chip'+(BF.linked?' on':'')+'" id="bk-linked" title="Only books by authors who have a page on this site">Authors with a page here</button><button class="chip" id="bk-clear">Clear filters</button></div></div></details></div>'+
   '<p class="notice isx-notice">Records are imported from isidore.co as supplied and are not individually reviewed; inclusion is not a recommendation. '+ISO_NOTE+' Download buttons appear only for books marked public domain (US), open license, or permission granted. Read here opens our hosted edition; Files opens the downloadable files on isidore.co; isidore.co opens the catalog entry there. See the <a href="#/policy">Fidelity &amp; Editorial Policy</a>, or <a href="#/library">the reading room</a> for texts you can read here.</p>'+
   '<div class="result-meta" id="bk-meta">Loading the catalog…</div><div class="blist" id="bk-out"></div><div class="bk-more-wrap"><button class="btn ghost" id="bk-more" hidden>Show more</button></div>'+
   '<p class="notice isx-note">Era comes from the author’s page here, or from life dates in the catalog’s author name (marked “inferred”). Catalog dates are often scan or reprint dates and say nothing about copyright. <a href="#/data">Open Data</a></p>';
  render(h,'isidore');
  loadBooks(function(err){if(err){$('#bk-meta').textContent='The book catalog could not be loaded.';return}if(!$('#bk-out'))return;
    var shown=60,cur=[];
    function base(skip){var toks=isoNorm(BF.q).split(/\s+/).filter(Boolean);return B.list.filter(function(b){
        if(skip!=='fmt'&&BF.fmt&&b.f.indexOf(BF.fmt)<0)return false;if(skip!=='lang'&&BF.lang&&b.lg.indexOf(BF.lang)<0)return false;if(skip!=='tag'&&BF.tag&&!hasSubj(b,BF.tag))return false;
        if(skip!=='era'&&BF.era&&b.er!==BF.era)return false;
        if(BF.linked&&!b.a.some(function(x){return x[1]}))return false;if(BF.ontopic&&offTopic(b))return false;
        for(var j=0;j<toks.length;j++)if(b.x.indexOf(toks[j])<0)return false;return true})}
    function counts(L,fn){var c={};L.forEach(function(b){fn(b).forEach(function(v){if(v)c[v]=(c[v]||0)+1})});return c}
    function facets(){
      var ce=counts(base('era'),function(b){return [b.er]});$('#bk-era').innerHTML='<option value="">All eras</option>'+D.eras.filter(function(e){return ce[e.id]||BF.era===e.id}).map(function(e){return '<option value="'+e.id+'">'+esc(e.label)+' ('+(ce[e.id]||0).toLocaleString()+')</option>'}).join('');$('#bk-era').value=BF.era;
      var cl=counts(base('lang'),function(b){return b.lg});var ll=Object.keys(cl).sort(function(a,b){return cl[b]-cl[a]});if(BF.lang&&ll.indexOf(BF.lang)<0)ll.unshift(BF.lang);
      $('#bk-lang').innerHTML='<option value="">All languages ('+ll.length+')</option>'+ll.map(function(l){return '<option value="'+esc(l)+'">'+esc(LANGN[l]||l)+' ('+(cl[l]||0).toLocaleString()+')</option>'}).join('');$('#bk-lang').value=BF.lang;
      var ct=counts(base('tag'),isoSubj),SL=(window.BCIsoSubjects||{list:[]}).list;var tl=SL.filter(function(t){return ct[t]}).sort(function(a,b){return (ct[b]-ct[a])||(SL.indexOf(a)-SL.indexOf(b))});if(BF.tag&&tl.indexOf(BF.tag)<0){tl.unshift(BF.tag);if(!ct[BF.tag])ct[BF.tag]=base('').length}
      $('#bk-tag').innerHTML='<option value="">All subjects</option>'+tl.map(function(t){return '<option value="'+esc(t)+'">'+esc(t)+' ('+(ct[t]||0).toLocaleString()+')</option>'}).join('');$('#bk-tag').value=BF.tag;
      var cf=counts(base('fmt'),function(b){return b.f});var fl=Object.keys(B.fmts).sort(function(a,b){return B.fmts[b]-B.fmts[a]}).slice(0,9);
      $('#bk-fmt').innerHTML='<button class="chip'+(BF.fmt?'':' on')+'" data-f="">Any</button>'+fl.map(function(f){return '<button class="chip'+(BF.fmt===f?' on':'')+'" data-f="'+esc(f)+'">'+esc(f.replace('_',' '))+' <span class="small">'+(cf[f]||0).toLocaleString()+'</span></button>'}).join('')}
    function sortL(L){var toks=norm(BF.q).split(/\s+/).filter(Boolean);
      if(BF.sort==='new')return L.sort(function(a,b){return (b.y||0)-(a.y||0)});
      if(BF.sort==='old')return L.sort(function(a,b){return (a.y||9999)-(b.y||9999)});
      if(BF.sort==='author')return L.sort(function(a,b){return norm(a.an||'~').localeCompare(norm(b.an||'~'))});
      if(BF.sort==='az')return L.sort(function(a,b){return a.ts.localeCompare(b.ts)});
      if(toks.length){var nq=norm(BF.q);return L.map(function(b){var s=0;if(b.tn===nq)s+=20;else if(b.tn.indexOf(nq)===0)s+=10;else if(b.tn.indexOf(nq)>=0)s+=6;toks.forEach(function(t){if(b.tn.indexOf(t)>=0)s+=2});if(b.lg.indexOf('eng')>=0)s+=0.5;if(BF.sort==='rel')s+=isoRank(b)/4;return [s,b]}).sort(function(a,b){return b[0]-a[0]}).map(function(x){return x[1]})}
      if(BF.sort==='title')return L.sort(function(a,b){var ea=a.lg.indexOf('eng')>=0?0:1,eb=b.lg.indexOf('eng')>=0?0:1;return (ea-eb)||a.ts.localeCompare(b.ts)});
      return L.sort(function(a,b){return (isoRank(b)-isoRank(a))||a.ts.localeCompare(b.ts)})}
    function draw(reset){if(reset){shown=60;cur=sortL(base(''));facets()}
      var f=[];if(BF.era)f.push(eraLabel(BF.era));if(BF.lang)f.push(LANGN[BF.lang]||BF.lang);if(BF.tag)f.push('“'+BF.tag+'”');if(BF.fmt)f.push(BF.fmt.replace('_',' '));
      $('#bk-meta').innerHTML='<b>'+cur.length.toLocaleString()+'</b> of '+B.list.length.toLocaleString()+' books'+(f.length?' · '+esc(f.join(' · ')):'')+(BF.ontopic?' <span class="muted">(off-topic subjects hidden)</span>':'')+(BF.q?' matching “'+esc(BF.q)+'”':'');
      $('#bk-out').innerHTML=cur.length?cur.slice(0,shown).map(function(b){return brow(b,BF.q)}).join(''):'<div class="empty">No books match. Try clearing a filter.</div>';
      $('#bk-more').hidden=shown>=cur.length;$('#bk-more').textContent='Show more ('+(cur.length-shown).toLocaleString()+' remaining)'}
    if(BF.tag&&BF.ontopic&&!base('').length){BF.ontopic=false;var ob=$('#bk-ontopic');if(ob)ob.classList.remove('on')}
    $('#bk-sort').value=BF.sort;draw(true);
    /* v18.3: an author= link is a page view, not a search: no search event, and its name is not counted unless the reader changes it */
    var lastTerm=authorArg?cleanTerm(BF.q):'';function trackQ(){var t=cleanTerm(BF.q);if(t.length<2||t===lastTerm||!$('#bk-out'))return;lastTerm=t;track('search',{search_term:t,search_scope:'Isidore Index',results_count:cur.length})}
    if(qArg)trackQ();
    function fil(n,v){track('filter_use',{filter_name:n,filter_value:v===''||v==null?'All':String(v),filter_scope:'isidore'})}
    var tm,tq;$('#bk-q').addEventListener('input',function(e){BF.q=e.target.value;clearTimeout(tm);tm=setTimeout(function(){draw(true)},140);clearTimeout(tq);tq=setTimeout(trackQ,1500)});
    [['#bk-sort','sort'],['#bk-lang','lang','Language'],['#bk-era','era','Era'],['#bk-tag','tag','Subject']].forEach(function(x){$(x[0]).addEventListener('change',function(e){BF[x[1]]=e.target.value;draw(true);if(x[2])fil(x[2],e.target.value)})});
    $('#bk-fmt').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;BF.fmt=b.dataset.f;draw(true);fil('Format',BF.fmt||'Any')});
    $('#bk-linked').addEventListener('click',function(e){BF.linked=!BF.linked;e.currentTarget.classList.toggle('on',BF.linked);draw(true);fil('Linked',BF.linked?'on':'off')});
    $('#bk-ontopic').addEventListener('click',function(e){BF.ontopic=!BF.ontopic;e.currentTarget.classList.toggle('on',BF.ontopic);draw(true);fil('On-topic',BF.ontopic?'on':'off')});
    $('#bk-clear').addEventListener('click',function(){bfReset();$('#bk-q').value='';$('#bk-sort').value='rel';$('#bk-linked').classList.remove('on');$('#bk-ontopic').classList.add('on');draw(true)});
    $('#bk-more').addEventListener('click',function(){shown+=120;draw(false)});
    $('#bk-out').addEventListener('click',function(e){var t=e.target.closest('.b-tag');if(t){BF.tag=t.dataset.tag;if(tagOffTopic(BF.tag)){BF.ontopic=false;$('#bk-ontopic').classList.remove('on')}draw(true);fil('Tag',BF.tag);window.scrollTo({top:0,behavior:'smooth'});return}
      var a=e.target.closest('.b-au[data-author]');if(a){e.preventDefault();bfReset();BF.q=a.dataset.author;BF.ontopic=false;lastTerm=cleanTerm(BF.q);$('#bk-q').value=BF.q;$('#bk-sort').value='rel';$('#bk-linked').classList.remove('on');$('#bk-ontopic').classList.remove('on');draw(true);window.scrollTo({top:0,behavior:'smooth'})}});
  });
}
function dlUrl(b,f){return B.server+'get/'+encodeURIComponent(f)+'/'+b.id+'/CalibreLibrary'}
function bookDetail(id){
  render('<div class="loading">Loading book…</div>','isidore');
  loadBooks(function(err){if(err){main.innerHTML='<div class="empty">The book catalog could not be loaded.</div>';return}
    var b=B.ids[id];if(!b)return notfound();
    var same=[];b.a.forEach(function(x){B.list.forEach(function(o){if(o!==b&&same.indexOf(o)<0&&o.a.some(function(y){return y[0]===x[0]}))same.push(o)})});
    var h='<a class="backlink" href="#/isidore">The Isidore Index</a><div class="detail"><article class="detail-main bookd"><div class="eyebrow">Isidore Index · book '+b.id+'</div><h1>'+esc(b.t)+'</h1><div class="b-meta big">'+bookAuthors(b)+'</div>'+(efOf(b.id)?efBox(b.id):window.BCLibrary.readHere(b.id))+
     RT.line(rightsOf(b))+'<dl class="bk-dl">'+(b.y?'<dt>Catalog date</dt><dd>'+b.y+' <span class="muted small">(often a scan or reprint date)</span></dd>':'')+(b.er?'<dt>Era</dt><dd><a href="#/isidore/era='+b.er+'">'+esc(eraLabel(b.er))+'</a>'+(b.eri?' <span class="muted small">(inferred from the author’s life dates)</span>':'')+'</dd>':'')+
     (b.lg.length?'<dt>Language</dt><dd>'+b.lg.map(function(l){return '<a href="#/isidore/lang='+l+'">'+esc(LANGN[l]||l)+'</a>'}).join(', ')+'</dd>':'')+(b.se?'<dt>Series</dt><dd>'+esc(b.se)+(b.si?' #'+b.si:'')+'</dd>':'')+(b.pub?'<dt>Publisher</dt><dd>'+esc(b.pub)+'</dd>':'')+
     (isoSubj(b).length?'<dt>Subjects</dt><dd class="b-tags">'+isoSubj(b).map(function(t){return '<a class="b-tag" href="#/isidore/tag='+encodeURIComponent(t)+'">'+esc(t)+'</a>'}).join('')+'</dd>':'')+
     (isoMeta(b).length?'<dt>Source &amp; format</dt><dd>'+isoMeta(b).map(function(m){return esc(m.label)}).join(' · ')+'</dd>':'')+
     (b.tg.length?'<dt>Catalog tags</dt><dd class="small muted">'+b.tg.map(function(t){return '<a href="#/isidore/tag='+encodeURIComponent(t)+'">'+esc(t)+'</a>'}).join(', ')+' <span>(as supplied by isidore.co)</span></dd>':'')+'</dl>'+
     '<p class="callout"><b>External catalog · unreviewed.</b> Contributor names and dates are imported as supplied. Names may include editors or translators; author links are automated associations. Inclusion does not imply a recommendation (<a href="#/policy">editorial policy</a>).</p><h3>'+(b.f.length&&canHost(b)?'Download from isidore.co':'Check the source catalog')+'</h3><div class="dl-row">'+(!canHost(b)?'<a class="btn ghost" href="'+esc(bookUrl(b))+'" target="_blank" rel="noopener">Book page on isidore.co</a></div><p class="small muted rights-hold">Rights: '+esc(RT.STATUSES[rightsOf(b).status].label)+'. We show download buttons only for books marked public domain (US), open license, or permission granted (<a href="#/rights">why</a>).</p><div>':b.f.length?b.f.map(function(f){return '<a class="btn'+' ghost'+'" href="'+esc(dlUrl(b,f))+'" target="_blank" rel="noopener">'+esc(f.replace('_',' '))+'</a>'}).join(''):'<span class="muted">No files listed.</span>')+'</div>'+
     '<ul class="linklist">'+[['Book page on isidore.co',bookUrl(b),'read'],['Folder of files on isidore.co',bookFiles(b),'site'],['Open in the Calibre viewer',bookAppUrl(b),'site']].filter(function(x){return canHost(b)?(b.f.length||x[0]!=='Open in the Calibre viewer'):x[0]==='Book page on isidore.co'}).map(function(x){return '<li><a href="'+esc(x[1])+'" target="_blank" rel="noopener"><span class="k '+x[2]+'">'+x[2]+'</span>'+x[0]+'</a></li>'}).join('')+'</ul>'+
     (canHost(b)&&b.f.length?'<p class="small guide-link">Help opening these files on a Kindle, Kobo, phone, tablet, or computer: <a href="/guides/epub-on-your-device/">Read an EPUB on your device</a>.</p>':'')+'<p class="small muted">Files are served by isidore.co. '+ISO_NOTE+' The rights badge is a research aid, not legal advice; check an edition’s rights before reusing it.</p></article>'+
     '<aside class="side">'+(same.length?'<div class="panel"><h3>More by '+esc(b.a[0][0])+'</h3><ul class="linklist">'+same.slice(0,12).map(function(o){return '<li><a href="#/isidore/book/'+o.id+'">'+esc(o.t)+'</a></li>'}).join('')+'</ul></div>':'')+
     b.a.filter(function(x){return x[1]&&AID[x[1]]}).map(function(x){var a=AID[x[1]];return '<div class="panel"><h3>About the author</h3><a class="mini-au" href="#/author/'+a.id+'">'+avatar(a)+'<b>'+esc(a.name)+'</b><span>'+esc(dates(a))+'</span></a><p class="small">'+esc(a.desc)+'</p></div>'}).join('')+'</aside></div>';
    render(h,'isidore');document.title=b.t+' · Isidore Index · Bibliotheca Catholica'})}
function authorBooks(a){var box=$('#au-books');if(!box)return;loadBooks(function(err){box=$('#au-books');if(!box)return;if(err){box.innerHTML='';return}
  var L=(B.by[a.id]||[]).slice().sort(function(x,y){return x.tn.localeCompare(y.tn)});
  if(!L.length){box.innerHTML='';return}
  box.innerHTML='<div class="rule"></div><h2>Books in the isidore.co library <span class="small">('+L.length+')</span></h2><div class="blist compact">'+L.slice(0,40).map(function(b){return brow(b)}).join('')+'</div>'+(L.length>40?'<p><a href="#/isidore/author='+encodeURIComponent(L[0].a.filter(function(x){return x[1]===a.id})[0][0])+'">See all '+L.length+' books</a></p>':'');
  box.addEventListener('click',function(e){var t=e.target.closest('.b-tag');if(t){bfReset();BF.tag=t.dataset.tag;if(tagOffTopic(BF.tag))BF.ontopic=false;track('filter_use',{filter_name:'Tag',filter_value:BF.tag,filter_scope:'isidore'});location.hash='#/isidore'}})})}


/* ---------- guide data: editions, reading lists, substacks (lazy) ---------- */
var GD=null,GWAIT=[],GLOADING=false,ED={};
function loadGuide(cb){if(GD){cb&&cb();return}if(cb)GWAIT.push(cb);if(GLOADING)return;GLOADING=true;
  function done(){var R=window.GUIDE_DATA;if(!R){GLOADING=false;GWAIT.splice(0).forEach(function(f){try{f(true)}catch(e){}});return}
    GD=R;GD.editions.forEach(function(w){ED[w.id]=w});addGuideToIdx();GWAIT.splice(0).forEach(function(f){f()})}
  if(window.GUIDE_DATA){setTimeout(done,0);return}
  var s=document.createElement('script');s.src='data/guide.js?v=20261222-hosted';s.onload=done;s.onerror=function(){done()};document.head.appendChild(s)}
function addGuideToIdx(){GD.editions.forEach(function(w){IDX.push({type:'Edition guide',t:w.t,s:(w.a?w.a+' · ':'')+'Compare editions and translations '+w.picks.map(function(p){return p.tr}).slice(0,2).join(' · '),h:'#/editions/'+w.id,x:norm(w.t+' '+w.a+' '+w.cat+' '+w.picks.map(function(p){return p.tr+' '+p.pub}).join(' ')),w:2.6})});
  GD.lists.forEach(function(l){IDX.push({type:'Reading list',t:l.t,s:l.sub,h:'#/reading/'+l.id,x:norm(l.t+' '+l.sub+' reading list recommendations'),w:2.4})});
  GD.substacks.concat([GD.featured]).forEach(function(s){IDX.push({type:'Substack',t:s.name,s:s.author+' · '+s.desc,h:s.url,ext:1,x:norm(s.name+' '+s.author+' '+s.desc+' '+(s.cat||'')+' substack newsletter'),w:2.2})})}
var AFF=window.AFFILIATES||{bookshopId:'',publishers:{},disclosure:''};
function isbnOk(i){return /^97[89]\d{10}$/.test(i||'')}
function bookshopUrl(isbn,q){var id=(AFF.bookshopId||'').trim();
  if(isbnOk(isbn))return id?'https://bookshop.org/a/'+encodeURIComponent(id)+'/'+isbn:'https://bookshop.org/search?keywords='+isbn;
  return 'https://bookshop.org/search?keywords='+encodeURIComponent(q)}
function pubUrl(pk,q){var p=(AFF.publishers||{})[pk];if(!p||!p.search)return '';var u=p.search.replace('{q}',encodeURIComponent(q));
  if(p.wrap)return p.wrap.replace('{url}',encodeURIComponent(u));if(p.param)u+=(u.indexOf('?')>=0?'&':'?')+p.param;return u}
function buyBtns(isbn,title,author,pk){var q=title+(author?' '+author:'');var h='<div class="buy"><span class="buy-l">Buy</span><a class="buy-b bs" href="'+esc(bookshopUrl(isbn,q))+'" target="_blank" rel="noopener sponsored">Bookshop.org</a>';
  var pu=pk&&pubUrl(pk,title);if(pu)h+='<a class="buy-b" data-pub="'+esc(pk)+'" href="'+esc(pu)+'" target="_blank" rel="noopener sponsored">'+esc(AFF.publishers[pk].name)+'</a>';
  return h+'</div>'}
// Rule 7 (owner, November 14, 2026): one line beside the links, once per page, linking to /disclosure/.
function discl(){return '<p class="disclosure small">'+esc(AFF.line||'Affiliate links: we may earn a commission.')+' <a href="/disclosure/">Details</a>.</p>'}
function oneDiscl(){var d=main.querySelectorAll('.disclosure');for(var i=1;i<d.length;i++)d[i].remove()}
function guideWorks(w){return BCGuides.works(w,window.LIBRARY_DATA.works)}
function guideAvailability(w){return BCGuides.available(w,window.LIBRARY_DATA.works,window.READING_OPTIONS.options)}
function freeLinks(f){if(!f||!f.length)return '';return '<div class="free"><span class="free-l">Read at source</span>'+f.map(function(x){return '<a href="'+esc(x[1])+'" target="_blank" rel="noopener">'+esc(x[0])+'</a>'}).join('')+'</div>'}
/* Catalog form to reading form ("Pusey, E. B. (Edward Bouverie), 1800-1882" shows as "E. B. Pusey"); any other shape is shown as recorded. */
function personName(n){var m=/^([A-Z\u00C0-\u00DE][A-Za-z\u00C0-\u024F'’-]+), ((?:[A-Z]\. ?)+(?:St\. J\.)?|[A-Z][a-z\u00E0-\u024F-]+(?: [A-Z][a-z\u00E0-\u024F-]+| (?:[A-Z]\. ?)+)*)(?: ?\([^()]*\))?((?:, (?:O\.P\.|O\.C\.D\.|S\.J\.|O\.S\.B\.))?)(?:, (?:b\. |approximately )?\d{3,4}\??(?:-(?:\d{3,4}\??)?)?)?$/.exec(String(n||''));return m?m[2].trim()+' '+m[1]+m[3]:n}
function guideShelf(w){return w.hostedShelf?'<div class="guide-copy"><b>Douay-Rheims Bible</b><span class="small">English · each book listed on the '+esc(w.hostedShelf)+' shelf</span><div class="reading-actions"><a class="btn" href="#/library/'+encodeURIComponent(w.hostedShelf)+'">Read here</a></div></div>':''}
function guideCopies(w){return guideShelf(w)+guideWorks(w).map(function(work){var edition=work.editions.find(function(e){return e.text}),option=(window.READING_OPTIONS.options[work.id]||[]).find(function(o){return o.format==='EPUB'}),con=edition?(edition.contributors||[]).map(function(c){return c.role+': '+personName(c.name)}).join(' · '):'';
 return '<div class="guide-copy"><b>'+esc(work.title)+'</b>'+(edition?'<span class="small">'+esc(edition.language+(con?' · '+con:''))+'</span>':'')+'<div class="reading-actions">'+(edition?'<a class="btn" href="#/read/'+work.id+'/'+edition.id+'">Read here</a>':'')+(!edition&&work.editions.some(function(e){return e.access==='full-text'})?'<a class="btn" href="'+esc(work.editions.find(function(e){return e.access==='full-text'}).source)+'" target="_blank" rel="noopener">Read at source</a>':'')+(option?'<a class="reading-action" href="'+esc(option.url)+'" target="_blank" rel="noopener">'+(option.access==='source-page'?'View EPUB options':'Download EPUB')+' · '+esc(option.provider)+'</a>':'')+window.BCLibrary.sampleLinks(work)+'<a href="#/work/'+work.id+'">'+(edition?'Edition details & all formats':'Reading options & source details')+'</a></div></div>'}).join('')}
function readingChoices(w){var copies=guideCopies(w),free=freeLinks(w.free);return (copies||free?'<div class="guide-reading">'+copies+free+'</div>':'<p class="small availability-note">No complete free reading copy is listed here yet. Check library holdings or the edition suggestions below.</p>'+window.BCLibrary.libraryLinks(w.t,w.a))+(w.readingNote?'<p class="edition-note">'+esc(w.readingNote)+'</p>':'')+(w.related&&w.related.length?'<details class="related-reading"><summary>Companion works &amp; adaptations</summary>'+freeLinks(w.related)+'</details>':'')}
function printPick(p,w,i){var ebook=p.access==='ebook';return '<li class="pick'+(i===0?' top':'')+'"><div class="pick-lbl">'+esc(p.lbl)+'</div><div class="pick-tr">'+esc(p.tr)+'</div><div class="pick-meta">'+esc(p.pub)+(isbnOk(p.isbn)?' · ISBN '+p.isbn:'')+'</div>'+(p.note?'<p>'+esc(p.note)+'</p>':'')+(ebook?'<a href="'+esc(w.free[0][1])+'" target="_blank" rel="noopener">View ebook edition</a>':buyBtns(p.isbn,p.bq||(w.multi?p.lbl:w.t),w.a,p.pk))+'</li>'}
function edCard(w){var au=w.aid&&AID[w.aid]?'<a href="#/author/'+w.aid+'">'+esc(w.a)+'</a>':esc(w.a),a=guideAvailability(w),lists=GD.lists.filter(function(l){return l.items.some(function(it){return it.e===w.id})});
 return '<article class="ed-card" id="ed-'+w.id+'"><div class="ed-head"><div><div class="eyebrow">'+esc(w.cat)+(w.orig?' · '+esc(w.orig):'')+'</div><h2>'+esc(w.t)+'</h2>'+(w.a?'<div class="ed-au">'+au+'</div>':'')+'</div><span class="pd-badge">'+(a.here?'Read here':a.online?'Read at source':'Edition guide')+'</span></div><p class="ed-why">'+esc(w.why)+'</p>'+readingChoices(w)+'<details class="print-editions"><summary>Compare '+w.picks.length+' '+(w.picks.every(function(p){return p.access==='ebook'})?'ebook':'edition')+' suggestion'+(w.picks.length===1?'':'s')+'</summary><ol class="picks">'+w.picks.map(function(p,i){return printPick(p,w,i)}).join('')+'</ol>'+(w.alt?'<p class="ed-alt"><b>Other options:</b> '+esc(w.alt)+'</p>':'')+'</details>'+(lists.length?'<p class="small guide-paths">Reading paths: '+lists.map(function(l){return '<a href="#/reading/'+l.id+'">'+esc(l.t)+'</a>'}).join(' · ')+'</p>':'')+window.BCLibrary.listenEdition(w.id)+'<a class="small" href="#/editions/'+w.id+'">Link to this guide</a></article>'}
var EF={q:'',cat:'',access:''};
function editions(arg){
 var h='<div class="page-head"><div class="eyebrow">Choose a reading copy</div><h1>Editions &amp; Translations</h1><p class="lede">Read a free edition, compare translations, or choose a print copy. The translator and the particular work matter as much as the format.</p></div><details class="panel edition-help"><summary>How to choose an edition</summary><p><b>For a first reading:</b> look for clear language and a complete text. <b>For study:</b> check the translator, notes, and references. <b>For an e-reader:</b> EPUB adapts to your screen; a scanned PDF preserves the printed page.</p><p>Online texts can use a different translation from the print suggestions. Companion works and adaptations are labeled separately. Suggestions reflect editorial judgment; retailer links may be searches, so confirm the title, translator, and ISBN before buying.</p></details><div class="toolbar guide-toolbar"><label>Find a work or edition<input type="search" id="ed-q" placeholder="Title, author, translator, publisher or ISBN…" value="'+esc(EF.q)+'"></label><label>Reading access<select id="ed-access"><option value="">All options</option><option value="here">Read here</option><option value="online">Full-text reading link</option><option value="sample">Excerpts &amp; previews</option><option value="epub">EPUB options</option></select></label><div class="chips" id="ed-c" role="group" aria-label="Edition subjects"></div></div><div class="result-meta" id="ed-m" role="status">Loading…</div><div id="ed-out" class="ed-list"></div>'+discl();
 render(h,'editions');
 loadGuide(function(err){if(err||!$('#ed-out')){if($('#ed-m'))$('#ed-m').textContent='The guide could not be loaded. Please reload to try again.';return}
  var cats=[];GD.editions.forEach(function(w){if(cats.indexOf(w.cat)<0)cats.push(w.cat)});
  function chips(){$('#ed-c').innerHTML='<button class="chip'+(EF.cat?'':' on')+'" aria-pressed="'+(!EF.cat)+'" data-c="">All subjects</button>'+cats.map(function(c){return '<button class="chip'+(EF.cat===c?' on':'')+'" aria-pressed="'+(EF.cat===c)+'" data-c="'+esc(c)+'">'+esc(c)+'</button>'}).join('')}
  function draw(){var L=GD.editions.filter(function(w){return (!EF.cat||w.cat===EF.cat)&&(!EF.access||guideAvailability(w)[EF.access])&&BCGuides.matches(w,EF.q)});$('#ed-m').textContent=L.length+' of '+GD.editions.length+' guides · reading copies and edition suggestions';$('#ed-out').innerHTML=L.map(edCard).join('')||'<div class="empty"><p>No editions match these filters.</p><button id="ed-reset">Clear filters</button></div>';var reset=$('#ed-reset');if(reset)reset.onclick=function(){EF={q:'',cat:'',access:''};$('#ed-q').value='';$('#ed-access').value='';chips();draw()}}
  // A linked title always wins over filters from a previous visit.
  if(arg){EF={q:'',cat:'',access:''};$('#ed-q').value=''}
  $('#ed-access').value=EF.access;chips();draw();
  $('#ed-q').addEventListener('input',function(e){EF.q=e.target.value;draw()});
  $('#ed-access').addEventListener('change',function(e){EF.access=e.target.value;draw()});
  $('#ed-c').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;EF.cat=b.dataset.c;chips();draw()});
  if(arg){var el=document.getElementById('ed-'+arg);if(el){el.classList.add('flash');window.scrollTo(0,Math.max(0,el.getBoundingClientRect().top+window.scrollY-document.querySelector('.topbar').getBoundingClientRect().height-20));var w=ED[arg];if(w)document.title=w.t+' · Editions & Translations · Bibliotheca Catholica'}else $('#ed-m').textContent='That edition guide was not found. Browse the guides below.'}
 })}
var RL_ICONS=(function(){function i(d){return '<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" focusable="false">'+d+'</svg>'}
 return {advent:i('<path d="M12 5.5c1.3 1.5 1.6 2.6 0 4-1.6-1.4-1.3-2.5 0-4z"/><rect x="9.5" y="11" width="5" height="8" rx=".5"/><path d="M7 19.5h10"/>'),
  start:i('<path d="M4 6.5c3-1.3 5.5-1.3 8 .5 2.5-1.8 5-1.8 8-.5v11c-3-1.3-5.5-1.3-8 .5-2.5-1.8-5-1.8-8-.5z"/><path d="M12 7v11.5"/>'),
  apologetics:i('<path d="M12 4.5l6.5 2.2v5c0 3.6-2.6 6-6.5 7.8-3.9-1.8-6.5-4.2-6.5-7.8v-5z"/>'),
  spiritual:i('<circle cx="12" cy="12" r="3"/><path d="M12 3.5v3M12 17.5v3M3.5 12h3M17.5 12h3M6 6l2.1 2.1M15.9 15.9L18 18M18 6l-2.1 2.1M8.1 15.9L6 18"/>'),
  fiction:i('<path d="M18.5 4.5c-6 .5-10 4.500-11.500 11l-1.500 4 4-1.500c6.500-1.500 10.500-5.500 11-11.500z"/><path d="M8 16c2-3.500 5-6 8-7.500"/>'),
  philosophy:i('<path d="M12 4v16M6 8h12M6 8l-2 6a3 3 0 006 0zM18 8l-2 6a3 3 0 006 0z"/>'),
  history:i('<path d="M7 20V9l5-4.500L17 9v11M5 20h14M10 20v-5h4v5"/>'),
  saints:i('<circle cx="12" cy="9" r="5"/><path d="M8.500 15.500L7 20l5-2 5 2-1.500-4.500"/>'),
  liturgy:i('<path d="M9 4h6v4a3 3 0 01-6 0zM12 11v6M8.500 20h7"/>'),
  fathers:i('<path d="M7 4h10v16H7zM7 8h10M12 4v16"/>'),
  documents:i('<path d="M7 3.500h7l4 4V20.500H7zM14 3.500v4h4M9.500 12h5M9.500 15.500h5"/>'),
  'related-christian':i('<path d="M12 5v14M7 10h10"/><circle cx="12" cy="12" r="8"/>'),
  chesterton:i('<path d="M5 14c0-4 3-7 7-7s7 3 7 7M3 14.500h18M8 14.500v3.500h8v-3.500"/>'),
  waugh:i('<path d="M4 17c2.500-1 3-3 5-3s3 2 5 2 3-2 6-3M4 20.500h16M12 4v7M12 4l4 4-4 1"/>'),
  christmas:i('<path d="M12 3.500l1.700 5.300 5.300 1.700-5.300 1.700L12 17.500l-1.700-5.300L5 10.500l5.300-1.700z"/><path d="M6 20.500h12"/>'),
  lent:i('<path d="M12 4v16M7.500 9h9"/>'),
  easter:i('<path d="M4 17.500h16M6.500 17.500a5.500 5.500 0 0111 0M12 5v3.500M5.500 8l2 2.500M18.500 8l-2 2.500"/>'),
  'ordinary-time':i('<path d="M12 20V10M12 14c-3.500 0-5.500-2-5.500-5.500 3.500 0 5.500 2 5.500 5.500zM12 10c0-3 1.700-5 5-5.500 0 3.500-1.700 5.500-5 5.500z"/>')}})();
/* Reading paths for the liturgical seasons (tools/seasonal_paths.py): the span running today, else the next one, as
   'Ash Wednesday, February 10, to Holy Saturday, March 27, 2027.' Mirrors when_line() there. */
function seasonSpan(l,now){var d=now||new Date(),t=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);return (l.when||[]).filter(function(s){return s.to>=t})[0]||null}
function seasonWhen(l,now){var s=seasonSpan(l,now);if(!s)return '';var M=['January','February','March','April','May','June','July','August','September','October','November','December'],same=s.from.slice(0,4)===s.to.slice(0,4);
 function part(n,iso,y){return (n?n+', ':'')+M[+iso.slice(5,7)-1]+' '+(+iso.slice(8,10))+(y?', '+iso.slice(0,4):'')}
 var line=part(s.fromName,s.from,!same)+(s.fromName||!same?',':'')+' to '+part(s.toName,s.to,true)+'.';return line.charAt(0).toUpperCase()+line.slice(1)}
window.BCSeasons={span:seasonSpan,when:seasonWhen};
function recItem(it){var info=BCGuides.item(it,GD.editions,window.LIBRARY_DATA.works),w=info.guide,t=info.title,a=info.author,p=w?w.picks.find(function(x){return x.access!=='ebook'}):null,record=w||{workIds:it.workIds||[],free:it.free||[]},titleLink=w?'#/editions/'+w.id:info.works.length?'#/work/'+info.works[0].id:'',buy=p?buyBtns(p.isbn,p.bq||(w.multi?p.lbl:w.t),a,p.pk):it.t?buyBtns(it.isbn,it.t,a,it.pk):'';
 return '<li class="rec"><div class="rec-main"><h3>'+(titleLink?'<a href="'+titleLink+'">'+esc(t)+'</a>':esc(t))+'</h3><div class="ed-au">'+esc(a)+'</div><p>'+esc(it.b)+'</p>'+guideCopies(record)+freeLinks(info.free)+(!guideAvailability(record).here&&!guideAvailability(record).online?window.BCLibrary.libraryLinks(t,a):'')+(w&&w.readingNote?'<p class="edition-note">'+esc(w.readingNote)+'</p>':'')+(w?'<a class="guide-compare" href="#/editions/'+w.id+'">Compare editions &amp; translations</a>':'')+(buy?'<details class="rec-buy"><summary>Find a print copy</summary>'+buy+'</details>':'')+'</div></li>'}
var RF={q:'',access:''};
function reading(arg){
 var h=window.withPageArt(arg&&window.SITE_COPY&&window.SITE_COPY.pageArt&&window.SITE_COPY.pageArt['season-'+arg]?'season-'+arg:'reading','<div class="page-head">')+'<div class="eyebrow">Tolle, lege</div><h1>Reading Lists</h1><p class="lede">Choose a path, start with one book, and follow its reading links.</p></div><p class="section-intro">Each shelf explains where to begin; you can read at your own pace.</p><div class="toolbar guide-toolbar"><label>Find a book or reading path<input type="search" id="rl-q" placeholder="Search titles, authors or topics…" value="'+esc(RF.q)+'"></label><label>Reading access<select id="rl-access"><option value="">All options</option><option value="here">Read here</option><option value="online">Full-text reading link</option><option value="sample">Excerpts &amp; previews</option><option value="epub">EPUB options</option></select></label></div><div class="chips rl-tabs" id="rl-t" role="group" aria-label="Reading paths"></div><div id="rl-meta" class="result-meta" role="status"></div><div id="rl-out"><div class="loading">Loading…</div></div>'+(SC.contextualCtas&&SC.contextualCtas.reading_guide_box||'')+discl();
 render(h,'reading');
 loadGuide(function(err){if(!$('#rl-out'))return;if(err){$('#rl-out').innerHTML='<p>The reading lists could not be loaded. Please reload to try again.</p>';return}var cur=arg&&GD.lists.some(function(l){return l.id===arg})?arg:'';
  function draw(){var filtering=!!(RF.q.trim()||RF.access);var seasonal=cur&&GD.lists.some(function(l){return l.id===cur&&l.season}),cta=$('#main .study-partner-contextual');if(cta)cta.hidden=!!seasonal;/* seasonal paths carry no referral, as their static pages (tools/study_partner.placement_files) */
   $('#rl-t').innerHTML='<a class="chip'+(cur?'':' on')+'"'+(!cur?' aria-current="page"':'')+' href="#/reading">All paths</a>'+GD.lists.map(function(l){return '<a class="chip'+(cur===l.id?' on':'')+'"'+(cur===l.id?' aria-current="page"':'')+' href="#/reading/'+l.id+'">'+esc(l.t)+'</a>'}).join('');
   var L=(cur?GD.lists.filter(function(l){return l.id===cur}):GD.lists).map(function(l){return {list:l,items:l.items.filter(function(it){var info=BCGuides.item(it,GD.editions,window.LIBRARY_DATA.works),record=info.guide||{workIds:it.workIds||[],free:it.free||[]};return (!RF.access||guideAvailability(record)[RF.access])&&(BCGuides.matches({t:info.title,a:info.author,b:it.b},RF.q)||BCGuides.matches({t:l.t,b:l.sub},RF.q))})}}).filter(function(x){return x.items.length});
   if(!cur&&!filtering){$('#rl-meta').textContent=GD.lists.length+' reading paths · choose a shelf to see its books';
    var RL_GROUPS=[['Begin here',['start']],['By subject',['apologetics','spiritual','fiction','philosophy','history','saints','liturgy','fathers','documents','related-christian']],['By author',['chesterton','waugh']]];
    var rlRow=function(href,ico,count,t,sub,aud){return '<a class="rl-shelf" href="'+href+'"><span class="rl-ico" aria-hidden="true">'+ico+'</span><span class="rl-body"><span class="rl-t">'+esc(t)+'</span><span class="rl-sub">'+esc(sub)+'</span></span><span class="rl-meta2"><span class="rl-n">'+esc(count)+'</span><span class="rl-aud">'+esc(aud)+'</span></span></a>'};
    var byId={};GD.lists.forEach(function(l){byId[l.id]=l});
    /* After December 24, 2026 (the reader's own date) the Advent plan is listed last, as a past plan (tools/site_copy.py ADVENT_UNTIL). */
    var now=new Date(),planOver=now.getFullYear()+'-'+('0'+(now.getMonth()+1)).slice(-2)+'-'+('0'+now.getDate()).slice(-2)>'2026-12-24';
    var planGroup=window.BCPlans?'<section class="rl-group"><h2>'+(planOver?'Past reading plans':'A plan for Advent')+'</h2>'+rlRow('#/reading/advent-2026',RL_ICONS.advent,'26 days','Advent with the Fathers','A daily reading plan for Advent 2026, November 29 to December 24, from the Fathers and the classic Catholic writers in our reading room.','Reading plan')+'</section>':'';
    var out=planOver?'':planGroup;
    var used={};var seasons=GD.lists.filter(function(l){return l.season}).map(function(l){return {l:l,s:seasonSpan(l)}}).sort(function(a,b){return (a.s?a.s.from:'9')<(b.s?b.s.from:'9')?-1:1});
    if(seasons.length)out+='<section class="rl-group"><h2>By season</h2>'+seasons.map(function(x){var l=x.l;used[l.id]=1;return rlRow('#/reading/'+l.id,RL_ICONS[l.id]||RL_ICONS.start,l.items.length+' reads',l.t,l.sub,l.audience)}).join('')+'</section>';
    RL_GROUPS.forEach(function(g){var rows=g[1].filter(function(id){return byId[id]}).map(function(id){used[id]=1;var l=byId[id];return rlRow('#/reading/'+l.id,RL_ICONS[l.id]||RL_ICONS.start,l.items.length+' reads',l.t,l.sub,l.audience)}).join('');if(rows)out+='<section class="rl-group"><h2>'+g[0]+'</h2>'+rows+'</section>'});
    var rest=GD.lists.filter(function(l){return !used[l.id]}).map(function(l){return rlRow('#/reading/'+l.id,RL_ICONS.start,l.items.length+' reads',l.t,l.sub,l.audience)}).join('');if(rest)out+='<section class="rl-group"><h2>More shelves</h2>'+rest+'</section>';
    out+='<section class="rl-group"><h2>Study, OCIA, and Printable Guides</h2>'+
     rlRow('/guides/ocia-sin-grace-and-confession/',RL_ICONS.start,'Handout','OCIA: Sin, Grace, Repentance, and Confession','Printable Lenten study sheet for OCIA (the Order of Christian Initiation of Adults), with an examination of conscience and primary sources.','OCIA')+
     rlRow('/guides/ocia-primary-source-starter-packet/',RL_ICONS.start,'12 weeks','OCIA Primary-Source Reading Guide','Four-stage roadmap into classic Catholic books, free in the browser or EPUB.','OCIA')+
     rlRow('/guides/church-fathers-reading-order/',RL_ICONS.fathers||RL_ICONS.start,'Guide','How to Read the Church Fathers','Start with the Apostolic Fathers, Augustine, Councils, and the Summa.','Patristics')+
     rlRow('/guides/classical-catholic-homeschool-reading-companion/',RL_ICONS.start,'Book list','Classical Catholic Homeschool Companion','Maps commonly assigned Kolbe, MODG, Seton, and TAN texts to free editions.','Education')+
     rlRow('/guides/misattributed-st-augustine-quotes/',RL_ICONS.start,'Quote check','Did St. Augustine Really Say That?','Check viral paraphrases and AI quotes against public-domain primary texts.','Verification')+
     rlRow('/guides/aquinas-on-the-eucharist/',RL_ICONS.start,'Summa','Aquinas on the Eucharist','Guided reading through Summa III, q. 73 and q. 75.','Summa')+
     rlRow('/guides/aquinas-on-natural-law/',RL_ICONS.start,'Summa','Aquinas on Natural Law','Guided reading through Summa I-II, q. 90 and q. 94.','Summa')+
     rlRow('/guides/aquinas-on-prayer/',RL_ICONS.start,'Summa','Aquinas on Prayer','Guided reading through Summa II-II, q. 83.','Summa')+
     rlRow('/guides/eucharist-in-the-early-church/',RL_ICONS.fathers||RL_ICONS.start,'Guide','The Eucharist in the Early Church','Fathers, Councils, and Aquinas on the Real Presence and Mass.','Patristics')+
     rlRow('/guides/baptism-in-the-church-fathers/',RL_ICONS.fathers||RL_ICONS.start,'Guide','Baptism in the Church Fathers','Primary texts on regeneration, grace, and baptismal practice.','Patristics')+
     rlRow('/guides/mary-in-the-early-church/',RL_ICONS.fathers||RL_ICONS.start,'Guide','Mary in the Early Church','New Eve, Theotokos, and Patristic Marian witness.','Patristics')+
     rlRow('/guides/papacy-and-apostolic-succession/',RL_ICONS.fathers||RL_ICONS.start,'Guide','The Papacy and Apostolic Succession','Clement, Ignatius, Irenaeus, Chalcedon, and Vatican I.','Patristics')+
     rlRow('/guides/scripture-and-tradition/',RL_ICONS.fathers||RL_ICONS.start,'Guide','Scripture and Tradition','The rule of faith, biblical canon, and apostolic tradition.','Patristics')+
     rlRow('/guides/verified-edition-standard/',RL_ICONS.start,'How we check','The Verified Edition Standard','Rights checks, read scores for our transcriptions, SHA-256 checksums, and provenance JSON.','Verification')+
     rlRow('/guides/misattributed-thomas-aquinas-quotes/',RL_ICONS.start,'Quote check','Did St. Thomas Aquinas Really Say That?','Check famous Aquinas quotes against the Summa Theologiae.','Verification')+
     rlRow('/guides/misattributed-chesterton-quotes/',RL_ICONS.start,'Quote check','Did G. K. Chesterton Really Say That?','Check viral Chesterton attributions against hosted editions.','Verification')+
     rlRow('/guides/misattributed-st-francis-quotes/',RL_ICONS.start,'Quote check','Did St. Francis Really Say That?','Check the Peace Prayer and famous quotes against early Franciscan texts.','Verification')+
     rlRow('/guides/confession-and-penance-in-the-early-church/',RL_ICONS.fathers||RL_ICONS.start,'Guide','Confession and Penance in the Early Church','Fathers, Chrysostom, Aquinas, and Trent on absolution and penance.','Apologetics')+
     rlRow('/guides/purgatory-and-praying-for-the-dead/',RL_ICONS.fathers||RL_ICONS.start,'Guide','Purgatory and Praying for the Dead','Augustine, Gregory the Great, Aquinas, and Trent on the faithful departed.','Apologetics')+
     rlRow('/guides/faith-works-and-grace/',RL_ICONS.fathers||RL_ICONS.start,'Guide','Faith, Works, and Grace','Justification in Augustine, Summa I-II, and the Council of Trent.','Apologetics')+
     rlRow('/guides/intercession-of-the-saints-in-the-early-church/',RL_ICONS.fathers||RL_ICONS.start,'Guide','The Intercession of the Saints','Martyrdom of Polycarp, Augustine, Nicaea II, Aquinas, and Trent.','Apologetics')+
     rlRow('/guides/aquinas-five-ways/',RL_ICONS.start,'Summa','The Five Ways of St. Thomas Aquinas','Guided reading of Summa Theologiae I, q. 2 on God’s existence.','Summa')+
     rlRow('/guides/best-free-translations-of-augustine-confessions/',RL_ICONS.start,'Editions','Best Free Translations of Confessions','Compare Pusey, Pilkington, and Watts translations of St. Augustine.','Editions')+
     rlRow('/guides/free-catholic-classics-for-kindle-and-kobo/',RL_ICONS.start,'EPUB','Free Catholic Classics for Kindle and Kobo','Clean, EPUBCheck-validated public-domain Catholic EPUBs.','EPUB')+
     rlRow('/guides/how-to-read-summa-theologiae-free-online/',RL_ICONS.start,'Summa','How to Read the Summa Free Online','Mobile-friendly guide to Aquinas’s Question and Article structure.','Summa')+
     rlRow('/guides/free-catholic-study-workflow-obsidian/',RL_ICONS.start,'Study','Free Catholic Study Workflow (Obsidian)','Browser highlights, PNG quote cards, parallel Latin, and Obsidian Markdown export.','Study')+
     rlRow('/guides/misattributed-st-teresa-of-avila-quotes/',RL_ICONS.start,'Quote check','Did St. Teresa of Ávila Really Say That?','Check Christ has no body and Nada te turbe against primary texts.','Verification')+
     rlRow('/guides/misattributed-st-jerome-quotes/',RL_ICONS.start,'Quote check','Did St. Jerome Really Say That?','Verify Ignorance of Scripture in parallel Latin and English.','Verification')+
     rlRow('/guides/misattributed-st-ignatius-of-antioch-quotes/',RL_ICONS.start,'Quote check','Did St. Ignatius Really Say That?','Check Eucharist and Catholic Church quotes against the Apostolic Fathers.','Verification')+
     rlRow('/guides/catholic-quote-verification-hub/',RL_ICONS.start,'Guide','Catholic Quote Verification Hub','Master index uniting all 7 saint and Church Father quote audits.','Verification')+
     rlRow('/guides/parish-ocia-and-educator-kit/',RL_ICONS.start,'Kit','Parish, OCIA, and Educator Resource Kit','Printable handouts plus copy-paste HTML and Markdown link snippets.','OCIA')+
     rlRow('/guides/best-free-catholic-websites-to-read-church-fathers/',RL_ICONS.start,'Compare','Best Free Websites for the Church Fathers','2026 comparison of Bibliotheca Catholica, New Advent, CCEL, and ChurchFathers.org.','Patristics')+
     rlRow('/guides/new-advent-alternatives-for-mobile-reading/',RL_ICONS.start,'Compare','Best New Advent Alternatives (Mobile)','Free mobile-first alternatives for the Summa Theologiae and Church Fathers.','Summa')+
     rlRow('/guides/best-free-catholic-ebooks-and-epubs/',RL_ICONS.start,'Compare','Best Free Catholic Ebooks & Clean EPUBs','2026 comparison of clean, verified public-domain Catholic EPUB sources.','EPUB')+
     '</section>';
    if(planOver)out+=planGroup;
    $('#rl-out').innerHTML='<div class="rl-shelves">'+out+'</div>';return}
   var count=L.reduce(function(n,x){return n+x.items.length},0);$('#rl-meta').textContent=count+' reading-list entries'+(filtering?' match your filters':' · suggested starting points below')+(arg&&!cur?' · Unknown path; showing available lists':'');
   $('#rl-out').innerHTML=L.map(function(x){var l=x.list;return '<section class="rl" id="rl-'+l.id+'"><div class="cat-title"><h2>'+esc(l.t)+'</h2></div><p class="lede small">'+esc(l.sub)+'</p>'+(l.season&&seasonWhen(l)?'<p class="season-when">'+esc(seasonWhen(l))+'</p>':'')+(l.season&&!filtering&&window.SITE_COPY&&window.SITE_COPY.pageArt&&window.SITE_COPY.pageArt['plate-'+l.id]||'')+'<div class="callout"><b>Where to begin</b><p>'+esc(l.start)+'</p></div><ol class="recs">'+x.items.map(recItem).join('')+'</ol>'+(l.season&&!filtering?(l.see||[]).map(function(v){return '<p class="season-see"><a href="#/'+v[0]+'">'+esc(v[1])+'</a></p>'}).join('')+'<p class="season-nav">'+GD.lists.filter(function(o){return o.season}).map(function(o){return o.id===l.id?esc(o.t):'<a href="#/reading/'+o.id+'">'+esc(o.t)+'</a>'}).join(' · ')+'</p>':'')+'</section>'}).join('')||'<div class="empty"><p>No reading-list entries match these filters.</p><button id="rl-reset">Clear filters</button></div>';var reset=$('#rl-reset');if(reset)reset.onclick=function(){RF={q:'',access:''};$('#rl-q').value='';$('#rl-access').value='';draw()}
  }
  // Opening a different named path should show that complete path.
  if(cur){RF={q:'',access:''};$('#rl-q').value=''}$('#rl-access').value=RF.access;draw();if(cur)document.title=GD.lists.find(function(l){return l.id===cur}).t+' · Reading Lists · Bibliotheca Catholica';
  if(cur){var sl=GD.lists.find(function(l){return l.id===cur}),ph=$('#main .page-head');if(sl&&sl.season&&ph){ph.classList.add('season-head');var e=ph.querySelector('.eyebrow'),h1=ph.querySelector('h1'),ld=ph.querySelector('.lede');if(e)e.textContent='A reading path for the season';if(h1)h1.textContent=sl.t;if(ld)ld.textContent=sl.sub||''}}
  $('#rl-q').addEventListener('input',function(e){RF.q=e.target.value;draw()});$('#rl-access').addEventListener('change',function(e){RF.access=e.target.value;draw()});
 })}
function featuredMini(){var F=GD.featured;return '<a class="feat-mini" href="#/substacks"><span class="k read">column</span> Read <b>'+esc(F.author)+'</b>’s Chesterton commentary column, coming soon, and his essays on Substack</a>'}
/* A title shows once within one publication; skip is a title already shown above the list. */
function postsList(p,skip){var seen={};if(skip)seen[skip]=1;p=(p||[]).filter(function(x){if(seen[x.t])return false;seen[x.t]=1;return true});if(!p.length)return '';return '<ul class="posts">'+p.map(function(x){return '<li><a href="'+esc(x.u)+'" target="_blank" rel="noopener">'+esc(x.t)+'</a><span>'+esc(x.d)+'</span></li>'}).join('')+'</ul>'}
function substacks(){
  var h='<div class="page-head"><div class="eyebrow">Scriptores hodierni</div><h1>Top Catholic Substacks</h1><p class="lede">Writers, columnists, and newsletters worth subscribing to, from literature and liturgy to news and the spiritual life.<span id="ss-asof"></span></p></div><div id="ss-out"><div class="loading">Loading…</div></div>';
  render(h,'substacks');
  loadGuide(function(err){if(err||!$('#ss-out'))return;var F=GD.featured,P=F.pickPost;var cats=[];GD.substacks.forEach(function(s){if(cats.indexOf(s.cat)<0)cats.push(s.cat)});
    var o=(GD.own&&GD.own.html||'')+'<section class="featured"><div class="feat-l"><div class="eyebrow">Featured column · Chesterton commentary coming soon</div><h2><a href="'+esc(F.url)+'" target="_blank" rel="noopener">'+esc(F.author)+'</a></h2><div class="host">'+esc(host(F.url))+'</div><p>'+esc(F.desc)+'</p>'+
      '<div class="hero-cta"><a class="btn" href="'+esc(F.url)+'" target="_blank" rel="noopener">Read on Substack</a><a class="btn ghost" href="'+esc(F.url)+'/subscribe" target="_blank" rel="noopener">Subscribe (free)</a><a class="btn ghost" href="#/reading/chesterton">The Chesterton Shelf</a></div></div>'+
      '<div class="feat-r"><div class="small eyebrow">Featured read</div><a class="feat-post" href="'+esc(P.u)+'" target="_blank" rel="noopener"><b>'+esc(P.t)+'</b><span>'+esc(P.s)+'</span><small>'+esc(P.d)+'</small></a><div class="small eyebrow" style="margin-top:12px">Latest</div>'+postsList(F.posts,P.t)+'</div></section>';
    o+='<div class="toolbar"><input type="search" id="ss-q" placeholder="Filter Substacks…"><div class="chips" id="ss-c"><button class="chip on" data-c="">All</button>'+cats.map(function(c){return '<button class="chip" data-c="'+esc(c)+'">'+esc(c)+'</button>'}).join('')+'</div></div><div id="ss-list"></div>'+
      '<p class="small muted">Know a great Catholic Substack? Tell us.</p>';
    var asof=$('#ss-asof');if(asof)asof.textContent=' Latest posts are shown as of '+longDate(GD.generated)+'.';
    $('#ss-out').innerHTML=o;var cur='',q='';
    function draw(){var out='';cats.forEach(function(c){if(cur&&c!==cur)return;var L=GD.substacks.filter(function(s){return s.cat===c&&(!q||norm(s.name+' '+s.author+' '+s.desc).indexOf(norm(q))>=0)});if(!L.length)return;
      out+='<div class="cat-title"><h2>'+esc(c)+'</h2></div><div class="grid g-subs">'+L.map(function(s){return '<div class="sscard"><a class="ss-top" href="'+esc(s.url)+'" target="_blank" rel="noopener">'+fav(s.url)+'<div><h3>'+esc(s.name)+'</h3><div class="ed-au">'+esc(s.author)+'</div></div></a><p>'+esc(s.desc)+'</p>'+postsList(s.posts.filter(function(x,i){return s.posts.findIndex(function(y){return y.t===x.t})===i}).slice(0,2))+'<div class="host">'+esc(host(s.url))+'</div></div>'}).join('')+'</div>'});
      $('#ss-list').innerHTML=out||'<div class="empty">Nothing matches.</div>'}
    draw();$('#ss-q').addEventListener('input',function(e){q=e.target.value;draw()});
    $('#ss-c').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;cur=b.dataset.c;$('#ss-c').querySelectorAll('.chip').forEach(function(x){x.classList.toggle('on',x===b)});draw()})})}
function authorEditions(a){loadGuide(function(err){if(err)return;var box=$('#au-ed');if(!box)return;var L=GD.editions.filter(function(w){return w.aid===a.id});if(!L.length)return;
  box.innerHTML='<div class="panel"><h3>Editions &amp; Translations</h3><ul class="linklist">'+L.map(function(w){return '<li><a href="#/editions/'+w.id+'"><span class="k read">guide</span>'+esc(w.t)+'</a></li>'}).join('')+'</ul></div>'})}

/* ---------- views ---------- */
var SC=window.SITE_COPY||{};
// The four saints rotate by the reader's own calendar day through SC.homePool (the same markup the static page uses for its fixed four,
// which stay as the no-JavaScript and crawler view). One step a day, so each day's four differ from the day before by one.
function homeSaints(){var P=SC.homePool,ul=$('.people-gallery');if(!P||P.length<5||!ul)return;var d=new Date(),n=Math.floor(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/864e5),o=[];for(var k=0;k<4;k++)o.push(P[(n+k)%P.length]);ul.innerHTML=o.join('')}
/* The Advent novena block hides itself after its data-until date (the reader's own day); delete the block in tools/site_copy.py to remove it. */
function homeNovena(){var e=$('#home-novena');if(!e)return;var d=new Date(),t=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);if(t>e.getAttribute('data-until'))e.remove()}
function home(){
  var h=(SC.hero||'')+'<div class="home-body">'+(window.BCReader?window.BCReader.continueRow():'')+(window.BCOffline?window.BCOffline.row():'')+(SC.paths||'')+((SC.studyAsks&&SC.studyAsks.home)||'')+'</div>';
  render(h,'');homeNovena();homeSaints();document.title=SC.homeTitle||'Bibliotheca Catholica';hsInit();todayLine($('#home-today'));
}
/* Design part 2: Today is one line (date, feast or season, and a link). The daily outbound links live on the Prayers page.
   The feast comes from the same LitCal snapshot the Prayers page uses (data/study/calendar.json); the season otherwise. */
function todayColor(top,sc){if(!top)return sc;if(/\b(Martyrs?|Apostles?|Evangelists?|Pentecost|Good Friday|Palm Sunday|Holy Cross)\b/i.test(top.name)&&top.rank>=3)return 'red';
  if(/All Souls/i.test(top.name))return 'violet';
  if((top.grade==='SOLEMNITY'||top.rank>=3)&&!/Sunday|Weekday|Ash Wednesday|Holy Week/i.test(top.name))return 'white';return sc}
/* Pray audit (2026-11-30): exported so the dateless Today line on /saints/ is filled in the same way (scripts/saints.js) */
window.BCTodayLine=function(el){todayLine(el)};
function todayLine(el){if(!el)return;var d=new Date(),s=season(d),ds=d.toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'}),md=('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
  /* P0/P3: the reader's own date with a liturgical-color dot, then that day's highest-ranked celebration from the prebuilt
     calendar (2026-2027), linked to its saints-calendar day page; the season until the calendar answers, or outside 2026-2027 */
  function put(feast,col){el.innerHTML='<span class="sw sw-'+esc(col||s.c)+'" aria-hidden="true"></span><span class="k">Today</span> '+esc(ds)+' · '+(feast?'<a href="/saints/calendar/'+md+'/">'+esc(feast)+'</a>':esc(s.n))+' · <a href="/prayers/">Today’s readings and prayers</a>';el.hidden=false}
  put('',s.c);try{fetch('/data/study/calendar.json').then(function(r){return r.json()}).then(function(data){var k=d.getFullYear()+'-'+md,ev=(data.days||{})[k];if(ev&&ev.length&&document.body.contains(el)){var top=ev.slice().sort(function(a,b){return b.rank-a.rank})[0];put(top.name.split(', Patronal')[0],todayColor(top,s.c))}}).catch(function(){})}catch(e){}
}
// v21: horizontal scrollers (.hscroll) show a soft edge fade only on a side that has more to scroll.
function hsUpdate(el){var max=el.scrollWidth-el.clientWidth;el.classList.toggle('hs-l',el.scrollLeft>2);el.classList.toggle('hs-r',max-el.scrollLeft>2)}
function hsInit(){Array.prototype.forEach.call(document.querySelectorAll('.hscroll'),hsUpdate)}
document.addEventListener('scroll',function(e){var t=e.target;if(t&&t.classList&&t.classList.contains('hscroll'))hsUpdate(t)},true);
window.addEventListener('resize',hsInit);
var AF={q:'',eras:{},tags:{},sort:'chron'};
function authors(opts){
  opts=opts||{};var doctorsOnly=opts.doctors;
  var h=(doctorsOnly?window.withPageArt('doctors','<div class="page-head">'):'<div class="page-head">')+'<div class="eyebrow">'+(doctorsOnly?'Doctores Ecclesiae':'Auctores')+'</div><h1>'+(doctorsOnly?'Doctors of the Church':'Catholic Authors')+'</h1><p class="lede">'+(doctorsOnly?'The saints proclaimed Doctors of the Church for their eminent learning and holiness, from St. Irenaeus in the second century to St. John Henry Newman, proclaimed in 2025.':'From the Apostolic Fathers to the present day. Filter by era or vocation, or type to narrow instantly.')+'</p></div>';
  // Design refresh (owner's pick, November 17, 2026: printed shelf list): one filter bar (find, era, type, order), a jump line of
  // eras, and names with dates in two columns per era; no portraits or descriptions here (they stay on each author page).
  var one=function(o){var k=Object.keys(o).filter(function(x){return o[x]});return k.length?k[0]:''};
  h+='<form class="au-bar" role="search" aria-label="Filter authors"><div class="au-f au-fq"><label for="af-q">Find</label><input type="search" id="af-q" placeholder="Name, work, or keyword" value="'+esc(AF.q)+'"></div>'+
   '<div class="au-f"><label for="af-era">Era</label><select id="af-era"><option value="">All eras</option>'+D.eras.map(function(e){return '<option value="'+e.id+'">'+esc(e.label)+'</option>'}).join('')+'</select></div>'+
   (doctorsOnly?'':'<div class="au-f"><label for="af-tag">Type</label><select id="af-tag"><option value="">All types</option>'+TAGF.map(function(t){return '<option value="'+t+'">'+esc(TAGL[t])+'</option>'}).join('')+'</select></div>')+
   '<div class="au-f"><label for="af-sort">Order</label><select id="af-sort"><option value="chron">By era</option><option value="az">A to Z</option></select></div>'+
   '<p class="result-meta" id="af-meta" role="status"></p></form><p class="au-jump" id="af-jump"></p><div id="af-out"></div>'+(doctorsOnly&&SC.studyAsks&&SC.studyAsks.doctors?SC.studyAsks.doctors:'');
  render(h,doctorsOnly?'doctors':'authors');
  $('#af-sort').value=AF.sort;$('#af-era').value=one(AF.eras);if($('#af-tag'))$('#af-tag').value=one(AF.tags);
  function row(a){return '<li><a href="#/author/'+a.id+'">'+esc(a.name)+'</a> <span class="au-dt">'+esc(dates(a))+'</span></li>'}
  function draw(){var q=norm(AF.q),eras=Object.keys(AF.eras).filter(function(k){return AF.eras[k]}),tags=Object.keys(AF.tags).filter(function(k){return AF.tags[k]});
    var L=A.filter(function(a){if(doctorsOnly&&!a.doctor)return false;if(eras.length&&eras.indexOf(a.era)<0)return false;if(!doctorsOnly&&tags.length&&!tags.every(function(t){return a.tags.indexOf(t)>=0}))return false;
      if(q){var x=norm(a.name+' '+a.desc+' '+a.wikiDesc+' '+a.tags.join(' ')+' '+a.works.map(function(w){return w.title}).join(' '));return q.split(/\s+/).every(function(t){return x.indexOf(t)>=0})}return true});
    $('#af-meta').textContent=L.length+' of '+(doctorsOnly?A.filter(function(a){return a.doctor}).length:A.length)+' authors';
    var out='',jump=[];
    if(AF.sort==='az'){L=L.slice().sort(function(a,b){return a.name.localeCompare(b.name)});if(L.length)out='<section class="au-grp"><ul class="au-list">'+L.map(row).join('')+'</ul></section>'}
    else{D.eras.forEach(function(e){var g=L.filter(function(a){return a.era===e.id});if(!g.length)return;jump.push('<button type="button" class="au-j" data-jump="'+e.id+'">'+esc(e.label)+'</button>&nbsp;<span class="au-jn">'+g.length+'</span>');
      var open=!!(q||eras.length||tags.length)||!out;  /* polish pass 9: unfiltered, the directory opens on its first era and the rest fold */
      out+='<details class="au-grp" aria-labelledby="af-e-'+e.id+'"'+(open?' open':'')+'><summary><h2 id="af-e-'+e.id+'" tabindex="-1">'+esc(e.label)+' <span>'+esc(e.range)+' · '+g.length+'</span></h2></summary><ul class="au-list">'+g.map(row).join('')+'</ul></details>'})}
    $('#af-jump').innerHTML=jump.length>1?jump.join(' · '):'';$('#af-jump').hidden=jump.length<2;
    $('#af-out').innerHTML=out||'<div class="empty">No authors match. Try clearing a filter.</div>'}
  draw();
  $('.au-bar').addEventListener('submit',function(e){e.preventDefault()});
  $('#af-q').addEventListener('input',function(e){AF.q=e.target.value;draw()});
  $('#af-sort').addEventListener('change',function(e){AF.sort=e.target.value;draw()});
  $('#af-era').addEventListener('change',function(e){AF.eras={};if(e.target.value)AF.eras[e.target.value]=true;draw()});
  if($('#af-tag'))$('#af-tag').addEventListener('change',function(e){AF.tags={};if(e.target.value)AF.tags[e.target.value]=true;draw()});
  $('#af-jump').addEventListener('click',function(e){var b=e.target.closest('.au-j');if(!b)return;var t=document.getElementById('af-e-'+b.dataset.jump);if(t){var dd=t.closest('details');if(dd)dd.open=true;t.scrollIntoView({block:'start'});t.focus({preventScroll:true})}});
}
/* ---------- v6: tabbed author profile ---------- */
var AUTABS=[['works','Works'],['commentaries','Commentaries'],['buy','Buy the Books'],['related','Related']];
var CUR_AU=null;
function auResolve(id){if(AID[id])return AID[id];var c=A.filter(function(a){return a.id.slice(-id.length-1)==='-'+id||a.id.split('-').indexOf(id)>=0&&a.id.split('-').pop()===id});return c.length===1?c[0]:null}
function auTabGet(){try{return localStorage.getItem('bc-au-tab')||''}catch(e){return ''}}
function auTabSet(t){try{localStorage.setItem('bc-au-tab',t)}catch(e){}}
/* Each free reading once: an outside link already shown higher in the header or the Works tab is not listed again below
   (chips and one-link list rows only; hosted "Read here" links are internal and never touched). Mirror: once_each() in tools/build_static.py. */
function auLinkKey(u){return String(u).replace(/^https?:\/\/(www\.)?/i,'').replace(/[\/#]+$/,'')}
function auDedupe(){var seen={},page=$('.au-page'),gone=0;if(!page)return;
  Array.prototype.forEach.call(page.querySelectorAll('.au-head a[href^="http"], #tp-works a[href^="http"]'),function(l){var k=auLinkKey(l.getAttribute('href'));
    if(!seen[k]){seen[k]=1;return}
    var box=l.parentNode;if(box.classList.contains('au-key')){box.removeChild(l);return}
    var list=box.tagName==='LI'&&box.parentNode;if(!list||!(list.classList.contains('linklist')||list.classList.contains('works')))return;
    list.removeChild(box);gone++;
    if(!list.children.length){var h=list.previousElementSibling;if(h&&h.tagName==='H2')h.parentNode.removeChild(h);list.parentNode.removeChild(list)}});
  if(gone&&CUR_AU&&CUR_AU.n.works)auCount('works',Math.max(0,CUR_AU.n.works-gone))}
function auLinkList(L){return '<ul class="linklist">'+L.map(function(l){return '<li><a href="'+esc(l.u)+'"'+(l.int?'':' target="_blank" rel="noopener"')+'><span class="k '+(l.k||'read')+'">'+esc(l.kl||l.k||'read')+'</span>'+esc(l.t)+(l.int?'':'')+(l.n?'<span class="ll-n">'+esc(l.n)+'</span>':'')+'</a></li>'}).join('')+'</ul>'}
function auNames(ids){return ids.filter(function(i){return AID[i]}).map(function(i){return '<a href="#/author/'+i+'">'+esc(AID[i].name)+'</a>'}).join('')}
/* Phase A item 2: authors with no hosted work show a short intro instead of the Wikipedia excerpt: the hand-written
   a.intro, else auIntro(), the same two sentences as tools/author_pages.py intro() (tests/author_pages.test.js). */
var AU_ROLE={saint:'saint',father:'Church Father',pope:'pope',martyr:'martyr',bishop:'bishop',cardinal:'cardinal',theologian:'theologian',philosopher:'philosopher',mystic:'mystic',apologist:'apologist',novelist:'novelist',poet:'poet',historian:'historian',spiritual:'spiritual writer',monastic:'monastic',scripture:'Scripture scholar',convert:'convert',founder:'founder',preacher:'preacher',liturgist:'liturgist',scientist:'scientist',journalist:'journalist',canonist:'canonist',catechist:'catechist'};
function auHosted(id){return window.LIBRARY_DATA.works.some(function(w){return w.authorId===id&&w.editions.some(function(e){return e.text})})}
function auOxford(x){return x.length===1?x[0]:x.length===2?x.join(' and '):x.slice(0,-1).join(', ')+', and '+x[x.length-1]}
function auIntro(a,era,nb,ng,no){if(a.intro)return a.intro;
  var f=function(y){return y<0?(-y)+' BC':String(y)},isn=function(y){return typeof y==='number'&&y%1===0};
  var yrs=isn(a.born)&&isn(a.died)?' ('+f(a.born)+'–'+f(a.died)+')':isn(a.born)?' (born '+f(a.born)+')':isn(a.died)?' (died '+f(a.died)+')':'';
  var roles=(a.tags||[]).filter(function(t){return AU_ROLE.hasOwnProperty(t)}).map(function(t){return AU_ROLE[t]}).slice(0,3);
  var s=a.name+yrs+' appears in our authors list'+(era?' under '+era:'')+(roles.length?', as '+(/^[aeiou]/i.test(roles[0])?'an':'a')+' '+auOxford(roles):'')+'.';
  var pl=function(n,one,many){return n+' '+(n===1?one:many)},parts=[];
  if(ng)parts.push(pl(ng,'edition guide','edition guides'));if(no)parts.push(pl(no,'work','works')+' to read at outside sources');
  if(nb)parts.push(pl(nb,'book','books')+' in the Isidore Index, each linked to its catalog record with a rights badge');
  return s+' '+(parts.length?'This page lists '+auOxford(parts)+'.':'This page links outside sources about '+a.name+'.')}
/* hub books[] (tools/import_modern_authors.py): link-only, rights badge, ISBN as text; no Bookshop button (disabled hook,
   tools/author_pages.py RESEARCH_BOOKSHOP_BUTTONS) */
function auBooks(a){if(!a.books||!a.books.length)return '';var X={status:'link_only',evidence:'In copyright in the United States: we link to it and host nothing.',checked:'2026-11-03'};
  return '<section class="au-sel"><h2>Selected books</h2><p class="small">These books are in copyright. Each title links to its publisher or library record; we host none of them.</p><ul class="au-books">'+a.books.map(function(b){var m=[b.pub,b.y?String(b.y):''].filter(Boolean).join(', ');
  return '<li data-isbn="'+esc(b.isbn)+'">'+(b.url?'<a href="'+esc(b.url)+'" target="_blank" rel="noopener">'+esc(b.t)+'</a>':esc(b.t))+(m?' ('+esc(m)+')':'')+(b.note?', '+esc(b.note):'')+'. <span class="small">ISBN '+esc(b.isbn)+'</span>'+RT.badge(X)+'</li>'}).join('')+'</ul></section>'}
function author(id,tab){
  var a=auResolve(id);if(!a)return notfound();
  if(a.id!==id){location.replace('#/author/'+a.id+(tab?'/'+tab:''));return}
  if(CUR_AU&&CUR_AU.id===a.id&&$('#au-tabs')){auShow(tab||CUR_AU.tab);return}
  var X={};var site=(a.media||[]).filter(function(m){return m.kind==='official'}).map(function(m){return {label:m.label,url:m.url,kind:'site'}}).concat(a.links.filter(function(l){return l.kind==='site'})),wiki=a.links.filter(function(l){return /wikipedia\.org/.test(l.url)})[0];
  var key=[];if(wiki)key.push(['Wikipedia',wiki.url]);if(a.qid)key.push(['Wikidata '+a.qid,'https://www.wikidata.org/wiki/'+a.qid]);else if(a.qidWork)key.push(['Wikidata '+a.qidWork,'https://www.wikidata.org/wiki/'+a.qidWork]);
  site.slice(0,2).forEach(function(l){key.push([l.label,l.url])});
  var h='<a class="backlink" href="#/authors">All authors</a> <a class="backlink" href="#/timeline/person/'+esc(a.id)+'">Find in timeline</a><article class="au-page"><header class="au-head"><div class="detail-head">'+avatar(a,null,1)+'<div><div class="eyebrow">'+esc(ERA[a.era].label)+(a.century&&a.era!==ord(a.century)+'-century'?' · '+ord(a.century)+' century':'')+'</div><h1>'+esc(a.name)+'</h1><div class="dates">'+esc(dates(a))+'</div><div id="au-feast" class="au-feast"></div>'+badges(a,8)+'</div></div>'+
   '<p class="summary dropcap">'+esc(a.desc)+'</p>'+(!auHosted(a.id)?'<p class="au-intro" id="au-intro">'+esc(a.intro||'')+'</p>'+auBooks(a):a.extract?'<div class="extract"><p>'+esc(a.extract)+(a.extract.length>=595?'…':'')+'</p><p class="small wiki-credit"><a href="/credits/#wiki-'+esc(a.id)+'" aria-label="Text credit: Wikipedia excerpt, CC BY-SA 4.0">Text credit</a></p></div>':'')+portraitCredit(a)+
   '<div id="au-saint"></div><div class="au-key" id="au-key">'+key.map(function(k){return '<a class="chip" href="'+esc(k[1])+'" target="_blank" rel="noopener">'+esc(k[0])+'</a>'}).join('')+'</div></header>'+
   '<nav class="au-tabs" id="au-tabs" role="tablist" aria-label="Sections">'+AUTABS.map(function(t){return '<a role="tab" href="#/author/'+a.id+'/'+t[0]+'" data-t="'+t[0]+'" id="tab-'+t[0]+'">'+t[1]+' <span class="tc"></span></a>'}).join('')+'</nav>'+
   AUTABS.map(function(t){return '<section class="au-panel" role="tabpanel" id="tp-'+t[0]+'" aria-labelledby="tab-'+t[0]+'" hidden></section>'}).join('')+'</article>';
  render(h,'authors');document.title=a.name+' · Bibliotheca Catholica';
  var QA=window.SITE_COPY&&window.SITE_COPY.quoteAuthors,QK=$('#au-key');if(QA&&QK&&QA.indexOf(a.id)>=0)QK.insertAdjacentHTML('afterend','<p class="au-quotes small"><a href="/quotes/">Quotations credited to '+esc(a.name)+', checked against the books</a></p>');
  CUR_AU={id:a.id,a:a,tab:'',n:{},ready:{}};
  var T=$('#au-tabs');T.addEventListener('click',function(e){var l=e.target.closest('a[data-t]');if(!l)return;e.preventDefault();var t=l.dataset.t;history.pushState(null,'','#/author/'+a.id+'/'+t);auShow(t,true)});
  auSticky();
  var want=tab||auTabGet()||'works';CUR_AU.want=want;auShow(want);
  // data
  var pend=4;function step(){if(--pend===0)auBuild()}
  loadBooks(function(){step()});loadGuide(function(){step()});lazy('authorx.js','AUTHORX',function(){step()});
  if(a.doctor)lazy('doctors.js','DOCTORS_DATA',function(){step()});else step();
  window.BCSaints.load(function(){if(!CUR_AU||CUR_AU.id!==a.id)return;var el=$('#au-saint'),ph=window.BCSaints.authorPanel(a.id);if(el&&ph){el.innerHTML=ph;C_SAINT[a.id]=1;if(!a.doctor){var f=$('#au-feast');if(f)f.innerHTML=''}auDedupe()}});
}
var C_SAINT={};
function auSticky(){var tb=document.querySelector('.topbar');var T=$('#au-tabs');if(!tb||!T)return;T.style.top=(tb.getBoundingClientRect().height-1)+'px'}
window.addEventListener('resize',function(){if($('#au-tabs'))auSticky()});
function auShow(t,user){var C=CUR_AU;if(!C)return;var ok=AUTABS.map(function(x){return x[0]});if(ok.indexOf(t)<0)t='works';
  var el=$('#tab-'+t);if(el&&el.hidden&&C.built){t='works';if($('#tab-works').hidden)t='commentaries'}
  C.tab=t;if(user||C.built)auTabSet(t);
  if(C.built){var hh='#/author/'+C.id+'/'+t;var cur=location.hash;if(/^#\/author\/[^/]+\/./.test(cur)&&cur!==hh)history.replaceState(null,'',hh)}
  document.querySelectorAll('#au-tabs a').forEach(function(x){var on=x.dataset.t===t;x.classList.toggle('on',on);x.setAttribute('aria-selected',on?'true':'false')});
  document.querySelectorAll('.au-panel').forEach(function(p){p.hidden=p.id!=='tp-'+t});
  if(user){var T=$('#au-tabs');var y=T.getBoundingClientRect().top;var top=parseFloat(T.style.top)||0;if(y<top+2)window.scrollTo(0,T.offsetTop-top+1)
    var on=document.querySelector('#au-tabs a.on');if(on&&on.scrollIntoView)on.scrollIntoView({block:'nearest',inline:'nearest'})}
  document.title=C.a.name+(t!=='works'?' · '+AUTABS.filter(function(x){return x[0]===t})[0][1]:'')+' · Bibliotheca Catholica'}
function auCount(t,n,keep){var C=CUR_AU;C.n[t]=n;var el=$('#tab-'+t);if(!el)return;el.querySelector('.tc').textContent=n?n.toLocaleString():'0';el.hidden=!n&&!keep;el.classList.toggle('empty',!n)}
function auBuild(){var C=CUR_AU;if(!C||!$('#au-tabs'))return;var a=C.a;var X=((window.AUTHORX||{}).by||{})[a.id]||{};C.X=X;
  var DR=a.doctor&&window.DOCTORS_DATA?window.DOCTORS_DATA.doctors[a.id]:null;
  // feast
  var fe=DR?[DR.feast]:(X.feast||[]);if(C_SAINT[a.id]&&!DR)fe=[];if(fe.length)$('#au-feast').innerHTML='<span class="k">Feast</span> '+esc(fe.join(' · '))+(DR?'':' <span class="small muted" title="From Wikidata; calendars differ">(Wikidata'+(fe.length>1?'; calendars differ':'')+')</span>');
  if(X.ce){var k=$('#au-key');if(k&&!/cathen/.test(k.innerHTML))k.insertAdjacentHTML('beforeend','<a class="chip" href="'+esc(X.ce)+'" target="_blank" rel="noopener">Catholic Encyclopedia</a>')}
  var ai=$('#au-intro');if(ai&&!a.intro)ai.textContent=auIntro(a,ERA[a.era]?ERA[a.era].label:'',(B&&B.by[a.id]||[]).filter(function(b){return !efOf(b.id)}).length,GD?GD.editions.filter(function(w){return w.aid===a.id}).length:0,a.works.filter(function(w){return w.url}).length);
  auWorks(a,X,DR);auComm(a,X,DR);auBuy(a);auRel(a,X);
  C.built=true;var want=C.want;var el=$('#tab-'+want);if(!el||el.hidden){want=['works','commentaries'].filter(function(t){return !$('#tab-'+t).hidden})[0]}auShow(want)}
function auWorks(a,X,DR){var p=$('#tp-works'),n=window.LIBRARY_DATA.works.filter(function(w){return w.authorId===a.id}).length,h=window.BCLibrary.authorWorks(a.id);
  if(DR){h+='<div id="au-free"></div>';n+=DR.works.length}
  if(a.works.length){n+=a.works.length;h+='<h2>Works to read online (New Advent)</h2><ul class="works">'+a.works.map(function(w){return '<li><a href="'+esc(w.url)+'" target="_blank" rel="noopener">'+esc(w.title)+'</a></li>'}).join('')+'</ul>'}
  var rd=a.links.filter(function(l){return l.kind==='read'}).map(function(l){return {k:'read',t:l.label,u:l.url}});
  if(X.ws)rd.push({k:'read',t:'Author page on Wikisource',u:X.ws});
  var more=a.links.filter(function(l){return l.kind==='search'}).map(function(l){return {k:'search',t:l.label,u:l.url}});
  if(a.isidoreFolder){var iso=a.isoRec||D.isidore.filter(function(i){return i.f===a.isidoreFolder})[0];if(iso)more.unshift({k:'search',kl:'index',t:'All their books in the Isidore Index',u:isoAuthorHref(iso),int:1})}
  if(X.wq)more.push({k:'about',kl:'quotes',t:'Quotations on Wikiquote',u:X.wq});
  if(a.qid)more.push({k:'about',kl:'data',t:'Wikidata item '+a.qid,u:'https://www.wikidata.org/wiki/'+a.qid});
  n+=rd.length;
  if(rd.length)h+='<h2>Read free online</h2>'+auLinkList(rd);
  if(X.own){n+=X.own.length;h+='<h2>Writing &amp; media by '+esc(a.name)+'</h2>'+auLinkList(X.own.map(function(o){return {k:o.k==='substack'?'read':'site',kl:o.k,t:o.t,u:o.u,n:o.n}}))}
  var L=(B&&B.by[a.id]||[]).slice().sort(function(x,y){return x.tn.localeCompare(y.tn)});n+=L.length;
  if(L.length){
    h+='<h2>Books in the Isidore Index <span class="small">('+L.length+')</span></h2><ul class="rows au-books" id="au-bl"></ul><div id="au-blm"></div>'}
  if(more.length)h+='<h2>Search &amp; data</h2>'+auLinkList(more);
  p.innerHTML=h||'<div class="empty">No free texts are linked yet.</div>';auCount('works',n);auDedupe();
  if(DR)readFree(a);
  if(L.length){var lim=20;function draw(){$('#au-bl').innerHTML=L.slice(0,lim).map(auBook).join('');
      $('#au-blm').innerHTML=L.length>lim?'<button class="btn ghost" id="au-more">Show all '+L.length+'</button>':''}
    draw();p.addEventListener('click',function(e){if(e.target.id==='au-more'){lim=1e9;draw()}})}}
/* Design part 2 fix: on author pages each Isidore Index book is one row (title, rights badge, year and publisher, one
   text link). No format or tag chips; the record page shows formats and gates every file link by its badge (rule 10). */
function auBook(b){return '<li class="au-book"><a class="au-book-t" href="#/isidore/book/'+b.id+'" data-rights="'+rightsOf(b).status+'">'+esc(b.t)+'</a>'+efBadge(b.id)+'<span class="au-book-m">'+[b.y,b.pub].filter(Boolean).map(esc).join(' · ')+'</span> <a class="au-book-l" href="'+esc(bookUrl(b))+'" target="_blank" rel="noopener">isidore.co book page</a></li>'}
var WOF={k:'podcast',t:'Way of the Fathers (Catholic Culture podcast)',u:'https://www.catholicculture.org/commentary/category/way-fathers/',n:'A podcast on the Fathers and Doctors of the Church.'};
function auComm(a,X,DR){var p=$('#tp-commentaries'),n=0,h='';var cm=(X.comm||[]).slice();
  var feat=cm.filter(function(c){return c.feat});cm=cm.filter(function(c){return !c.feat});
  if(feat.length){n+=feat.length;h+=feat.map(function(c){return '<a class="au-feat" href="'+esc(c.u)+'" target="_blank" rel="noopener"><span class="eyebrow">Featured column</span><b>'+esc(c.t)+'</b><span>'+esc(c.n)+'</span></a>'}).join('')}
  if(a.doctor||/apostolic|ante-nicene|post-nicene|desert/.test(a.era))cm.push(WOF);
  if(cm.length){n+=cm.length;h+='<h2>Commentary, podcasts &amp; Substacks</h2>'+auLinkList(cm.map(function(c){return {k:c.k==='substack'?'read':(c.k==='society'?'site':'about'),kl:c.k,t:c.t,u:c.u,n:c.n}}))}
  if(X.studies){n+=X.studies.length;h+='<h2>Studies &amp; biographies by authors in our library</h2>'+auLinkList(X.studies.filter(function(s){return AID[s[0]]}).map(function(s){return {k:'read',kl:'study',t:AID[s[0]].name+', '+s[1],u:'#/author/'+s[0],int:1}}))}
  var ref=[];if(X.ce)ref.push({k:'about',kl:'1913',t:'Catholic Encyclopedia article',u:X.ce,n:'The 1913 Catholic Encyclopedia at New Advent.'});
  if(X.sep)ref.push({k:'about',kl:'SEP',t:'Stanford Encyclopedia of Philosophy',u:X.sep});if(X.iep)ref.push({k:'about',kl:'IEP',t:'Internet Encyclopedia of Philosophy',u:X.iep});
  var wiki=a.links.filter(function(l){return /wikipedia\.org/.test(l.url)})[0];if(wiki)ref.push({k:'about',kl:'bio',t:'Biography on Wikipedia',u:wiki.url});
  a.links.filter(function(l){return l.kind==='about'&&!/wikipedia|cathen/.test(l.url)}).forEach(function(l){ref.push({k:'about',t:l.label,u:l.url})});
  if(ref.length){n+=ref.length;h+='<h2>Reference articles</h2>'+auLinkList(ref)}
  var ab=(X.about||[]).map(function(i){return B&&B.ids[i]}).filter(Boolean);
  if(ab.length){n+=ab.length;h+='<div class="rule"></div><h2>Books about '+esc(a.name)+' in the Isidore Index <span class="small">('+ab.length+')</span></h2><div class="blist compact">'+ab.slice(0,30).map(function(b){return brow(b)}).join('')+'</div>'}
  var mail='mailto:micahwatson@bibliothecacatholica.com?subject='+encodeURIComponent('Commentary on '+a.name);
  h+=(n?'<div class="au-cta small-cta">':'<div class="au-cta"><h2>Commentaries coming soon.</h2>')+'<p>'+(n?'Want to write about '+esc(a.name)+'? ':'Want to write one? ')+'We are looking for writers to contribute original commentary on '+esc(a.name)+(n?'.':', from short introductions to close readings.')+'</p><a class="btn'+(n?' ghost':'')+'" href="'+mail+'">Write a commentary ✉</a></div>';
  p.innerHTML=h;auCount('commentaries',n,true)}
/* Affiliate preview (2026-11-09): authors of classic Catholic works also get "Browse TAN Books" (data/print-editions.js, the same HTML
   as their static page, with its own disclosure). */
function auBuy(a){var p=$('#tp-buy');var L=GD?GD.editions.filter(function(w){return w.aid===a.id}):[];var T=((window.PRINT_EDITIONS||{}).authors||{})[a.id];
  if(!L.length&&T){p.innerHTML=T.html;auCount('buy',1);return}
  if(!L.length){p.innerHTML='';auCount('buy',0);return}
  p.innerHTML='<p class="lede small">Our recommended translations and editions of '+esc(a.name)+', with verified ISBNs where we could confirm them. See the full <a href="#/editions">Editions &amp; Translations</a> guide.</p><div class="ed-list">'+L.map(edCard).join('')+'</div><p class="au-buy-more"><a class="btn ghost" href="'+esc(bookshopUrl('',a.name))+'" target="_blank" rel="noopener sponsored">More by '+esc(a.name)+' on Bookshop.org</a>'+(AFF.bookshopShop?'<a class="btn ghost" href="'+esc(AFF.bookshopShop)+'" target="_blank" rel="noopener sponsored">Our Bookshop.org shop</a>':'')+'</p>'+(T?T.html:discl());
  auCount('buy',L.reduce(function(n,w){return n+w.picks.length},0))}
function auRel(a,X){var p=$('#tp-related'),n=0,h='';
  function grp(t,ids){ids=(ids||[]).filter(function(i){return AID[i]&&i!==a.id});if(!ids.length)return;n+=ids.length;h+='<h2>'+t+'</h2><div class="related">'+auNames(ids)+'</div>'}
  grp('Influenced by',X.infl);grp('Influenced',X.inflOn);grp('Teachers',X.stof);grp('Students',X.stu);
  if(X.wroteOn){n+=X.wroteOn.length;h+='<h2>Wrote about</h2>'+auLinkList(X.wroteOn.filter(function(s){return AID[s[0]]}).map(function(s){return {k:'read',kl:'study',t:AID[s[0]].name+': '+s[1],u:'#/author/'+s[0],int:1}}))}
  var XB=(window.AUTHORX||{}).by||{};
  (X.order||[]).forEach(function(o){var ids=A.filter(function(b){return b.id!==a.id&&((XB[b.id]||{}).order||[]).indexOf(o)>=0}).map(function(b){return b.id});grp('Also '+o+' <span class="small">('+ids.length+')</span>',ids.slice(0,24))});
  var same=A.filter(function(b){return b.era===a.era&&b.id!==a.id}).slice(0,16).map(function(b){return b.id});grp('Also in this era: '+esc(ERA[a.era].label),same);
  if(X.lists){n+=X.lists.length;h+='<h2>On our reading lists</h2>'+auLinkList(X.lists.map(function(l){return {k:'read',kl:'list',t:l[1],u:'#/reading/'+l[0],int:1}}))}
  var lv=$('#au-ed-l');h+='<div id="au-rp"></div>';
  p.innerHTML=h;auCount('related',n+(X.rare||[]).length+(X.proj||[]).length);
  if(X.rare)lazy('rare.js','RARE_DATA',function(R){var box=$('#au-rp');if(!box||!R)return;var M={};R.items.forEach(function(r){M[r.id]=r});var L=X.rare.map(function(i){return M[i]}).filter(Boolean);
    box.insertAdjacentHTML('afterbegin','<h2>Rare &amp; Obscure</h2>'+auLinkList(L.map(function(r){return {k:'read',kl:'rare',t:r.t,u:'#/rare/'+encodeURIComponent(r.id),int:1,n:[r.a,r.lang].filter(Boolean).join(' · ')}})))});
  if(X.proj)lazy('projects.js','PROJECTS_DATA',function(R){var box=$('#au-rp');if(!box||!R)return;var M={};R.items.forEach(function(r){M[r.id]=r});var L=X.proj.map(function(i){return M[i]}).filter(Boolean);
    box.insertAdjacentHTML('beforeend','<h2>Projects &amp; translations</h2>'+auLinkList(L.map(function(r){return {k:'site',kl:'project',t:r.n,u:r.u,n:r.d}})))},'20261130-vetera-novis')}

/* Phase B item 5: data/data.js carries slim authors only. The author page and timeline wait for data/authors-detail.js
   (merged into each author once; static author and timeline pages preload it), and search and the Isidore A-Z list
   load data/isidore-authors.js. Both files are
   cache-busted by content tokens in data.js (tools/hubio.py). On a static page's first paint the prerender stays until
   the data arrives, so nothing shifts; on in-app navigation a short loading note shows. */
D.isidore=D.isidore||[];
function hubDetail(cb){lazy('authors-detail.js','HUB_DETAIL',function(X){if(X&&!X.merged){X.merged=true;Object.keys(X.by).forEach(function(id){var a=AID[id];if(a)Object.assign(a,X.by[id])})}cb(!!X)},D.detailV)}
function hubIsidore(cb){lazy('isidore-authors.js','HUB_ISIDORE',function(L){cb(!!L)},D.isidoreV)}
function hubNeed(list,cb){var left=list.length,ok=true,hash=location.hash;main.setAttribute('aria-busy','true');
  var t=setTimeout(function(){if(left&&location.hash===hash&&!main.querySelector('.static-prerender'))main.innerHTML='<div class="empty" role="status">Loading…</div>'},400);
  list.forEach(function(f){f(function(r){ok=ok&&r;if(--left)return;clearTimeout(t);main.removeAttribute('aria-busy');if(location.hash!==hash)return;
    if(ok)cb();else render('<div class="empty"><h2>This page could not load</h2><p>Check your connection and <a href="'+esc(location.href)+'">reload</a>, or browse the <a href="/authors/">authors list</a>.</p></div>','')})})}
function timeline(scope,focus){window.BCTimeline.view(render,{scope:scope==='person'?'all':scope||'all',focus:scope==='person'?focus:null})}

/* ---------- v4 lazy data: doctors' free texts, rare works, projects ---------- */
var LZ={};
function lazy(file,gv,cb,ver){var st=LZ[gv]||(LZ[gv]={w:[],l:false,d:null});if(st.d){cb&&cb(st.d);return}if(cb)st.w.push(cb);if(st.l)return;st.l=true;
  function done(){st.d=window[gv]||null;if(st.d&&LZIDX[gv])LZIDX[gv](st.d);st.w.splice(0).forEach(function(f){try{f(st.d)}catch(e){console.warn(e)}})}
  if(window[gv]){setTimeout(done,0);return}var sc=document.createElement('script');sc.src='data/'+file+'?v='+(((window.SITE_COPY||{}).dataV||{})[file]||ver||'20261103-v26');sc.onload=done;sc.onerror=done;document.head.appendChild(sc)}
var LZIDX={HUB_ISIDORE:function(L){D.isidore=L;isoIdx(L)},
  RARE_DATA:function(R){R.items.forEach(function(r){IDX.push({type:'Rare & Obscure',t:r.t,s:(r.a||'')+(r.d?' · '+longDate(r.d):'')+' · '+r.th,h:'#/rare/'+encodeURIComponent(r.id),x:norm(r.t+' '+r.o+' '+r.a+' '+r.th+' '+r.g+' '+r.w+' '+r.lang),w:1.8})})},
  PROJECTS_DATA:function(R){R.items.forEach(function(p){IDX.push({type:'Projects & Translations',t:p.n,s:p.cat+' · '+p.d,h:p.u,ext:1,x:norm(p.n+' '+p.cat+' '+p.d+' '+p.tx+' '+p.lang),w:2})})}};
var PDL={pd:['pd','Public domain'],orig:['pd','PD · original language'],free:['free','Free to read · not PD'],cr:['cr','Copyrighted'],unc:['unc','Rights uncertain']};
function readFree(a){var box=$('#au-free');if(!box)return;lazy('doctors.js','DOCTORS_DATA',function(R){box=$('#au-free');if(!box||!R)return;var d=R.doctors[a.id];if(!d){box.innerHTML='';return}
  var meta='<p class="dr-meta"><b>Feast:</b> '+esc(d.feast)+' · <b>Declared a Doctor:</b> '+esc(d.decl)+' by '+esc(d.by)+'</p>'+(d.feastNote?'<p class="dr-meta">'+esc(d.feastNote)+' <a href="'+esc(d.feastSrc)+'" target="_blank" rel="noopener">Decree</a></p>':'');
  var h='<div class="rule"></div><h2>Read free: key works</h2>'+meta+'<p class="small muted">Every link in this list goes out to the library that holds that copy; the copies in this list are not hosted by Bibliotheca Catholica. Rights are judged by the specific edition linked (US public domain by date: first published '+(new Date().getFullYear()-96)+' or earlier).</p><div class="rf">';
  d.works.forEach(function(w){h+='<div class="rf-w"><h3>'+esc(w.t)+'</h3>';if(!w.links.length){h+='<p class="rf-gap">'+esc(w.gap||'No free full text found yet.')+'</p></div>';return}
    if(w.gap)h+='<p class="rf-gap">'+esc(w.gap)+'</p>';
    h+='<ul>'+w.links.map(function(l){var p=PDL[l.pd]||PDL.unc;return '<li><a href="'+esc(l.u)+'" target="_blank" rel="noopener">'+esc(l.s)+'</a><span class="rf-d">'+esc([l.tr,l.y].filter(Boolean).join(', '))+'</span><span class="pdb pdb-'+p[0]+'" title="'+esc(l.pds)+'">'+p[1]+'</span>'+(l.fl?'<span class="rf-fl">'+esc(l.fl)+'</span>':'')+'</li>'}).join('')+'</ul></div>'});
  box.innerHTML=h+'</div>';auDedupe()})}
/* "2026-07-27" reads as "July 27, 2026"; any other form of date is shown as recorded. */
function longDate(d){return String(d||'').replace(/^(\d{4})-(\d\d)-(\d\d)$/,function(m,y,mo,day){return ['January','February','March','April','May','June','July','August','September','October','November','December'][mo-1]+' '+(+day)+', '+y})}
function rare(focus){
  var h='<div class="page-head"><div class="eyebrow">Thesauri absconditi</div><h1>Rare &amp; Obscure</h1><p class="lede">Forgotten Catholic books in the digital archives: recusant tracts, Baroque scholastics, Counter-Reformation polemic, incunabula, and old periodicals, with new English translations, grouped by theme.</p></div>'+
   '<div class="callout">Almost every item is an early scan in the US public domain; it opens on the Internet Archive. The ten <b>modern community translations</b> carry no license, so we link only to their archive pages. Two items are <b>non-Catholic replies</b>, labeled and kept only for context.</div>'+
   '<div class="toolbar"><input type="search" id="rr-q" placeholder="Filter by title, author, language…"><div class="chips" id="rr-c"></div></div><div id="rr-out"><div class="loading">Loading the collection…</div></div>';
  render(h,'rare');
  lazy('rare.js','RARE_DATA',function(R){if(!$('#rr-out'))return;if(!R){$('#rr-out').innerHTML='<div class="empty">The collection failed to load.</div>';return}
    var cur='',q='';var th=R.themes.filter(function(t){return R.items.some(function(r){return r.th===t})});
    function short(t){return t.replace(' (seed cluster)','').replace('Cornaeus & the Würzburg/Bamberg Jesuit controversialists','Cornaeus & Würzburg Jesuits').replace('19th-c. neo-scholastic revival & critical editions','19th-c. neo-scholastics').replace('Flagged: non-Catholic responses (context only)','Non-Catholic (context)')}
    $('#rr-c').innerHTML='<button class="chip on" data-c="">All '+R.items.length+'</button>'+th.map(function(t){return '<button class="chip" data-c="'+esc(t)+'">'+esc(short(t))+'</button>'}).join('');
    function card(r){var b=r.nonc?'<span class="pdb pdb-cr">Non-Catholic · context only</span>':'';b+=r.notpd?'<span class="pdb pdb-free">Modern translation · not public domain · link only</span>':'<span class="pdb pdb-pd">Public domain</span>';if(r.ai)b+='<span class="pdb pdb-unc">AI-assisted translation</span>';
      return '<div class="rare'+(r.nonc?' nonc':'')+'" id="rr-'+esc(r.id)+'"><h3>'+esc(r.t)+'</h3><div class="rare-o">'+esc(r.o.length>140?r.o.slice(0,140)+'…':r.o)+'</div><div class="rare-m">'+esc([r.a,longDate(r.d),r.lang].filter(Boolean).join(' · '))+'</div><p>'+esc(r.w)+'</p>'+(r.nonc?'<p class="small muted">'+esc(r.cs)+'</p>':'')+'<div class="rare-b">'+b+'</div><div class="rare-l">'+r.links.map(function(l){return '<a href="'+esc(l[1])+'" target="_blank" rel="noopener">'+esc(l[0])+'</a>'}).join('')+'</div></div>'}
    function draw(){var t=norm(q),out='';th.forEach(function(c){if(cur&&c!==cur)return;var L=R.items.filter(function(r){return r.th===c&&(!t||norm(r.t+' '+r.o+' '+r.a+' '+r.lang+' '+r.w).indexOf(t)>=0)});if(!L.length)return;out+='<div class="cat-title"><h2>'+esc(c)+' <span class="small">('+L.length+')</span></h2></div><div class="rare-grid">'+L.map(card).join('')+'</div>'});$('#rr-out').innerHTML=out||'<div class="empty">Nothing matches.</div>'}
    draw();$('#rr-q').addEventListener('input',function(e){q=e.target.value;draw()});
    $('#rr-c').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;cur=b.dataset.c;document.querySelectorAll('#rr-c .chip').forEach(function(x){x.classList.toggle('on',x===b)});draw()});
    if(focus){var el=document.getElementById('rr-'+focus);if(el){el.classList.add('hl');el.scrollIntoView({block:'center'})}}})}
function projects(){
  var h='<div class="page-head"><div class="eyebrow">Opera in fieri</div><h1>Projects &amp; Translations</h1><p class="lede">The new wave of Catholic digital projects: open translations, datasets and APIs, liturgy apps, Bible tools, and digital libraries.</p></div>'+
   '<div class="callout">Many 2026 translations are <b>AI-assisted</b>, and are labeled so. Scholars urge caution in citing them; for study, prefer the human translations, which are listed first.</div>'+
   '<div class="toolbar"><input type="search" id="pj-q" placeholder="Filter projects…"><div class="chips" id="pj-c"></div></div><div id="pj-out"><div class="loading">Loading projects…</div></div>';
  render(h,'projects');
  lazy('projects.js','PROJECTS_DATA',function(R){if(!$('#pj-out'))return;if(!R){$('#pj-out').innerHTML='<div class="empty">Failed to load.</div>';return}
    var order=['translation','digital library','Bible','liturgy app','dataset/API','tool','other'];var CL={translation:'Translations','digital library':'Digital libraries',Bible:'Bible','liturgy app':'Liturgy apps','dataset/API':'Datasets & APIs',tool:'Tools',other:'Other'};
    var cats=order.filter(function(c){return R.items.some(function(p){return p.cat===c})});var cur='',q='',hum=false;
    $('#pj-c').innerHTML='<button class="chip on" data-c="">All '+R.items.length+'</button>'+cats.map(function(c){return '<button class="chip" data-c="'+esc(c)+'">'+esc(CL[c]||c)+'</button>'}).join('')+'<button class="chip" id="pj-h" type="button">Human translations only</button>';
    function card(p){var b=p.ai==='ai'?'<span class="pdb pdb-unc" title="'+esc(p.ais)+'">AI-assisted</span>':p.ai==='human'?(p.cat==='translation'?'<span class="pdb pdb-pd">Human translation</span>':''):'<span class="pdb pdb-free" title="'+esc(p.ais)+'">AI use unclear</span>';
      return '<div class="proj"><h3><a href="'+esc(p.u)+'" target="_blank" rel="noopener">'+esc(p.n)+'</a></h3><div class="rare-b">'+b+(p.lang?'<span class="pdb">'+esc(p.lang.replace(/\s*->\s*/g,' to '))+'</span>':'')+'</div><p>'+esc(p.d)+'</p>'+
       '<div class="proj-m">'+(p.lic?'<div><b>License:</b> '+esc(p.lic)+'</div>':'')+(p.m&&!/^not (named|stated)/i.test(p.m)?'<div><b>Maintainer:</b> '+esc(p.m)+'</div>':'')+(p.note?'<div><b>Note:</b> '+esc(p.note)+'</div>':'')+(p.st!=='200'?'<div class="muted">This site did not respond when we last checked.</div>':'')+'</div>'+
       '<div class="rare-l">'+(p.gh?'<a href="'+esc(p.gh)+'" target="_blank" rel="noopener">GitHub'+(p.stars?', '+esc(p.stars)+' stars':'')+'</a>':'')+(p.h.length?'<span class="muted">On X:</span>':'')+p.h.map(function(x){return '<a href="https://x.com/'+esc(x.replace('@',''))+'" target="_blank" rel="noopener">'+esc(x)+'</a>'}).join('')+'</div></div>'}
    function ok(p){var t=norm(q);if(hum&&!(p.cat==='translation'&&p.ai==='human'))return false;return !t||norm(p.n+' '+p.d+' '+p.tx+' '+p.lang+' '+p.why).indexOf(t)>=0}
    function draw(){var out='';if(!cur&&!q&&!hum){var S=R.items.filter(function(p){return p.std});out+='<div class="cat-title"><h2>Standouts</h2></div><div class="rare-grid">'+S.map(card).join('')+'</div>'}
      cats.forEach(function(c){if(cur&&c!==cur)return;var L=R.items.filter(function(p){return p.cat===c&&ok(p)&&(cur||q||hum||!p.std)});if(!L.length)return;out+='<div class="cat-title"><h2>'+esc(CL[c]||c)+' <span class="small">('+L.length+')</span></h2></div><div class="rare-grid">'+L.map(card).join('')+'</div>'});$('#pj-out').innerHTML=out||'<div class="empty">Nothing matches.</div>'}
    draw();$('#pj-q').addEventListener('input',function(e){q=e.target.value;draw()});
    $('#pj-c').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;if(b.id==='pj-h'){hum=!hum;b.classList.toggle('on',hum);draw();return}cur=b.dataset.c;document.querySelectorAll('#pj-c .chip').forEach(function(x){if(x.id!=='pj-h')x.classList.toggle('on',x===b)});draw()})},'20261130-vetera-novis')}
function openData(){
  var h='<div class="page-head"><div class="eyebrow">Data aperta</div><h1>Open Data</h1><p class="lede">The Isidore Index, curated authors, editions, Doctors’ free texts, rare works, and projects, as documented JSON and CSV. These datasets and the reading catalog below are dedicated to the public domain under <a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener">CC0</a>, so you may reuse them without asking; a link back is appreciated. CC0 covers only this data, not the texts, Wikipedia summaries, portraits, or other third-party material it points to (see <a href="'+LICENSING_URL+'">Licensing</a>).</p></div>'+
   '<div class="callout">Read the <a href="'+odUrl('data/open/README.md')+'" target="_blank" rel="noopener">README</a> for how each dataset was made and its caveats. CC0 covers our compilation and curation; it does not cover third-party texts reached through the links, and no Wikipedia text is included. The <a href="'+odUrl('data/open/manifest.json')+'" target="_blank" rel="noopener">manifest</a> lists every field.</div><div id="od-out"><div class="loading">Loading…</div></div>';
  h+='<section class="panel"><h2>The reading room</h2><p>'+libCount('works')+' work records ('+libCount('editions')+' editions, '+libCount('hosted')+' hosted here) with edition sources, contributor roles, access labels, and hosted-copy checksums. Rights notices for texts remain separate from catalog metadata.</p><a class="btn ghost" href="data/library.json" download>Download catalog JSON</a> · <a href="docs/CATALOG.md" target="_blank" rel="noopener">Sources &amp; editorial notes</a></section>';
  render(h,'data');
  lazy('open.js','OPEN_MANIFEST',function(M){if(!$('#od-out'))return;if(!M){$('#od-out').innerHTML='<div class="empty">Manifest failed to load.</div>';return}
    $('#od-out').innerHTML='<div class="od-grid">'+M.datasets.map(function(d){var f=Object.keys(d.fields);return '<div class="od"><h3>'+esc(d.name)+' <span class="small muted">'+d.count.toLocaleString()+' records</span></h3><p>'+esc(d.description)+'</p><div class="dl-row"><a class="btn ghost" href="'+odUrl(d.json)+'" download>JSON</a><a class="btn ghost" href="'+odUrl(d.csv)+'" download>CSV</a></div><details><summary>'+f.length+' fields</summary><dl class="od-f">'+f.map(function(k){return '<dt>'+esc(k)+'</dt><dd>'+esc(d.fields[k])+'</dd>'}).join('')+'</dl></details></div>'}).join('')+'</div><p class="small muted">Generated '+esc(M.generated)+'.</p>'})}
/* v18: counts come from the catalog itself, never typed into copy */
function libCount(k){var W=(window.LIBRARY_DATA&&window.LIBRARY_DATA.works)||[];if(k==='works')return W.length;var n=0;W.forEach(function(w){w.editions.forEach(function(e){if(k==='editions'||(e.text&&!e.retired))n++})});return n}
var LICENSING_URL='/licensing/';
function odUrl(p){return (location.protocol==='file:'?'https://bibliothecacatholica.com/':'')+p}
function season(d){d=d||new Date();var y=d.getFullYear();function easter(Y){var a=Y%19,b=Math.floor(Y/100),c=Y%100,dd=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-dd-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),mo=Math.floor((h+l-7*m+114)/31),da=((h+l-7*m+114)%31)+1;return new Date(Y,mo-1,da)}
  function add(x,n){var r=new Date(x);r.setDate(r.getDate()+n);return r}var t=new Date(y,d.getMonth(),d.getDate());
  var E=easter(y),ash=add(E,-46),holyThu=add(E,-3),pent=add(E,49);var xmas=new Date(y,11,25),adv=add(xmas,-((xmas.getDay()||7)+21));
  var ep=new Date(y,0,6),bapt=add(ep,7-ep.getDay());
  if(t>=adv&&t<xmas)return {n:'Advent',c:'violet'};if(t>=xmas||t<=bapt)return {n:'Christmas',c:'white'};
  if(t>=ash&&t<holyThu)return {n:'Lent',c:'violet'};if(t>=holyThu&&t<E)return {n:'the Sacred Triduum',c:'red'};
  if(t>=E&&t<=pent)return {n:'Eastertide',c:'white'};return {n:'Ordinary Time',c:'green'}}
/* Pray audit (2026-11-30): the Hodie links are the hub's own "Daily" resources (tools/resources.py), drawn once here and left
   out of the directory below, so the page no longer lists them twice. Catholic Culture's day page gets the reader's date. */
function dailyPanel(R){var d=new Date(),s=season(d);var ds=d.toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric',year:'numeric'}),iso=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
  var L=(R||[]).filter(function(r){return r.category==='Daily'});
  function u(x){return /catholicculture\.org\/culture\/liturgicalyear\/calendar\/day\.cfm$/.test(x)?x+'?date='+iso:x}
  return '<section class="daily" id="pr-today" aria-labelledby="pr-today-h"><div class="daily-head"><div><div class="eyebrow">Hodie · today</div><h2 id="pr-today-h" tabindex="-1">'+esc(ds)+'</h2><p class="season"><span class="sw sw-'+s.c+'" aria-hidden="true"></span>'+esc(s.n)+'</p></div></div><div id="hodie-saints"></div>'+(function(){function li(r){return '<li><a href="'+esc(u(r.url))+'" target="_blank" rel="noopener">'+esc(r.name)+'</a> <span class="muted">'+esc(r.desc)+'</span></li>'}return '<ul class="rows daily-links">'+L.slice(0,2).map(li).join('')+'</ul>'+(L.length>2?'<details class="daily-more"><summary>More daily readings</summary><ul class="rows daily-links">'+L.slice(2).map(li).join('')+'</ul></details>':'')})()+'</section>'}
/* Pray audit (2026-11-30): a compact jump bar (buttons that scroll and focus, like the licensing page's .lic-j, because the
   hash router would read an #anchor as a route). Labels are the groups' short names (j) in data/prayers.js. */
function prayersJump(){if(!PR)return '';var J=PR.groups.map(function(g,i){return ['pr-g-'+i,g.j||g.t]});J.push(['pr-rosary','Rosary'],['pr-res','Resources']);
  return '<nav class="pr-jump" aria-label="On this page"><ul>'+J.map(function(x){return '<li><button type="button" class="lic-j" data-jump="'+x[0]+'">'+esc(x[1])+'</button></li>'}).join('')+'</ul></nav>'}
function prayerText(t){return esc(t).split('\n').map(function(l){return '<p>'+l.replace(/^(V\.|R\.)/,'<b class="vr">$1</b>')+'</p>'}).join('')}
function prayersBlock(){if(!PR)return '';var dow=new Date().getDay();var today={1:0,6:0,4:1,2:2,5:2,3:3,0:3}[dow];
  var h='<p class="pr-caption">'+esc(PR.note)+' Tap a prayer to open it; tap <b>Latin</b> to see the Latin text.</p><div class="pr-wrap">';
  PR.groups.forEach(function(g,gi){h+='<div class="cat-title" id="pr-g-'+gi+'"><h2 tabindex="-1">'+esc(g.t)+'</h2></div><div class="pr-list">'+g.items.map(function(p){return '<details class="prayer" id="pr-'+p.id+'"><summary>'+esc(p.t)+'</summary><div class="pr-body"><div class="pr-en">'+prayerText(p.en)+'</div>'+(p.la?'<div class="pr-la" hidden lang="la">'+prayerText(p.la)+'</div>':'')+(p.note?'<p class="pr-note">'+esc(p.note)+'</p>':'')+'<div class="pr-tools">'+(p.la?'<button class="chip pr-lat" type="button">Latin</button>':'')+'<a class="chip" href="#/prayers/'+p.id+'">Link</a></div></div></details>'}).join('')+'</div>'});
  var R=PR.rosary;h+='<div class="cat-title" id="pr-rosary"><h2 tabindex="-1">The Holy Rosary</h2></div><div class="rosary"><ol class="ro-how">'+R.how.map(function(x){return '<li>'+esc(x)+'</li>'}).join('')+'</ol><div class="ro-sets">'+R.sets.map(function(s,i){return '<div class="ro-set'+(i===today?' today':'')+'"><h3>'+esc(s.t)+'</h3><div class="ro-d">'+esc(s.d)+(i===today?' · <b>today</b>':'')+'</div><ol>'+s.m.map(function(m){return '<li>'+esc(m)+'</li>'}).join('')+'</ol></div>'}).join('')+'</div></div></div>';
  return h}
function prayersWire(focus){document.querySelectorAll('.pr-lat').forEach(function(b){b.addEventListener('click',function(){var d=b.closest('.pr-body');var la=$('.pr-la',d),en=$('.pr-en',d);var on=la.hidden;la.hidden=!on;en.hidden=on;b.classList.toggle('on',on);b.textContent=on?'English':'Latin'})});
  if(focus){var el=document.getElementById('pr-'+focus);if(el){el.open=true;setTimeout(function(){el.scrollIntoView({block:'center'})},30)}}}
var LIB_DESK_LOADING=false,LIB_DESK_WAIT=[];
function libraryDeskLoad(cb){if(window.BCLibraryDesk){cb();return}LIB_DESK_WAIT.push(cb);if(LIB_DESK_LOADING)return;LIB_DESK_LOADING=true;var s=document.createElement('script');s.src='/assets/libraries/desk.js?v=20261109';s.onload=function(){LIB_DESK_WAIT.splice(0).forEach(function(f){f()})};s.onerror=function(){LIB_DESK_LOADING=false;LIB_DESK_WAIT=[]};document.head.appendChild(s)}
/* Section-header engravings (PR #95, option A): tools/site_copy.py PAGE_ART, shipped in data/site-copy.js; with_art() is the static twin. */
window.withPageArt=function(k,h){var A=window.SITE_COPY&&window.SITE_COPY.pageArt&&window.SITE_COPY.pageArt[k];return typeof A==='string'?String(h).replace('<div class="page-head">','<div class="page-head has-art'+(A?'':' plain-band')+'">'+A):h};
function section(k,focus){
  var s=SECTIONS[k];var R=D.resources.filter(function(r){return r.section===k});var cats=[];R.forEach(function(r){if(cats.indexOf(r.category)<0)cats.push(r.category)});
  var h=window.withPageArt(k,'<div class="page-head"><div class="eyebrow">'+esc(s.e)+'</div><h1>'+esc(s.t)+'</h1><p class="lede">'+esc(s.d)+'</p></div>');
  if(k==='magisterium')h+='<p class="councils-link"><a href="/councils/">The 21 Ecumenical Councils</a> <span class="small">From Nicaea to Vatican II, in order, with what each one settled.</span></p>';
  if(k==='scripture')h+='<p class="councils-link"><a href="#/library/Scripture%20%26%20Liturgy">Read hosted Scripture and liturgy texts</a> <span class="small">Classic Catholic Scripture editions, commentaries, and liturgical works in our reading room.</span></p><section class="panel"><h2>Hosted Patristic &amp; Classic Commentaries</h2><ul><li><a href="/work/catena-aurea-luke/">Catena Aurea on St. Luke (Part I)</a> by St. Thomas Aquinas</li><li><a href="/work/catena-aurea-john-part-1/">Catena Aurea on St. John (Part I)</a> and <a href="/work/catena-aurea-john-part-2/">Part II</a> by St. Thomas Aquinas</li><li><a href="/work/on-christian-doctrine/">On Christian Doctrine</a> by St. Augustine of Hippo</li><li><a href="/work/jerome-isaiah-prologue/">Commentary on Isaiah, Prologue</a> by St. Jerome (parallel Latin and English)</li><li>The whole Douay-Rheims Bible is hosted here, one book at a time (all 73 are in the reading room under Scripture). Four to begin with: <a href="/work/book-of-wisdom-douay-rheims/">Wisdom</a>, <a href="/work/ecclesiasticus-douay-rheims/">Ecclesiasticus</a>, <a href="/work/book-of-job-douay-rheims/">Job</a>, and <a href="/work/book-of-proverbs-douay-rheims/">Proverbs</a></li><li><a href="/guides/scripture-and-tradition/">Scripture and Tradition in the Church Fathers and Councils</a> (topic hub)</li></ul></section>';
  if(k==='magisterium')h+='<p><a class="btn gold" href="#/library/Magisterium">Read individual Church documents</a></p>';
  if(k==='magisterium')h+='<div class="callout">For the authoritative text of any papal or curial document, <a href="https://www.vatican.va/content/vatican/en.html" target="_blank" rel="noopener">vatican.va</a> is always the primary source; the other links here are convenient mirrors and finding aids.</div>';
  if(k==='prayers')h+='<p class="councils-link"><a href="/prayers-of-the-saints/">Prayers of the saints</a> <span class="small">Prayers by the saints, gathered by the moment you need them, each copied exactly from a named printing.</span></p>';
  if(k==='prayers'){h+=prayersJump()+dailyPanel(R)+prayersBlock();R=R.filter(function(r){return r.category!=='Daily'});cats=cats.filter(function(c){return c!=='Daily'});}
  if(k==='libraries')h+='<div class="callout">This hub is built to complement the <a href="https://isidore.co/calibre" target="_blank" rel="noopener">St. Isidore e-book library</a>. Browse its authors in a readable A–Z on the <a href="#/isidore">Isidore Index</a> page. For forgotten scans, see <a href="#/rare">Rare &amp; Obscure</a>; for new translation efforts, see <a href="#/projects">Projects &amp; Translations</a>.</div>';
  h+='<div class="toolbar"'+(k==='prayers'?' id="pr-res"':'')+'><input type="search" id="rs-q" placeholder="Filter '+esc(s.t)+'…" aria-label="Filter '+esc(s.t)+'"><div class="chips" id="rs-c"><button class="chip on" data-c="">All</button>'+cats.map(function(c){return '<button class="chip" data-c="'+esc(c)+'">'+esc(c)+'</button>'}).join('')+'</div></div><div id="rs-out"></div>'+(k==='references'?(SC.referencesSaintsCredit||''):'')+(k==='magisterium'?(SC.studyPartner||''):'')+((SC.studyAsks&&SC.studyAsks[k])||'')+(R.some(function(r){return r.url===TAN_REFERRAL})?discl():'');
  if(k==='magisterium')h+=(SC.guidesLine||'');  /* the research guides (December 21, 2026) */
  render(h,k);var cur='',q='';
  if(k==='libraries')lazy('library-desk.js','LIBRARY_DESK',function(d){if(!d||!$('#rs-out')||!main.querySelector('h1')||main.querySelector('h1').textContent!==s.t)return;var box=document.createElement('div');box.innerHTML=d.html;$('#rs-q').closest('.toolbar').before(box);$('#rs-out').insertAdjacentHTML('afterend',d.partner);oneDiscl();libraryDeskLoad(function(){if(window.BCLibraryDesk)window.BCLibraryDesk.mount();draw()})},'20261222');
  function draw(){var out='';cats.forEach(function(c){if(cur&&c!==cur)return;var ranked=k==='libraries'&&window.BCLibraryDesk?window.BCLibraryDesk.rank(R,q):R.filter(function(r){return !q||norm(r.name+' '+r.desc+' '+r.tags.join(' ')).indexOf(norm(q))>=0});var L=ranked.filter(function(r){return r.category===c});if(!L.length)return;out+='<div class="cat-title"><h2>'+esc(c)+'</h2></div><div class="grid g-res">'+L.map(function(r){return rcard(r,k)}).join('')+'</div>'});$('#rs-out').innerHTML=out||'<div class="empty">Nothing matches.</div>'}
  draw();$('#rs-q').addEventListener('input',function(e){q=e.target.value;draw()});
  if(k==='prayers'){prayersWire(focus);window.BCSaints.load(function(){var el=$('#hodie-saints');if(el)el.innerHTML=window.BCSaints.todayLine()})}
  $('#rs-c').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;cur=b.dataset.c;document.querySelectorAll('#rs-c .chip').forEach(function(x){x.classList.toggle('on',x===b)});draw()});
}
function isidore(){
  var h='<div class="page-head"><div class="eyebrow">Index Isidorianus</div><h1>The Isidore Index: authors A–Z</h1><p class="lede">Every author in the <a href="https://isidore.co/calibre" target="_blank" rel="noopener">St. Isidore e-book library</a> catalog ('+D.isidoreCount.toLocaleString()+' names). Each name opens that author’s books, with a <a href="#/rights">rights badge</a> on every record.</p><div class="isx-tabs"><a href="#/isidore">Books</a><a class="on" href="#/isidore/folders">Authors A–Z ('+D.isidoreCount.toLocaleString()+')</a></div></div>'+
   '<p class="notice isx-notice">'+ISO_NOTE+' Prefer searching by title or subject? Use the <a href="#/isidore">Isidore Index</a> here.</p>'+
   '<div class="toolbar"><input type="search" id="iso-q" placeholder="Filter '+D.isidoreCount+' authors…" aria-label="Filter authors"></div><div class="letters" id="iso-l"></div><div class="result-meta" id="iso-m"></div><div class="iso-list" id="iso-out"></div>';
  render(h,'isidore');
  var L=D.isidore.slice().sort(function(a,b){return norm(a.n).localeCompare(norm(b.n))});
  function key(n){var c=norm(n).replace(/^[^a-z]+/,'').charAt(0).toUpperCase();return c||'#'}
  function draw(q){var t=norm(q||''),out='',last='',letters=[],n=0;L.forEach(function(i){var nm=isoName(i);if(t&&norm(nm).indexOf(t)<0&&norm(i.n).indexOf(t)<0)return;n++;var k=key(i.n);if(k!==last){out+='<h3 id="L-'+k+'">'+k+'</h3>';letters.push(k);last=k}out+='<a href="'+esc(isoAuthorHref(i))+'">'+(t?hl(nm,q):esc(nm))+'</a>'});
   $('#iso-out').innerHTML=out||'<div class="empty">No authors match.</div>';$('#iso-m').textContent=n+' authors';$('#iso-l').innerHTML=letters.map(function(k){return '<a href="javascript:void 0" data-l="'+k+'">'+k+'</a>'}).join('')}
  draw();$('#iso-q').addEventListener('input',function(e){draw(e.target.value)});
  $('#iso-l').addEventListener('click',function(e){var a=e.target.closest('a');if(!a)return;var el=document.getElementById('L-'+a.dataset.l);if(el)window.scrollTo({top:el.getBoundingClientRect().top+scrollY-140,behavior:'smooth'})});
}
function saintsIdx(cb){if(SAINTS_IN){cb&&cb();return}window.BCSaints.load(function(d){if(d&&!SAINTS_IN){SAINTS_IN=true;IDX=IDX.concat(window.BCSaints.searchRows(norm))}cb&&cb(d)})}
var SAINTS_IN=false,SEARCH_ERRORS={};
function saintHit(q){var r=SAINTS_IN&&window.BCSaints.lookup(q);if(!r)return '';
  if(r.id){var s=window.BCSaints.get(r.id);return '<p class="callout saint-hit"><span class="k">Saint</span> <a href="'+window.BCSaints.href(s)+'"><b>'+esc(s.name)+'</b></a>'+(s.historicity?' · '+esc(window.BCSaints.core.FLAGL[s.historicity.flag]||''):'')+' · <a href="#/saints">Saints &amp; Hagiography</a></p>'}
  return '<p class="callout saint-hit">Several saints are called “'+esc(q)+'”. Did you mean: '+r.collision.map(function(i){var s=window.BCSaints.get(i);return '<a href="'+window.BCSaints.href(s)+'">'+esc(s.name)+'</a>'}).join(', ')+'?</p>'}
function citationResult(query){
  if(/^CCC\s*1324$/i.test(query.trim())) return {href:'https://www.vatican.va/archive/ENG0015/__P3X.HTM',title:'CCC 1324 · The Eucharist in the Church’s life (Vatican)'};
  var match=/^ST\s+(I-II|II-II|III|II|I|Supp)\.?\s*[,]?\s*q\.?\s*(\d+)\s*,?\s*a\.?\s*(\d+)$/i.exec(query.trim());
  if(!match)return null;
  var parts={I:'1','I-II':'1-2','II-II':'2-2',III:'3',SUPP:'supp'};
  var part=parts[match[1].toUpperCase()];
  if(!part)return null;
  var path='/summa/'+part+'/q'+Number(match[2])+'/a'+Number(match[3])+'/';
  return {href:path,title:'Summa Theologiae · '+match[1].toUpperCase()+', question '+Number(match[2])+', article '+Number(match[3])};
}
/* Search cross-links: the first author hit gets a quiet line of the works we host for them; a query with no hits offers the nearest curated title. */
function searchAlso(R){if(searchScope==='isidore')return '';var top=R.filter(function(e){return e.type==='Author'&&/^#\/author\//.test(e.h)})[0];if(!top)return '';
  var id=top.h.replace('#/author/',''),ws=(window.LIBRARY_DATA&&window.LIBRARY_DATA.works||[]).filter(function(w){return w.authorId===id});if(!ws.length)return '';
  return '<p class="notice also-here">Read here by '+esc(top.t)+': '+ws.slice(0,5).map(function(w){return '<a href="#/work/'+esc(w.id)+'">'+esc(w.title)+'</a>'}).join(', ')+(ws.length>5?', and <a href="'+esc(top.h)+'">'+(ws.length-5)+' more</a>':'')+'.</p>'}
function searchSuggest(q){var e=window.BCSearch.suggest(IDX,q);return e?'<p class="notice did-you-mean">Did you mean <a href="#/search/'+encodeURIComponent(e.t)+'?scope='+searchScope+'">'+esc(e.t)+'</a>?</p>':''}
function results(q){
  var requestedHash=location.hash;
  if(!SAINTS_IN&&!SEARCH_ERRORS.saints)saintsIdx(function(d){if(!d)SEARCH_ERRORS.saints=true;if(location.hash===requestedHash)results(q)});
  if(!GD&&!SEARCH_ERRORS.guides){loadGuide(function(err){if(err)SEARCH_ERRORS.guides=true;if(location.hash===requestedHash)results(q)})}
  if(searchScope!=='curated'&&!B&&!SEARCH_ERRORS.books){loadBooks(function(err){if(err)SEARCH_ERRORS.books=true;if(location.hash===requestedHash)results(q)})}
  [['rare.js','RARE_DATA'],['projects.js','PROJECTS_DATA','20261130-vetera-novis'],['isidore-authors.js','HUB_ISIDORE',D.isidoreV]].forEach(function(x){if(!(LZ[x[1]]&&LZ[x[1]].d)&&!SEARCH_ERRORS[x[1]])lazy(x[0],x[1],function(d){if(!d)SEARCH_ERRORS[x[1]]=true;if(location.hash===requestedHash)results(q)},x[2])});
  var R=search(q,1200);var groups={};R.forEach(function(e){(groups[e.type]=groups[e.type]||[]).push(e)});
  var order=['Selected work','Saint','Author','Prayer','Edition guide','Reading list','Work','Substack','Sacred Scripture','Magisterium','Prayers & Devotions','References','Podcasts & Media','Libraries & Institutions','Rare & Obscure','Projects & Translations','Book','Isidore Index author'];
  var h0='<div class="page-head"><div class="eyebrow">Quaerite et invenietis</div><h1>Results for “'+esc(q)+'”</h1><p class="result-meta" role="status">'+R.length+(R.length>=1200?'+':'')+' matches in '+(searchScope==='curated'?'the selected library':searchScope==='isidore'?'the imported Isidore index':'all collections')+(searchScope!=='curated'&&!B&&!SEARCH_ERRORS.books?' (loading books…)':'')+' · <a href="/search-texts/?q='+encodeURIComponent(q)+'">Search inside the texts for “'+esc(q)+'”</a>'+(q.split(/\s+/).length>=4?' · <a href="/quote-finder/?q='+encodeURIComponent(q)+'">Find “'+esc(q)+'” as a quotation</a>':'')+' · <a href="#/isidore/q='+encodeURIComponent(q)+'">Search the Isidore Index for “'+esc(q)+'”</a> · <a href="https://www.vatican.va/content/vatican/en/search.html?q='+encodeURIComponent(q)+'" target="_blank" rel="noopener">Search vatican.va</a></p></div>';
  var citation=searchScope==='isidore'?null:citationResult(q);
  var loading=searchScope!=='curated'&&!B&&!SEARCH_ERRORS.books,nothing=!R.length&&!citation&&!loading&&!Object.keys(SEARCH_ERRORS).length,h=h0;
  /* zero results: one calm sentence, three short buttons, and no promotion for an outside tool */
  if(nothing){var eq=encodeURIComponent(q);
    h='<div class="page-head sr-none"><div class="eyebrow">Nothing found</div><h1>Results for “'+esc(q)+'”</h1><p class="lede" role="status">Nothing in the library matches “'+esc(q)+'”. Check the spelling, or try a shorter form of the name.</p>'+searchSuggest(q)+'<p class="sr-none-ways">'+(searchScope!=='all'?'<a class="btn ghost" href="#/search/'+eq+'?scope=all">Everything</a>':'<a class="btn ghost" href="#/search/'+eq+'?scope=isidore">Isidore Index</a>')+'<a class="btn ghost" href="/search-texts/?q='+eq+'">Inside the texts</a><a class="btn ghost" href="#/authors">Browse authors</a></p></div>'}
  if(!nothing)h+='<p class="callout">Search in: <a href="#/search/'+encodeURIComponent(q)+'?scope=all"'+(searchScope==='all'?' aria-current="true"':'')+'>Everything</a> · <a href="#/search/'+encodeURIComponent(q)+'?scope=curated"'+(searchScope==='curated'?' aria-current="true"':'')+'>Selected library only</a> · <a href="#/search/'+encodeURIComponent(q)+'?scope=isidore"'+(searchScope==='isidore'?' aria-current="true"':'')+'>Isidore Index only</a>. Imported records are unreviewed external listings, not recommendations.</p>'+saintHit(q)+searchAlso(R);
  if(Object.keys(SEARCH_ERRORS).length)h+='<p class="callout" role="status">Some collections could not load. These results are incomplete. Check your connection and reload, or browse the <a href="/search/">plain title and author directory</a>.</p>';
  if(citation)h+='<p id="citation-result"></p>';
  if(!R.length&&!citation&&!nothing)h+=searchSuggest(q)+'<div class="empty">No matches in the collections loaded so far. Try another name or title, switch to Everything, or use an original-source search above.</div>';
  order.forEach(function(g){var L=groups[g];if(!L)return;h+='<section class="sr-group"><div class="cat-title"><h2>'+esc(g==='Author'?'Authors':g==='Saint'?'Saints':g==='Work'?'Works':g==='Isidore Index author'?'Authors in the Isidore Index':g==='Book'?'Books in the isidore.co catalog':g)+' <span class="small">('+L.length+')</span></h2>'+(g==='Book'?'<a class="cat-more" href="#/isidore/'+encodeURIComponent(q)+'">Browse all in the Isidore Index</a>':'')+'</div>'+L.slice(0,g==='Isidore Index author'?40:g==='Book'?30:60).map(function(e){return '<a class="sr-item" href="'+esc(e.h)+'"'+(e.ext?' target="_blank" rel="'+extRel(e.h)+'"':'')+'><small>'+esc(e.type)+(window.BCSearch.imported(e)?' · External catalog · unreviewed':'')+(e.ext?' · '+esc(host(e.h))+'':'')+'</small><br><b>'+hl(e.t,q)+'</b><span>'+hl(e.s.slice(0,220),q)+'</span></a>'}).join('')+'</section>'});
  render(h+(R.length||citation?(SC.contextualCtas&&SC.contextualCtas.search_helper||''):''),'');
  if(citation){
    var slot=document.getElementById('citation-result');
    var showCitation=function(title){var link=document.createElement('a');link.href=citation.href;link.textContent=title;slot.appendChild(link)};
    if(citation.href.startsWith('/summa/')){
      fetch(citation.href).then(function(response){if(!response.ok)throw Error();return response.text()}).then(function(html){
        var doc=new DOMParser().parseFromString(html,'text/html');
        if(!doc.querySelector('article.reading-text'))throw Error();
        showCitation(citation.title+' · '+doc.querySelector('main h1').textContent);
      }).catch(function(){slot.textContent='Article unavailable. Browse the Summa by question.';var link=document.createElement('a');link.href='/summa/';link.textContent=' Open Summa';slot.appendChild(link)});
    }else showCitation(citation.title);
  }
  document.title='Search · Bibliotheca Catholica';$('#q').value=q;
  /* one search event per committed search: after the catalogs this scope needs have loaded (or 8 s), once per visit to this results URL */
  var ready=GD&&SAINTS_IN&&(searchScope==='curated'||B),n=R.length;clearTimeout(srchT);srchT=setTimeout(function(){if(location.hash!==requestedHash||!gaOnce('search',requestedHash))return;
    track('search',{search_term:cleanTerm(q),search_scope:SCOPE_LABEL[searchScope]||'Everything',results_count:n})},ready?300:8000);
}
var srchT=null,SCOPE_LABEL={all:'Everything',curated:'Selected library',isidore:'Isidore Index'};
function notfound(){render('<div class="page-head notfound"><div class="eyebrow">Not on the shelves</div><h1>Page not found</h1><p class="lede">That address is not in the library. It may have moved, or the link may be mistyped.</p></div><p class="notfound-ways">Try the <a href="#/library">reading room</a>, <a href="/search/">search the library</a>, or <a href="#/">return home</a>.</p>','')}
/* ---------- v7: Support the Library ---------- */
var SUPPORT={paypal:'https://www.paypal.com/donate/?hosted_button_id=D48R9YU7SH43A',bmc:'https://buymeacoffee.com/bibliothecacatholica'};
function support(){var shop=AFF.bookshopShop||'';
  var h='<div class="page-head"><div class="eyebrow">Adiuva bibliothecam</div><h1>Support the Library</h1><p class="lede">Bibliotheca Catholica is free for everyone, with no ads and no paywall. Donations cover hosting and the hours of curation behind every author page, edition, and link.</p></div>'+
   '<div class="sup-grid">'+
   '<div class="sup-card"><h2>Donate with PayPal</h2><p>Give once, or set up a monthly gift that keeps the library growing.</p><a class="btn sup-btn sup-pp" data-support="paypal" href="'+SUPPORT.paypal+'" target="_blank" rel="noopener">Donate with PayPal</a><p class="small muted">Choose one-time or monthly on the PayPal page.</p></div>'+
   '<div class="sup-card"><h2>Buy Me a Coffee</h2><p>A small one-time gift, or a monthly membership, through Buy Me a Coffee.</p><a class="btn ghost sup-btn" data-support="bmc" href="'+SUPPORT.bmc+'" target="_blank" rel="noopener">Give on Buy Me a Coffee</a><p class="small muted">Payments are handled on the Buy Me a Coffee page.</p></div>'+
   '</div>'+
   '<h2 class="sup-h">Other ways to help</h2><ul class="sup-list">'+
   (shop?'<li><b>Buy books through our <a data-support="bookshop_shop" href="'+esc(shop)+'" target="_blank" rel="noopener sponsored">Bookshop.org shop</a>.</b> It supports independent bookstores, and the library earns a small commission at no extra cost to you.</li>':'')+
   '<li><b>Write a commentary.</b> We welcome original, human-written commentary on the authors in the library. <a data-support="commentary_email" href="mailto:micahwatson@bibliothecacatholica.com?subject=Commentary">Get in touch</a></li>'+
   '<li><b>Report a broken link or an error.</b> <a data-support="correction_email" href="mailto:micahwatson@bibliothecacatholica.com?subject=Correction">Tell us</a>, and we will fix it.</li>'+
   '<li><b>Get the newsletter.</b> <a href="https://bibliothecacatholica.substack.com/subscribe" target="_blank" rel="noopener">Subscribe on Substack</a> to hear about new texts and features by email.</li>'+
   '<li><b>Share the library</b> with a friend, a parish, or a homeschool group.</li></ul>'+
   (SC.supportTools||'')+
   '<p class="small muted sup-fine">Bibliotheca Catholica is an independent project. Payments are handled by PayPal and Buy Me a Coffee; we never see your card details.</p>'+discl();
  render(h,'support')}
/* Deep-link gaps (2026-11-09): chapter and story pages (/work/<id>/ch|story/<slug>/) and the related authors' pages (/author/<id>/ for
   LIBRARY_DATA.relatedAuthors) are static documents built by tools/build_static.py, as are the Summa pages
   (/summa/, /summa/<part>/, /summa/<part>/q<n>/, /summa/<part>/q<n>/a<m>/, part 1, 1-2, 2-2, 3, or supp for the Supplement).
   On their own static page the pre-rendered text stays as the view; a hash link to one loads the static page. */
function staticOnly(path){path=String(path||'').replace(/\/+$/,'');var m=/^author\/([a-z0-9-]+)$/.exec(path),L=typeof window!=='undefined'&&window.LIBRARY_DATA;if(m)return !!(L&&(L.relatedAuthors||[]).some(function(r){return r.id===m[1]}));if(/^saints\/calendar\/(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/.test(path))return window.BC_BOOT===path&&!location.hash;if(path==='credits')return true;return path==='councils'||path==='councils/subjects'||path==='search-texts'||path==='quote-finder'||path==='quotes'||/^quotes\/[a-z0-9-]+$/.test(path)||/^work\/[a-z0-9-]+\/(ch|story)\/\d\d-[a-z0-9-]+$/.test(path)||/^summa(\/(1|1-2|2-2|3|supp)(\/q[1-9]\d{0,2}(\/a[1-9]\d?)?)?)?$/.test(path)||path==='work/jerome-isaiah-prologue/ignoratio-scripturarum'||/^museum-editions(\/[a-z0-9-]+)?$/.test(path)||path==='prayer-cards'||path==='prayers-of-the-saints'}
function keepStatic(path){path=path.replace(/\/+$/,'');if((!location.hash||pageFragment())&&window.BC_BOOT===path&&main.querySelector('.static-prerender')){setNav(path==='councils'?'councils':/^(prayer-cards|prayers-of-the-saints)$/.test(path)?'prayers':path==='credits'?'credits':/^saints\/calendar\//.test(path)?'prayers':/^author\//.test(path)?'related':'library');return}location.replace('/'+path+'/')}
/* /credits/ is a static page whose entries are in-page anchors (#ed-…, #portrait-…, #wiki-…), not routes: the browser scrolls to them. */
/* A plain fragment (#reading-p-12, a paragraph link) on a static-only page (chapter pages, the Summa, the text search) is an anchor in that page, not a route. */
function pageFragment(){return !!window.BC_BOOT&&!!location.hash&&!/^#\//.test(location.hash)&&staticOnly(window.BC_BOOT)&&!!main.querySelector('.static-prerender')}
function creditsAnchor(){return window.BC_BOOT==='credits'&&!!location.hash&&!/^#\//.test(location.hash)}
function route(){if(creditsAnchor()&&main.querySelector('.static-prerender')){setNav('credits');return}var raw=pageFragment()?window.BC_BOOT:location.hash.replace(/^#\/?/,'');if(!raw&&window.BC_BOOT)raw=window.BC_BOOT;if(raw==='search'&&!location.hash){var lookup=new URLSearchParams(location.search).get('lookup');if(lookup)raw='search/'+encodeURIComponent(lookup.slice(0,300))}var queryAt=raw.indexOf('?');var query=new URLSearchParams(queryAt<0?'':raw.slice(queryAt+1));var path=queryAt<0?raw:raw.slice(0,queryAt);var h;try{h=decodeURIComponent(path)}catch(e){notfound();return}if(staticOnly(h)){keepStatic(h);return}var p=h.split('/');if(p[0]==='search'){searchScope=['curated','isidore','all'].indexOf(query.get('scope'))>=0?query.get('scope'):'all';}
  hideSug();if(p[0]!=='search')gaReset('search');
  if(p[0]==='search'&&!p.slice(1).join('/').trim()&&location.search){try{var sq=(new URLSearchParams(location.search).get('q')||'').trim();if(sq){p=['search',sq];if(qi)qi.value=sq}}catch(e){}}
  switch(p[0]){case 'library':window.BCLibrary.library(render,p[1]);break;case 'work':window.BCLibrary.work(render,p[1]);break;case 'read':window.BCLibrary.read(render,p[1],p[2],p[3],p[4]);break;case 'related':window.BCLibrary.related(render);break;case '':home();break;case 'authors':authors();break;case 'doctors':authors({doctors:true});break;case 'author':hubNeed([hubDetail],function(){author(p[1],p[2]||'')});break;case 'timeline':hubNeed([hubDetail],function(){timeline(p[1],p[2])});break;
   case 'scripture':case 'magisterium':case 'references':case 'media':case 'libraries':section(p[0]);break;case 'prayers':section('prayers',p[1]||'');break;case 'rare':rare(p[1]||'');break;case 'projects':projects();break;case 'isidore':if(p[1]==='folders')hubNeed([hubIsidore],isidore);else if(p[1]==='book')bookDetail(+p[2]);else books(p.slice(1).join('/'));break;case 'books':location.replace('#/isidore'+(p[1]?'/'+p.slice(1).join('/'):''));break;case 'data':openData();break;case 'support':support();break;case 'policy':policy();break;case 'guides':guidePage(p[1]||'');break;case 'disclosure':render(SC.disclosure||'<div class="empty">This page could not be loaded. <a href="/disclosure/">Open the plain version</a>.</div>','disclosure');document.title='Affiliate disclosure · Bibliotheca Catholica';break;case 'about':if(p[1]==='magisterium-ai'){render(SC.whyMagisterium||'<div class="empty">This page could not be loaded. <a href="/about/magisterium-ai/">Open the plain version</a>.</div>','about');document.title='Why we use Magisterium AI · Bibliotheca Catholica';break}render(SC.about||'<div class="empty">This page could not be loaded. <a href="/about/">Open the plain version</a>.</div>','about');break;case 'rights':case 'takedown':case 'licensing':rightsPage(p[0]);break;case 'editions':editions(p[1]||'');break;case 'reading':if(p[1]&&window.BCPlans&&window.BCPlans.has(p[1]))window.BCPlans.view(render,p[1]);else reading(p[1]||'');break;case 'substacks':substacks();break;case 'search':if(p.slice(1).join('/').trim())results(p.slice(1).join('/'));else{render('<div class="page-head"><h1>Search the library</h1><p class="lede">Enter a person, title, or topic in the search box above. You can also browse <a href="/authors/">authors</a>, <a href="/library/">reading editions</a>, or <a href="/saints/">saints</a>.</p></div>','');document.title='Search and browse · Bibliotheca Catholica'}break;case 'saints':window.BCSaints.view(render,p.slice(1));break;case 'rites':if(window.BCRites)window.BCRites.view(render,p.slice(1));else notfound();break;default:notfound()}
  if(p[0]==='search'&&typeof searchOpen==='function'){var sq2=p.slice(1).join('/').trim();if(!sq2&&location.search){try{sq2=(new URLSearchParams(location.search).get('q')||'').trim()}catch(e){sq2=''}}if(sq2){if(TB&&SB){TB.classList.add('search-open');SB.setAttribute('aria-expanded','true');SB.setAttribute('aria-label','Close search');if(NS)NS.setAttribute('aria-expanded','true')}}else searchOpen(true)}}
window.addEventListener('hashchange',route);
/* v17: header, footer, and home links are real paths (/authors/, /work/x/) so crawlers follow them to the static pages.
   On the home document they become hash routes without a reload; on static pages they load the static page. */
var APP_ONE=['library','related','authors','doctors','timeline','scripture','magisterium','references','media','libraries','prayers','rare','projects','isidore','data','support','editions','reading','substacks','policy','saints','rites','rights','takedown','licensing','about','disclosure'];
function appPath(u){if(u.origin!==location.origin||u.hash||u.search)return null;var p=u.pathname.replace(/^\/+|\/+$/g,'');if(!p)return '';var s=p.split('/');
  if(s.length===1&&APP_ONE.indexOf(s[0])>=0)return p;if(s.length===2&&/^(author|work|editions|reading|saints|rites|guides)$/.test(s[0])&&/^[a-z0-9_-]+$/.test(s[1]))return p;if(s.length===2&&s[0]==='about'&&s[1]==='magisterium-ai')return p;return null}
document.addEventListener('click',function(e){if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;var a=e.target.closest&&e.target.closest('a[href]');if(!a||a.target||a.hasAttribute('download')||location.pathname!=='/')return;
  var u;try{u=new URL(a.getAttribute('href'),location.href)}catch(x){return}var p=appPath(u);if(p===null)return;e.preventDefault();if(location.hash.replace(/^#\/?/,'')===p)route();else location.hash='#/'+p});
/* ---------- Google Analytics page views: the config in <head> has send_page_view:false, so app.js sends exactly one page_view
   for the first load (index.html, static entry pages, and the /#/ page that 404.html redirects to) and one per later hash route ---------- */
var gaT=null,gaLast=null,gaLanded=false;
/* v18: dedupe on the raw URL, but report the normalized route (BCAnalytics.pagePath): never a search term or Index filter,
   and one path per view whether it was served from / or a static page. Since 2026-11-09 that route is a real path
   (/author/x/, the page's canonical path), not /#/author/x, because GA4 ignores the fragment when it sets Page path. Free-text titles are replaced the same way.
   A hash is part of the raw URL only when it starts with '#/' (a route). Plain anchors do not change the raw URL, so they
   do not send another page_view on hashchange (2026-11-21). */
function gaPageView(){clearTimeout(gaT);gaT=setTimeout(function(){var hash=/^#\//.test(location.hash)?location.hash:'',raw=location.pathname+hash;if(raw===gaLast)return;gaLast=raw;
  var A=window.BCAnalytics;if(!A)return;var path=A.pagePath(hash,window.BC_BOOT),title=A.pageTitle(path,document.title);
  /* only the landing view keeps the four utm_ campaign tags (BCAnalytics.utmQuery), from location.search or, for links that
     put them after the '#', from the hash (landingSearch uses the original location.hash, including a rare utm_ tag on a
     plain anchor); later views send the bare route. After the landing view the tags are removed from the hash (stripHashUtm)
     and gaLast follows, so the same view is not sent twice (2026-11-09). Plain anchors are left out of `hash` and `raw`, so
     a hashchange from /policy/ to /policy/#privacy does not send another page_view. */
  var landing=!gaLanded,loc=A.pageLocation(path,landing?A.landingSearch(location.search,location.hash):'');gaLanded=true;
  track('page_view',{page_title:title,page_location:loc,page_path:path});
  if(landing&&A.stripHashUtm&&A.stripHashUtm())gaLast=location.pathname+location.hash},400)}
window.addEventListener('hashchange',gaPageView);
/* ---------- per-route meta (description, canonical, Open Graph, Twitter) ---------- */
var SITE='https://bibliothecacatholica.com/',DEF_DESC=(document.querySelector('meta[name=description]')||{}).content||'';
var STATIC_SECTIONS=['councils','library','related','authors','doctors','timeline','scripture','magisterium','references','media','libraries','prayers','rare','projects','isidore','data','support','editions','reading','substacks','policy','saints','rites','rights','takedown','licensing','about','disclosure'];
function canonicalFor(){var raw=(location.hash.replace(/^#\/?/,'')||window.BC_BOOT||'').split('?')[0],p=raw.split('/').filter(Boolean);
  if(!p.length)return SITE;if(p[0]==='search')return SITE+'search/';if(p.length===1&&STATIC_SECTIONS.indexOf(p[0])>=0)return SITE+p[0]+'/';
  if(p.length===2&&/^(author|work)$/.test(p[0])&&/^[a-z0-9-]+$/.test(p[1]))return SITE+p[0]+'/'+p[1]+'/';
  if(/^summa(\/(1|1-2|2-2|3|supp)(\/q[1-9]\d{0,2}(\/a[1-9]\d?)?)?)?$/.test(p.join('/')))return SITE+p.join('/')+'/';
  if(p.length===4&&p[0]==='work'&&/^[a-z0-9-]+$/.test(p[1])&&/^(ch|story)$/.test(p[2])&&/^\d\d-[a-z0-9-]+$/.test(p[3]))return SITE+p.join('/')+'/';
  if(p.length===3&&p[0]==='work'&&p[1]==='jerome-isaiah-prologue'&&p[2]==='ignoratio-scripturarum')return SITE+p.join('/')+'/';
  if(p.length===2&&p[0]==='editions'&&/^[a-z0-9_-]+$/.test(p[1]))return SITE+'editions/'+p[1]+'/';
  if(p.length===2&&p[0]==='reading'&&/^[a-z0-9-]+$/.test(p[1]))return SITE+'reading/'+p[1]+'/';
  if(p.length===2&&p[0]==='rites'&&/^[a-z0-9-]+$/.test(p[1]))return SITE+'rites/'+p[1]+'/';
  if(p.length===2&&p[0]==='guides'&&/^[a-z0-9-]+$/.test(p[1]))return SITE+'guides/'+p[1]+'/';
  if(p.length===2&&p[0]==='about'&&p[1]==='magisterium-ai')return SITE+'about/magisterium-ai/';
  if(p.length===3&&p[0]==='saints'&&p[1]==='calendar'&&window.BC_BOOT===p.join('/'))return SITE+p.join('/')+'/';
  if(p.length===2&&p[0]==='saints'&&/^[a-z0-9-]+$/.test(p[1])){var sp=window.BCSaints.get(p[1]);if(p[1]==='books'||p[1]==='about'||sp&&sp.tier>1)return SITE+'saints/'+p[1]+'/'}
  return SITE+'#/'+raw}
/* robotsFor(hash, boot, search, flagged): noindex only for result states. The empty search entry page (/search/, #/search)
   and the Isidore Index base page stay index,follow (both are in sitemap.xml); a real query (#/search/<term>, /search/?lookup=),
   an Isidore Index filter or query (#/isidore/q=..., #/isidore/author=..., #/isidore/<text>), and a flagged book page are noindex,follow. */
function robotsFor(hash,boot,search,flagged){var N='noindex,follow',raw=String(hash||'').replace(/^#\/?/,''),hashed=!!raw;if(!raw)raw=String(boot||'');if(flagged)return N;var p=raw.split('?')[0].split('/');var rest=p.slice(1).join('/').trim();if(p[0]==='search'){if(rest)return N;if(!hashed){try{if(String(new URLSearchParams(search||'').get('lookup')||'').trim())return N}catch(e){}}return 'index,follow'}if((p[0]==='isidore'||p[0]==='books')&&rest&&p[1]!=='book'&&p[1]!=='folders')return N;return 'index,follow'}
function setMeta(sel,attr,val){var m=document.head.querySelector(sel);if(!m){m=document.createElement(sel.indexOf('link')===0?'link':'meta');var k=sel.match(/\[(\w+)=["']?([^"'\]]+)/);m.setAttribute(k[1],k[2]);document.head.appendChild(m)}m.setAttribute(attr,val)}
/* bootDesc(hash, boot, staticDesc): a pre-rendered page opened at its own path (no #/ route) keeps the description its HTML carries, built from data in tools/build_static.py; scraping the rendered text glued the author name to the summary on work pages and picked up a footnote on saint pages. trimTail(text, linkText): a sentence that ends in a link ("... other way to read them. Choose a reading path") loses the link text. */
function bootDesc(hash,boot,staticDesc){return boot&&!/^#\//.test(hash||'')&&String(staticDesc||'').length>=40?staticDesc:''}
function trimTail(x,l){if(l&&x.length>l.length&&x.slice(-l.length)===l&&/[.!?]["\u201d\u2019)]*\s$/.test(x.slice(0,-l.length)))return x.slice(0,-l.length).trim();return x}
function updateMeta(){var t=document.title,raw=(location.hash.replace(/^#\/?/,'')||window.BC_BOOT||'').split('?')[0].split('/'),d='';
  var focus=raw[0]==='editions'&&raw[1]?main.querySelector('#ed-'+CSS.escape(raw[1])+' .ed-why'):null;if(focus)d=t.replace(/ · .*$/,'')+': '+focus.textContent.trim();
  if(!d)d=bootDesc(location.hash,window.BC_BOOT,DEF_DESC);
  if(!d)[].slice.call(main.querySelectorAll('.page-head .lede, .page-head p:not(.small), .detail-main p, main p')).some(function(el){var x=el.textContent.replace(/\s+/g,' ').trim(),as=el.querySelectorAll('a');x=trimTail(x,as.length?as[as.length-1].textContent.replace(/\s+/g,' ').trim():'');if(x)d+=(d?' ':'')+x;return d.length>=60});
  if(!raw[0]&&SC.homeDesc)d=SC.homeDesc;if(d.length<40)d=DEF_DESC;if(d.length>200)d=d.slice(0,197).replace(/\s+\S*$/,'')+'…';var u=canonicalFor();
  var bk=raw[0]==='isidore'&&raw[1]==='book'&&efOf(raw[2]);setMeta('meta[name=robots]','content',robotsFor(location.hash,window.BC_BOOT,location.search,bk));
  setMeta('meta[name=description]','content',d);setMeta('link[rel=canonical]','href',u);setMeta('meta[property="og:title"]','content',t);setMeta('meta[property="og:description"]','content',d);setMeta('meta[property="og:url"]','content',u);setMeta('meta[name="twitter:title"]','content',t);setMeta('meta[name="twitter:description"]','content',d)}
var metaT=null;function queueMeta(){clearTimeout(metaT);metaT=setTimeout(updateMeta,30)}
new MutationObserver(queueMeta).observe(document.querySelector('title'),{childList:true,characterData:true,subtree:true});window.addEventListener('hashchange',queueMeta);

/* ---------- header search with suggestions ---------- */
var qi=$('#q'),sg=$('#suggest'),act=-1;
function hideSug(){sg.hidden=true;act=-1;qi.setAttribute('aria-expanded','false');qi.removeAttribute('aria-activedescendant')}
function showSug(){var q=qi.value.trim();if(q.length<2){hideSug();return}if(!SAINTS_IN)saintsIdx(function(){if(document.activeElement===qi)showSug()});if(searchScope!=='curated'&&!B)loadBooks(function(e){if(!e&&document.activeElement===qi)showSug()});if(!GD)loadGuide(function(e){if(!e&&document.activeElement===qi)showSug()});if(!(LZ.HUB_ISIDORE&&LZ.HUB_ISIDORE.d))hubIsidore(function(ok){if(ok&&document.activeElement===qi)showSug()});var R=search(q,60);var by={},order=[];R.forEach(function(e){if(!by[e.type]){by[e.type]=[];order.push(e.type)}if(by[e.type].length<(e.type==='Author'?6:e.type==='Book'?5:3))by[e.type].push(e)});
  var sh=SAINTS_IN&&window.BCSaints.lookup(q),pin=sh&&sh.id&&window.BCSaints.get(sh.id);if(pin){var pe=IDX.find(function(e){return e.type==='Saint'&&e.t===pin.name});if(pe){if(!by.Saint){by.Saint=[];order.push('Saint')}by.Saint=[pe].concat(by.Saint.filter(function(e){return e!==pe})).slice(0,3)}}
  var rk=function(t){return t==='Selected work'?0:t==='Saint'&&pin?0:(t==='Book'||t==='Isidore Index author')?2:1};order.sort(function(x,y){return rk(x)-rk(y)});var html='';order.slice(0,7).forEach(function(t){html+='<div class="sg-h">'+esc(t)+'</div>'+by[t].map(function(e){return '<a role="option" href="'+esc(e.h)+'"'+(e.ext?' target="_blank" rel="'+extRel(e.h)+'"':'')+'><span>'+hl(e.t,q)+(e.ext?'':'')+'</span><small>'+esc(e.s)+'</small></a>'}).join('')});
  html+='<a class="sg-all" href="'+searchHref(q)+'">See all results for “'+esc(q)+'”</a>';sg.innerHTML=html;sg.querySelectorAll('a').forEach(function(a,i){a.id='search-option-'+i;a.setAttribute('role','option');a.setAttribute('aria-selected','false')});sg.hidden=false;act=-1;qi.setAttribute('aria-expanded','true');qi.removeAttribute('aria-activedescendant')}
$('#site-search').addEventListener('submit',function(e){e.preventDefault();var q=qi.value.trim();if(q)location.hash=searchHref(q);hideSug()});
qi.addEventListener('input',showSug);qi.addEventListener('focus',showSug);
qi.addEventListener('keydown',function(e){var items=sg.querySelectorAll('a');
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(!items.length)return;act=(act+(e.key==='ArrowDown'?1:-1)+items.length)%items.length;items.forEach(function(x,i){x.classList.toggle('active',i===act);x.setAttribute('aria-selected',String(i===act))});qi.setAttribute('aria-activedescendant',items[act].id);items[act].scrollIntoView({block:'nearest'})}
  else if(e.key==='Enter'){e.preventDefault();if(act>=0&&items[act]){items[act].click()}else if(qi.value.trim()){location.hash=searchHref(qi.value.trim())}hideSug();qi.blur()}
  else if(e.key==='Escape'){hideSug();qi.blur()}});
document.addEventListener('click',function(e){if(!e.target.closest('.searchwrap'))hideSug();});
sg.addEventListener('click',function(e){if(e.target.closest('a'))setTimeout(hideSug,0)});
/* Design part 2 fix: below about 600 px the header search sits behind a search button, so the header is one row.
   The form, its Everything default, and the "/" shortcut are unchanged; "/" opens the form first when it is collapsed. */
var TB=$('.topbar'),SB=$('#searchBtn');
var NS=$('.nav-search');
function searchOpen(open){if(!TB||!SB)return;TB.classList.toggle('search-open',open);SB.setAttribute('aria-expanded',String(open));SB.setAttribute('aria-label',open?'Close search':'Search');if(NS)NS.setAttribute('aria-expanded',String(open));if(open)qi.focus()}
function searchCollapsed(){var f=$('#site-search');return !!f&&getComputedStyle(f).display==='none'}
if(SB)SB.addEventListener('click',function(){searchOpen(!TB.classList.contains('search-open'))});
/* Dec 9, 2026: the Search item in the masthead opens the same form; without scripts it follows its link to /search/ */
if(NS)NS.addEventListener('click',function(e){e.preventDefault();var m=$('#mainnav');if(m.classList.contains('open')){m.classList.remove('open');$('#menuBtn').setAttribute('aria-expanded','false');$('#menuBtn').setAttribute('aria-label','Open menu')}searchOpen(!TB.classList.contains('search-open'))});
qi.addEventListener('keydown',function(e){if(e.key==='Escape'&&TB.classList.contains('search-open')&&!qi.value){searchOpen(false);var back=NS&&NS.offsetParent?NS:SB;back.focus()}});
/* a touch screen has no "/" key: drop the keyboard hint from the search field's placeholder there */
try{if(qi&&window.matchMedia&&matchMedia('(hover:none),(pointer:coarse)').matches)qi.placeholder=qi.placeholder.replace(/\s*\(\s*\/\s*\)\s*$/,'')}catch(e){}
document.addEventListener('keydown',function(e){if(e.key==='/'&&!/input|textarea|select/i.test(document.activeElement.tagName)){e.preventDefault();if(searchCollapsed())searchOpen(true);else qi.focus()}});
$('#themeBtn').addEventListener('click',function(){var t=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=t;try{localStorage.setItem('hub-theme',t)}catch(e){}track('theme_toggle',{theme:t})});
$('#menuBtn').addEventListener('click',function(){var open=$('#mainnav').classList.toggle('open');this.setAttribute('aria-expanded',String(open));this.setAttribute('aria-label',open?'Close menu':'Open menu')});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&$('#mainnav').classList.contains('open')){$('#mainnav').classList.remove('open');$('#menuBtn').setAttribute('aria-expanded','false');$('#menuBtn').setAttribute('aria-label','Open menu');$('#menuBtn').focus()}});
/* P1 (2026-11-29): Escape closes a section list opened by hover or focus (WCAG 1.4.13) and keeps focus on its group link;
   the list can open again once focus or the pointer leaves the group */
document.addEventListener('keydown',function(e){if(e.key!=='Escape'||$('#mainnav').classList.contains('open'))return;var g=e.target.closest&&e.target.closest('.nav-g');if(!g)return;g.classList.add('nav-shut');var l=g.querySelector('.nav-gl');if(l&&l!==e.target)l.focus()});
document.addEventListener('focusout',function(e){var g=e.target.closest&&e.target.closest('.nav-g');if(g&&!g.contains(e.relatedTarget))g.classList.remove('nav-shut')});
Array.prototype.forEach.call(document.querySelectorAll('.nav-g'),function(g){g.addEventListener('mouseleave',function(){g.classList.remove('nav-shut')})});
/* Dec 10, 2026: choosing a link in a section list closes the list at once (it reopens on the next hover or focus) */
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.nav-sub a'),g=a&&a.closest('.nav-g');if(g)g.classList.add('nav-shut')});
/* Dec 9, 2026: on touch tablets (wide, no hover) a list cannot open by hover, so the first tap on a group opens it and a second tap follows the link */
document.addEventListener('click',function(e){var wide=window.matchMedia&&matchMedia('(min-width:721px) and (hover:none)').matches;var l=e.target.closest&&e.target.closest('.nav-gl');
  Array.prototype.forEach.call(document.querySelectorAll('.nav-g.nav-open'),function(g){if(!l||g!==l.parentNode)g.classList.remove('nav-open')});
  if(!wide||!l||!l.parentNode.querySelector('.nav-sub'))return;var g=l.parentNode;if(!g.classList.contains('nav-open')){e.preventDefault();g.classList.add('nav-open')}});
route();gaPageView();if(window.BCBoot)window.BCBoot.ready();
/* Offline reading (sw.js): pages and books already opened stay readable without a connection. Production and local preview only. */
if('serviceWorker' in navigator&&(window.BC_PROD||/^(localhost|127\.0\.0\.1)$/.test(location.hostname)))window.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})});
})();

/* Prayer cards (tools/prayer_cards.py): "Print this card" prints one card, "Print all cards" prints the page. */
document.addEventListener('click',function(e){var pb=e.target.closest&&e.target.closest('[data-print-prayer]');if(pb){var pt=document.getElementById(pb.getAttribute('data-print-prayer'));if(pt){pt.setAttribute('data-sp-on','1');document.body.classList.add('sp-one');var pd=pt.querySelectorAll('details');pd.forEach(function(d){d.setAttribute('open','')});var pdone=function(){pt.removeAttribute('data-sp-on');document.body.classList.remove('sp-one');window.removeEventListener('afterprint',pdone)};window.addEventListener('afterprint',pdone);window.print()}return}var b=e.target.closest&&e.target.closest('[data-print-card]');if(!b)return;var id=b.getAttribute('data-print-card'),t=id!=='all'&&document.getElementById(id);if(t){t.setAttribute('data-pc-on','1');document.body.classList.add('pc-one')}
  var done=function(){document.body.classList.remove('pc-one');if(t)t.removeAttribute('data-pc-on');window.removeEventListener('afterprint',done)};window.addEventListener('afterprint',done);window.print()});
