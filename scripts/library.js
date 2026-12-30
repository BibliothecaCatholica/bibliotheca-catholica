(function(){
'use strict';
var C=window.LIBRARY_DATA,main=document.getElementById('main');
/* GA4 events only through window.BCAnalytics (scripts/analytics.js): guarded and wrapped, never notes, quotes, or other free text */
// The label of an unreviewed translation of ours (docs/PROJECT-RULES.md, rule 13); the same words as LABEL in tools/translation_checks.py.
var TR_LABEL='Translation: Bibliotheca Catholica, machine-assisted draft, not human-reviewed. Check against the original.';
// The credit mark's one quiet sentence in the colophon (December 2026; the same words as reuse_sentence() in tools/edition_credit.py).
var REUSE_OURS='If you share or host this edition, or even one chapter, please keep this credit with it.',REUSE_PG='If you share or host it, or one chapter, please keep these credits with it.',CC_BY='This translation is licensed CC BY 4.0: please credit Bibliotheca Catholica, link to this edition, and say if you changed it.';
var SUMMA_PARTS={'pg-17611-r2':['1','First Part (Prima Pars)'],'pg-17897-r2':['1-2','First Part of the Second Part (Prima Secundae)'],'pg-18755-r2':['2-2','Second Part of the Second Part (Secunda Secundae)'],'pg-19950-r2':['3','Third Part (Tertia Pars)'],'ia-summa-supplement':['supp','Supplement to the Third Part']};
function cleanCredit(s){return String(s||'').replace(/(?: and corrected){2,}/g,' and corrected')}
function editionLabel(e){if(!e)return '';var l=String(e.label||'').replace(/(?:, corrected){2,}/g,', corrected'),sp=SUMMA_PARTS[e.id];return sp&&l.indexOf(sp[1])<0?sp[1]+', '+l:l}
function origLang(e){var id=e.translation&&e.translation.of,l='';if(id)C.works.forEach(function(w){w.editions.forEach(function(x){if(x.id===id)l=x.language||''})});return l}
function creditReuse(e){if(!e.editionCredit)return '';if(e.translation){var l=origLang(e);return CC_BY+(l?' The '+l+' original is in the public domain in the United States.':'')}return /^Bibliotheca Catholica edition, prepared from Project Gutenberg #\d+/.test(e.editionCredit)?REUSE_PG:REUSE_OURS}
function creditedTxt(e){return e.editionCredit&&e.text?'/downloads/credited/'+e.id+'.txt':e.text}
function track(n,p){try{if(window.BCAnalytics)window.BCAnalytics.track(n,p)}catch(err){}}
function gaOnce(sc,k){try{return window.BCAnalytics?window.BCAnalytics.once(sc,k):false}catch(err){return false}}
function gaReset(sc){try{if(window.BCAnalytics)window.BCAnalytics.reset(sc)}catch(err){}}
function extLink(url,label,wid){return '<a target="_blank" rel="noopener" data-open-text="'+esc(wid)+'" href="'+esc(url)+'">'+esc(label)+'</a>'}
function textUrl(e){return C.textArchive&&C.textArchive.enabled?C.textArchive.baseUrl+encodeURIComponent(e.text.split('/').pop()):e.text}
function fetchReadingText(e){
 var primary=textUrl(e),controller=new AbortController(),timer=setTimeout(function(){controller.abort()},8000);
 /* The archive host answers a file it lacks with its HTML index page and status 200, so only a text/plain answer counts as the text */
 return fetch(primary,{signal:controller.signal}).then(function(r){var ct=r.headers&&r.headers.get?String(r.headers.get('content-type')||''):'';if(!r.ok||(primary!==e.text&&!/^text\/plain\b/i.test(ct)))throw Error('Text unavailable');return r.text()}).catch(function(err){if(primary===e.text)throw err;return fetch(e.text).then(function(r){if(!r.ok)throw Error('Text unavailable');return r.text()})}).finally(function(){clearTimeout(timer)});
}
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function link(url,label){return '<a target="_blank" rel="noopener" href="'+esc(url)+'">'+esc(label)+'</a>'}
function norm(v){return String(v||'').replace(/\b([a-z])\.\s*([a-z])\./gi,'$1$2').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function sampleLinks(w){return (w.readingLinks||[]).map(function(item){return '<a class="reading-action" target="_blank" rel="noopener" href="'+esc(item.url)+'">'+esc(item.label)+'</a>'}).join('')}
function libraryLinks(title,author){return '';var query=encodeURIComponent(title+' '+(author||''));return '<div class="reading-actions library-finders"><a href="https://search.worldcat.org/search?q='+query+'" target="_blank" rel="noopener">Find in a library · WorldCat</a><a href="https://openlibrary.org/search?q='+query+'" target="_blank" rel="noopener">Check editions &amp; borrowing · Open Library</a></div>'}
// Design part 2 (Step 7): works as rows (title, author and date, one-line description, text actions); no format chips
// or "New" badges in rows: formats are shown on the work page.
// Edition covers (design C; tools/covers.py): one for every hosted edition.
/* Dec 10, 2026: a cover shows once it has loaded and disappears if it fails, so a row never carries an empty box */
var COVER_RE=/(^| )(wrow|list|ra)-cover( |$)/;
function sweepCovers(){Array.prototype.forEach.call(document.querySelectorAll('img.wrow-cover,img.list-cover,img.ra-cover'),function(t){if(t.complete)t.classList.add(t.naturalWidth?'ld':'gone')})}
if(document.addEventListener){
  document.addEventListener('load',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&COVER_RE.test(t.className))t.classList.add('ld')},true);
  document.addEventListener('error',function(e){var t=e.target;if(t&&t.tagName==='IMG'&&COVER_RE.test(t.className))t.classList.add('gone')},true);
  document.addEventListener('DOMContentLoaded',sweepCovers);if(window.addEventListener)window.addEventListener('load',sweepCovers)}
function coverImg(e,cls,wd){return e&&e.text?'<img class="'+cls+'" src="/assets/covers/'+esc(e.id)+'.webp" width="'+wd+'" height="'+Math.round(wd*1.5)+'" loading="lazy" decoding="async" alt="" aria-hidden="true">':''}
function wrow(w){var local=w.editions.find(function(e){return e.text}),external=w.editions.find(function(e){return e.access==='full-text'});
 return '<li class="wrow has-cover">'+(local?'<a class="wrow-cv" href="#/read/'+w.id+'/'+local.id+'" tabindex="-1" aria-hidden="true">'+coverImg(local,'wrow-cover',72)+'</a>':'<span class="wrow-cv wrow-nocover" aria-hidden="true"></span>')+'<div class="wrow-main"><a class="wrow-t" href="/work/'+w.id+'/">'+esc(w.title)+'</a><span class="wrow-by">'+esc(w.author)+(w.date?' · '+esc(w.date):'')+'</span><span class="wrow-d">'+esc(firstSentence(w.description))+'</span></div><p class="wrow-acts">'+(local?'<a href="#/read/'+w.id+'/'+local.id+'">Read here</a>':external?extLink(external.source,'Read at source',w.id):'')+(local||external?'':'<a href="/work/'+w.id+'/">Find a copy</a>')+'</p></li>'}
/* Reading room (owner-approved December 30, 2026): shelves of covers with only the title and author. */
function cgrid(works,cls){return works.length?'<ul class="cg-grid'+(cls?' '+cls:'')+'">'+works.map(function(w){var e=w.editions.find(function(x){return x.text&&!x.retired})||w.editions.find(function(x){return x.text});return '<li class="cg-item"><a href="/work/'+w.id+'/">'+(e?coverImg(e,'cg-cover',168).replace(' loading="lazy"',' loading="lazy"'):'<span class="cg-cover cg-none"></span>')+'<span class="cg-t">'+esc(w.title)+'</span><span class="cg-by">'+esc(w.author)+'</span></a></li>'}).join('')+'</ul>':''}
function cards(works){return works.length?'<ul class="rows wrows">'+works.map(wrow).join('')+'</ul>':''}
// P2 (2026-11-29): subjects with one to four works are shown on a broader shelf. Display only: each record keeps its
// category (work pages, open data); an old #/library/<category> link opens the shelf that now holds it.
var SHELF_OF={'Fiction':'Literature','Essays':'Literature','Monastic life':'Spiritual life','Theology':'Philosophy & Theology','Philosophy':'Philosophy & Theology','Education':'Philosophy & Theology','Scripture':'Scripture & Liturgy','Liturgy':'Scripture & Liturgy'};
function shelfOf(w){return SHELF_OF[w.category]||w.category}
// Unfiltered, each shelf shows four works and a link that opens that subject; any filter shows every match.
function shelves(works,brief){var cats=[];works.forEach(function(w){if(cats.indexOf(shelfOf(w))<0)cats.push(shelfOf(w))});
 if(brief){var i=cats.indexOf('Scripture & Liturgy');if(i>=0){cats.splice(i,1);cats.push('Scripture & Liturgy')}}
 return cats.map(function(c){var L=works.filter(function(w){return shelfOf(w)===c}),more=brief&&L.length>6;return '<section class="shelf"><h2>'+esc(c)+' <span class="shelf-n">'+L.length+'</span></h2>'+cgrid(more?L.slice(0,6):L)+(more?'<p class="see-all"><a href="#/library/'+encodeURIComponent(c)+'">See all '+L.length+' in '+esc(c)+'</a></p>':'')+'</section>'}).join('')}

var RO=window.READING_OPTIONS||{options:{}};
function formats(w){var list=[];if(w.editions.some(function(e){return e.text}))list.push('Online');if(w.editions.some(function(e){return e.access==='full-text'}))list.push('Source');if((w.readingLinks||[]).length)list.push('Sample');(RO.options[w.id]||[]).forEach(function(o){if(!list.includes(o.format))list.push(o.format)});return list}
function formatLinks(w){var local=w.editions.find(function(e){return e.text}),external=w.editions.find(function(e){return e.access==='full-text'}),option=(RO.options[w.id]||[]).find(function(o){return o.format==='EPUB'});return '<span class="reading-actions">'+(local?'<a class="reading-action" href="#/read/'+w.id+'/'+local.id+'">Read here</a>':external?extLink(external.source,'Read at source',w.id):sampleLinks(w))+(option?'<a class="reading-action" href="'+esc(option.url)+'" target="_blank" rel="noopener">'+(option.access==='source-page'?'View EPUB options':'Download EPUB')+' · '+esc(option.provider)+'</a>':'')+'<a href="/work/'+w.id+'/">'+esc(w.title)+' · all reading options</a></span>'}
function sourceShelf(){return '<section class="source-shelf"><h2>More places to read</h2><ul class="rows">'+[['Project Gutenberg','https://www.gutenberg.org/','EPUB and online classics'],['Standard Ebooks','https://standardebooks.org/','carefully produced ebooks'],['CCEL','https://ccel.org/index/format','Christian texts, EPUB and PDF'],['Internet Archive','https://archive.org/','scans and available downloads']].map(function(x){return '<li><a href="'+x[1]+'" target="_blank" rel="noopener">'+x[0]+'</a> <span class="muted">'+x[2]+'</span></li>'}).join('')+'<li><a href="#/libraries">All digital libraries</a> <span class="muted">sources, archives, and collections</span></li></ul></section>'}
var LV=window.LIBRIVOX||{work:{},edition:{}};
// Our own recordings (data/audio.js, tools/build_audio.py) come first; a work that has one no longer shows LibriVox.
var AU=window.BC_AUDIO||{work:{}};
function audioFor(id){var own=AU.work[id]||[];return own.length?own:(LV.work[id]||[])}
// Recently added: works carry `added` (YYYY-MM-DD) in data/library.json; cards show "New" for 90 days.
function isNew(w){if(!w.added)return false;var t=Date.parse(w.added+'T00:00:00Z');return !isNaN(t)&&(Date.now()-t)<90*864e5}
function fmtDate(d){var t=new Date(d+'T12:00:00Z');return isNaN(t)?d:t.toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric',timeZone:'UTC'})}
function recentList(){return C.works.map(function(w,i){return {w:w,i:i}}).filter(function(x){return x.w.added}).sort(function(a,b){return a.w.added<b.w.added?1:a.w.added>b.w.added?-1:a.i-b.i}).map(function(x){return x.w}).slice(0,24)}
// P2 (2026-11-29): on the reading room, additions by one author on one day share a row (a six-title Chesterton batch is
// one row, not six), so the six rows show six different additions; the See all page still lists every title.
function recentGroups(R){var G=[];R.forEach(function(w){var k=w.added+'|'+(w.authorId||w.author),g=G.length&&G[G.length-1].k===k?G[G.length-1]:null;if(g)g.works.push(w);else G.push({k:k,works:[w]})});return G}
// A non-English original with our English translation reads "English title (Original title)". The translation names its
// original in translation.of and its English title at the start of sourceTitle. A title already in English stays alone.
function raPair(w){var t=w.editions.find(function(x){return x.text&&x.translation&&x.language==='English'}),m=t&&/^(.+?), English translation by /.exec(t.sourceTitle||'');if(!m)return null;var words=function(s){return s.toLowerCase().split(/[^a-z\u00c0-\u024f]+/).filter(Boolean)},en=words(m[1]);return words(w.title).every(function(x){return en.indexOf(x)>=0})?null:{title:m[1],id:t.id,of:t.translation.of}}
function raLink(w){var e=w.editions.find(function(x){return x.text}),p=raPair(w);if(p)return '<a href="#/read/'+w.id+'/'+p.id+'">'+esc(p.title)+'</a> (<a href="#/read/'+w.id+'/'+p.of+'">'+esc(w.title)+'</a>)';return '<a href="'+(e?'#/read/'+w.id+'/'+e.id:'#/work/'+w.id)+'">'+esc(w.title)+'</a>'}
function recentlyAdded(all){var R=recentList();if(!R.length)return '';var G=all?R.map(function(w){return {works:[w]}}):recentGroups(R).slice(0,6);
 if(!all)return '<section class="recent-added" aria-labelledby="recent-h"><h2 id="recent-h">New this week</h2>'+cgrid(G.map(function(g){return g.works[0]}),'cg-new')+(R.length>6?'<p class="see-all"><a href="#/library/recent">See all '+R.length+' recent additions</a></p>':'')+'</section>';
 return '<section class="recent-added" aria-labelledby="recent-h"><h2 id="recent-h">Recently added</h2><ul class="rows ra-rows'+(all?' ra-all':' ra-shelf')+'">'+G.map(function(g){var w=g.works[0],L=g.works;
   var titles=L.length===1?raLink(w):raLink(w)+' and <a href="#/library/recent">'+(L.length-1)+' more</a>';
   var e=w.editions.find(function(x){return x.text});
   return '<li class="ra-item'+(e?' has-cover':'')+'">'+(e?'<a class="ra-cv" href="#/read/'+w.id+'/'+e.id+'" tabindex="-1" aria-hidden="true">'+coverImg(e,'ra-cover',132)+'</a>':'')+'<span class="ra-body"><span class="ra-t">'+titles+'</span> <span class="muted">'+esc(w.author)+' · added '+esc(fmtDate(w.added))+'</span></span></li>'}).join('')+'</ul>'+(all?'<p><a href="#/library">The whole reading room</a> · <a href="/feed.xml">Follow new books in a feed reader</a></p>':(R.length>6?'<p class="see-all"><a href="#/library/recent">See all '+R.length+' recent additions</a></p>':''))+'</section>'}
// Listen dock: a LibriVox player fixed to the reader that persists across sections of one work.
// Chapter lists come from data/librivox/<recording id>.json (tools/fetch_librivox.py).
var DOCK={work:null,el:null,data:{},here:null,along:null};
if(typeof document!=='undefined'&&document.addEventListener)document.addEventListener('click',function(ev){var a=ev.target&&ev.target.closest&&ev.target.closest('a.listen-here');if(!a)return;var k='bc-listen:'+a.getAttribute('data-work');try{var o=JSON.parse(localStorage.getItem(k)||'{}')||{};o.open=true;localStorage.setItem(k,JSON.stringify(o))}catch(err){}});
function fmtTime(s){s=Math.max(0,Math.round(s||0));var h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return (h?h+':'+(m<10?'0':''):'')+m+':'+(x<10?'0':'')+x}
function closeDock(){if(DOCK.el){var a=DOCK.el.querySelector('audio');if(a)a.pause();DOCK.el.remove()}DOCK.el=null;DOCK.work=null;DOCK.along=null;document.body.classList.remove('has-listen-dock')}
function listenDock(w){var recs=audioFor(w.id);if(!recs.length){closeDock();return}
 if(DOCK.work===w.id&&DOCK.el&&document.body.contains(DOCK.el))return;closeDock();DOCK.work=w.id;
 var key='bc-listen:'+w.id,st={};try{st=JSON.parse(localStorage.getItem(key)||'{}')||{}}catch(err){}
 var playable=recs.filter(function(r){return r.tracks}),el=document.createElement('aside');el.className='listen-dock'+(st.open?' open':'');el.setAttribute('aria-label','Listen to this work');
 el.innerHTML='<button type="button" class="ld-toggle" aria-expanded="'+(st.open?'true':'false')+'" aria-controls="ld-panel"><span>Listen</span></button><div class="ld-panel" id="ld-panel"'+(st.open?'':' hidden')+'><div class="ld-top"><b>Listen while you read</b><button type="button" class="ld-close" aria-label="Hide the player">×</button></div>'+(playable.length?'<label>Recording <select class="ld-rec">'+playable.map(function(r){return '<option value="'+esc(r.id)+'">'+esc(r.title)+(r.time?' · '+esc(r.time):'')+'</option>'}).join('')+'</select></label><label>Chapter <select class="ld-sec"><option>Loading…</option></select></label><audio class="ld-audio" controls preload="none"></audio><div class="ld-ctl"><button type="button" class="ld-back" aria-label="Back 15 seconds">Back 15 s</button><button type="button" class="ld-fwd" aria-label="Forward 30 seconds">Forward 30 s</button><label class="ld-speed-l">Speed <select class="ld-speed"><option value="0.85">Slower</option><option value="1" selected>Normal</option><option value="1.15">A little faster</option><option value="1.3">Faster</option><option value="1.5">Fastest</option></select></label></div><div class="ld-nav"><button type="button" class="ld-prev">Previous</button><span class="ld-read small" aria-live="polite"></span><button type="button" class="ld-next">Next</button></div><p class="small ld-along" hidden><button type="button" class="ld-here">Play the chapter I am reading</button><a class="ld-text">Read this chapter</a></p>':'')+'<p class="small ld-note">'+((playable[0]||recs[0]).own?'Made by Bibliotheca Catholica with a synthetic voice, not a person, and it follows this exact text. Voice: <span class="ld-voice"></span>.':'Free public-domain audio from <a class="ld-lv" target="_blank" rel="noopener" href="'+esc((playable[0]||recs[0]).url)+'">LibriVox</a>, read by volunteers and streamed from the Internet Archive. A recording may follow a different translation or edition than this text.')+(playable.length?'':' '+recs.map(function(r){return '<a target="_blank" rel="noopener" href="'+esc(r.url)+'">'+esc(r.title)+'</a>'}).join(' · '))+'</p></div>';
 document.body.appendChild(el);document.body.classList.add('has-listen-dock');DOCK.el=el;
 function save(){try{localStorage.setItem(key,JSON.stringify(st))}catch(err){}}
 var panel=el.querySelector('.ld-panel'),tog=el.querySelector('.ld-toggle'),loaded=false;
 function setOpen(o){st.open=o;panel.hidden=!o;el.classList.toggle('open',o);tog.setAttribute('aria-expanded',o?'true':'false');save();if(o){load();if(gaOnce('listen_open',w.id))track('listen_open',{work_id:w.id,listen_source:'dock'})}}
 tog.onclick=function(){setOpen(!st.open)};el.querySelector('.ld-close').onclick=function(){setOpen(false);tog.focus()};
 var rec=el.querySelector('.ld-rec'),sec=el.querySelector('.ld-sec'),au=el.querySelector('.ld-audio'),cur=null;
 function load(){if(loaded||!rec)return;loaded=true;useRec(rec.value,String(st.rec)===rec.value)}
 if(!playable.length)return;
 if(st.rec&&playable.some(function(r){return String(r.id)===String(st.rec)}))rec.value=String(st.rec);
 function keepPlace(){if(!cur||st.sec==null||!au.currentTime)return;st.t=au.currentTime;st.p=st.p||{};if(au.currentTime>5&&!au.ended)st.p[st.sec]=Math.floor(au.currentTime);else delete st.p[st.sec];save()}
 function along(){var box=el.querySelector('.ld-along');if(!box||!cur)return;var T=window.TEXT_PAGES&&window.TEXT_PAGES[w.id],ok=/^bc-/.test(String(cur.id))&&T&&T.i.length===cur.sections.length,i=Number(sec.value)||0,here=el.querySelector('.ld-here'),tx=el.querySelector('.ld-text');box.hidden=!ok;if(!ok)return;
  here.hidden=DOCK.here==null||DOCK.here===i;tx.href='#/read/'+w.id+'/'+T.edition+'/'+Math.floor(T.i[i][3]/35)+'/'+T.i[i][3]}
 DOCK.along=along;
 function pick(i,play,at){if(!cur)return;if(String(st.rec)===String(cur.id))keepPlace();else st.p={};i=Math.max(0,Math.min(cur.sections.length-1,i));var x=cur.sections[i];if(at==null)at=(st.p&&st.p[i])||0;sec.value=String(i);st.rec=cur.id;st.sec=i;st.t=at||0;st.title=(x.n?x.n+'. ':'')+x.t;save();au.src=x.mp3;au.preload='metadata';au.defaultPlaybackRate=au.playbackRate=speed();along();media(x);
  el.querySelector('.ld-read').textContent=/^bc-/.test(String(cur.id))?(at>5?'Continuing from '+fmtTime(at):''):[x.r?'Read by '+x.r:'',x.s?fmtTime(x.s):'',at>5?'from '+fmtTime(at):''].filter(Boolean).join(' · ');el.querySelector('.ld-prev').disabled=i===0;el.querySelector('.ld-next').disabled=i===cur.sections.length-1;
  if(at)au.addEventListener('loadedmetadata',function f(){au.removeEventListener('loadedmetadata',f);try{au.currentTime=at}catch(err){}});if(play)au.play().catch(function(){})}
 function useRec(id,keep){var done=function(d){cur=d;var lv=el.querySelector('.ld-lv');if(lv)lv.href=d.url;var vo=el.querySelector('.ld-voice');if(vo)vo.textContent=(d.sections[0]&&d.sections[0].r)||'synthetic';sec.innerHTML=d.sections.map(function(x,i){return '<option value="'+i+'">'+esc((x.n?x.n+'. ':'')+x.t+(x.s?' · '+fmtTime(x.s):''))+'</option>'}).join('');pick(keep&&st.sec!=null?Number(st.sec):0,false,keep?Number(st.t)||0:null)};
  if(DOCK.data[id]){done(DOCK.data[id]);return}fetch((/^bc-/.test(id)?'data/audio/':'data/librivox/')+encodeURIComponent(id)+'.json').then(function(r){if(!r.ok)throw Error('audio list');return r.json()}).then(function(d){DOCK.data[id]=d;if(DOCK.el===el)done(d)}).catch(function(){sec.innerHTML='<option>Chapter list unavailable</option>'})}
 rec.onchange=function(){useRec(rec.value,false)};sec.onchange=function(){pick(Number(sec.value),true)};
 el.querySelector('.ld-prev').onclick=function(){pick(Number(sec.value)-1,true)};el.querySelector('.ld-next').onclick=function(){pick(Number(sec.value)+1,true)};
 var last=0;au.ontimeupdate=function(){if(Date.now()-last>4000){last=Date.now();keepPlace()}};au.addEventListener('pause',keepPlace);window.addEventListener('pagehide',function(){if(DOCK.el===el)keepPlace()});
 function speed(){var v=1;try{v=Number(localStorage.getItem('bc-listen-speed'))||1}catch(err){}return v>=.5&&v<=2?v:1}
 var sp=el.querySelector('.ld-speed');if(Array.from(sp.options).some(function(o){return Number(o.value)===speed()}))sp.value=String(speed());sp.onchange=function(){try{localStorage.setItem('bc-listen-speed',sp.value)}catch(err){}au.defaultPlaybackRate=au.playbackRate=Number(sp.value)};
 function skip(d){try{au.currentTime=Math.max(0,Math.min(au.duration||1e9,au.currentTime+d))}catch(err){}}
 el.querySelector('.ld-back').onclick=function(){skip(-15)};el.querySelector('.ld-fwd').onclick=function(){skip(30)};
 el.querySelector('.ld-here').onclick=function(){if(DOCK.here!=null)pick(DOCK.here,true)};
 function media(x){var M=navigator.mediaSession;if(!M||!window.MediaMetadata)return;try{M.metadata=new MediaMetadata({title:(x.n?x.n+'. ':'')+x.t,artist:x.r||w.author,album:w.title});
  M.setActionHandler('previoustrack',function(){pick(Number(sec.value)-1,true)});M.setActionHandler('nexttrack',function(){pick(Number(sec.value)+1,true)});M.setActionHandler('seekbackward',function(){skip(-15)});M.setActionHandler('seekforward',function(){skip(30)})}catch(err){}}
 au.onended=function(){if(st.p)delete st.p[st.sec];if(cur&&Number(sec.value)<cur.sections.length-1)pick(Number(sec.value)+1,true)};
 /* analytics: the chapter is captured at play time, because onended above advances the chapter select before 'ended' listeners run */
 gaReset('listen');var gaPlaying=null;function lp(){return {work_id:w.id,section_index:Number(sec.value)||0,recording_id:cur?String(cur.id):''}}
 au.addEventListener('play',function(){var x=lp();gaPlaying=x;if(gaOnce('listen',x.recording_id+'/'+x.section_index))track('listen_play',x)});
 au.addEventListener('ended',function(){if(gaPlaying)track('listen_complete',gaPlaying);gaPlaying=null});
 if(st.open)load();
}
if(window.addEventListener)window.addEventListener('hashchange',function(){if(DOCK.work&&location.hash.indexOf('#/read/'+DOCK.work+'/')!==0)closeDock();if(location.hash.indexOf('#/read/')!==0){gaReset('open_text');gaReset('reader_section')}});
function listen(list,compact){if(!list||!list.length)return '';
 return '<p class="listen'+(compact?' compact':'')+'"><span class="listen-lbl">Listen free on LibriVox:</span> '+list.map(function(r){return '<a class="listen-btn" target="_blank" rel="noopener" href="'+esc(r.url)+'" title="'+esc(r.title)+(r.time?' · '+esc(r.time):'')+'">'+esc(list.length>1||compact?r.title:'Listen')+(r.lang&&r.lang!=='English'?' ('+esc(r.lang)+')':'')+'</a>'}).join(' · ')+'</p>'}
function authorWorks(id){var works=C.works.filter(function(w){return w.authorId===id});return works.length?'<h2>Selected works &amp; reading editions</h2>'+cards(works):''}
// The same words as library_counts() in tools/build_static.py; hosted = editions with a text, not retired (tools/hosted_counts.py)
/* Guided shelves (owner, December 30, 2026): our strongest reading lists, hosted books only, in reading order (data/library.json "guided"). */
/* Daily reading plans (they keep their own addresses and the Pray menu): one quiet line, only while a plan is in season or begins within 30 days (December 30, 2026) */
var DAILY_PLANS=[{id:'advent-2026',title:'Advent with the Fathers',start:'2026-11-29',end:'2026-12-24',dates:'Nov 29 to Dec 24'}];
function dailyPlansLine(){var d=new Date(),t=d.toISOString().slice(0,10),soon=new Date(d.getTime()+30*864e5).toISOString().slice(0,10);var L=DAILY_PLANS.filter(function(p){return t<=p.end&&p.start<=soon});return L.length?'<p class="rr-plans">Daily readings: '+L.map(function(p){return '<a href="/reading/'+p.id+'/">'+esc(p.title)+'</a>, '+p.dates}).join(' · ')+'</p>':''}
function guidedShelves(){var by={};C.works.forEach(function(w){by[w.id]=w});var today=new Date().toISOString().slice(0,10);return (C.guided||[]).filter(function(g){return !g.ranges||g.ranges.some(function(r){return today>=r[0]&&today<=r[1]})}).sort(function(a,b){return (b.ranges?1:0)-(a.ranges?1:0)}).map(function(g){var L=g.workIds.map(function(id){return by[id]}).filter(Boolean);return L.length?'<section class="shelf guided"><h2>'+esc(g.title)+' <span class="shelf-n">'+L.length+'</span></h2>'+cgrid(L)+'</section>':''}).join('')}
function hostedWorks(){return C.works.filter(function(w){return w.editions.some(function(e){return e.text&&!e.retired})})}
function libraryCounts(){var h=0;C.works.forEach(function(w){w.editions.forEach(function(e){if(e.text&&!e.retired)h++})});return C.works.length+' works in the catalog, with '+h+' editions to read on this site.'}
var LF={q:'',topic:'',format:'',sort:'curated',readable:false};
/* Shareable filter state (December 22, 2026): q, topic, format, hosted, and sort live in the query string (history.replaceState, so
   no history entries) and are restored on load, on /library/ and on /?...#/library. Analytics never sees them: page_path and
   page_location are built from the route, and only utm_ tags are read from the query (docs/ANALYTICS.md). */
var LQ=['q','topic','format','hosted','sort'];
function lfFromUrl(search){var o={},p;try{p=new URLSearchParams(search||'')}catch(e){return o}
 if(p.has('q'))o.q=String(p.get('q')).slice(0,200);if(p.has('topic'))o.topic=String(p.get('topic'));if(p.has('format'))o.format=String(p.get('format'));
 if(p.get('hosted')==='1')o.readable=true;if(p.has('sort'))o.sort=String(p.get('sort'));return o}
function lfToSearch(st,search){var p;try{p=new URLSearchParams(search||'')}catch(e){return ''}
 LQ.forEach(function(k){p.delete(k)});
 if(st.q&&st.q.trim())p.set('q',st.q);if(st.topic)p.set('topic',st.topic);if(st.format)p.set('format',st.format);if(st.readable)p.set('hosted','1');if(st.sort&&st.sort!=='curated')p.set('sort',st.sort);
 var out=p.toString();return out?'?'+out:''}
function lfWrite(st){try{var next=lfToSearch(st,location.search);if(next!==location.search&&window.history&&history.replaceState)history.replaceState(history.state,'',location.pathname+next+location.hash)}catch(e){}}
function lfClear(){try{if(location.hash.indexOf('#/library')===0)return;var next=lfToSearch({},location.search);if(next!==location.search&&history.replaceState)history.replaceState(history.state,'',location.pathname+next+location.hash)}catch(e){}}
if(window.addEventListener)window.addEventListener('hashchange',lfClear);
function library(render,topic){try{topic=decodeURIComponent(topic||'')}catch(err){}
 var topics=Array.from(new Set(C.works.map(shelfOf))).sort();if(SHELF_OF[topic])topic=SHELF_OF[topic];
 if(topic==='recent'){render('<a class="backlink" href="#/library">The reading room</a><div class="page-head"><h1>Recently added</h1></div>'+recentlyAdded(true),'library');document.title='Recently added · Bibliotheca Catholica';return}
 render(String((window.withPageArt||function(k,h){return h})('library','<div class="page-head"><h1>The reading room</h1><p class="lede">'+hostedWorks().length+' books, free to read.</p></div>')).replace(/<p class="art-credit[^>]*>[\s\S]*?<\/p>/,'')/* painting credits live on the credits page (owner, December 30, 2026) */+(window.BCReader?window.BCReader.continueRow():'')+'<div class="lib-cat rr-room" id="library-cat"><form id="library-facets" class="lib-facets" role="search" aria-label="Filter the shelves"><label class="lf-l" for="library-query">Find a work</label><input id="library-query" type="search" placeholder="Find a book or author" aria-label="Find a book or author">'
  +'<fieldset id="library-topic" class="lf-set rr-chips"><legend class="sr-only">Subject</legend>'+[''].concat(topics).map(function(t){return '<label class="lf-c"><input type="radio" name="library-topic" value="'+esc(t)+'"'+(t?'':' checked')+'> <span>'+(t?esc(t):'All')+'</span></label>'}).join('')+'</fieldset>'
  +'<div class="rr-more-opts"><label class="lf-l" for="library-format">Format</label><select id="library-format"><option value="">Any format</option><option value="Online">Read here</option><option value="EPUB">EPUB</option><option value="PDF">PDF</option></select>'
  +'<label class="lf-l" for="library-sort">Sort</label><select id="library-sort"><option value="curated">Curated</option><option value="title">Title A to Z</option><option value="author">Author A to Z</option></select></div>'
  +'<button type="button" id="library-clear" class="btn ghost lf-clear" hidden>Clear filters</button>'
  +'<label class="lf-c lf-h" hidden><input id="library-readable" type="checkbox" checked> <span>Hosted here only</span></label></form>'
  +'<div class="lib-res"><div id="library-recent">'+recentlyAdded()+'</div><div id="library-guided">'+guidedShelves()+dailyPlansLine()+'</div><p id="library-count" class="lf-count" role="status"></p><div id="library-results"></div></div></div>','library');
 var q=document.getElementById('library-query'),ts=document.getElementById('library-topic'),r=document.getElementById('library-readable'),f=document.getElementById('library-format'),s=document.getElementById('library-sort');
 // Design refresh (owner's pick, November 17, 2026: faceted catalogue): Subject is a radio set with counts; t mirrors a select's value
 var t={get value(){var c=ts.querySelector('input:checked');return c?c.value:''},set value(v){Array.prototype.forEach.call(ts.querySelectorAll('input'),function(i){i.checked=i.value===(v||'')})},addEventListener:function(n,fn){ts.addEventListener(n,fn)}};
 document.querySelector('.lib-facets').addEventListener('submit',function(e){e.preventDefault()});
 if(topics.includes(topic))LF.topic=topic;
 var fromUrl=lfFromUrl(location.search);if(fromUrl.q!=null)LF.q=fromUrl.q;if(fromUrl.topic!=null&&(topics.includes(fromUrl.topic)||fromUrl.topic===''))LF.topic=fromUrl.topic;
 if(fromUrl.format!=null&&Array.prototype.some.call(f.options,function(o){return o.value===fromUrl.format}))LF.format=fromUrl.format;
 LF.readable=true;if(fromUrl.sort!=null&&Array.prototype.some.call(s.options,function(o){return o.value===fromUrl.sort}))LF.sort=fromUrl.sort;
 q.value=LF.q;t.value=LF.topic;f.value=LF.format;s.value=LF.sort||'curated';r.checked=LF.readable;
 function draw(){LF={q:q.value,topic:t.value,format:f.value,sort:s.value,readable:r.checked};lfWrite(LF);var clr=document.getElementById('library-clear');if(clr)clr.hidden=!(q.value.trim()||t.value||f.value||(s.value&&s.value!=='curated'));var query=norm(q.value).trim(),works=C.works.filter(function(w){return (!f.value||formats(w).includes(f.value))&&(!t.value||shelfOf(w)===t.value)&&w.editions.some(function(e){return e.text&&!e.retired})&&query.split(/\s+/).every(function(token){return norm(w.title+' '+w.author+' '+w.category+' '+shelfOf(w)+' '+w.description).includes(token)})});if(s.value==='title')works=works.slice().sort(function(a,b){return a.title.localeCompare(b.title)});else if(s.value==='author')works=works.slice().sort(function(a,b){return a.author.localeCompare(b.author)||a.title.localeCompare(b.title)});var brief=s.value==='curated'&&!q.value.trim()&&!t.value&&!f.value;document.getElementById('library-results').innerHTML=(s.value==='curated'?shelves(works,brief):cgrid(works))||'<p>No works match these filters.</p>';var rc=document.getElementById('library-recent');if(rc)rc.hidden=!brief;var gd=document.getElementById('library-guided');if(gd)gd.hidden=!brief;document.getElementById('library-count').textContent=works.length+(works.length===1?' book':' books')}
 [q,t,r,f,s].forEach(function(el){el.addEventListener('input',draw)});var clr0=document.getElementById('library-clear');if(clr0)clr0.onclick=function(){q.value='';t.value='';f.value='';s.value='curated';draw();q.focus()};draw();
 s.addEventListener('change',function(){draw();track('filter_use',{filter_name:'Sort',filter_value:s.value||'curated',filter_scope:'library'})});
 t.addEventListener('change',function(){track('filter_use',{filter_name:'Subject',filter_value:t.value||'All',filter_scope:'library'})});
 f.addEventListener('change',function(){track('filter_use',{filter_name:'Format',filter_value:f.value||'Any',filter_scope:'library'})});
 r.addEventListener('change',function(){track('filter_use',{filter_name:'Read on this site',filter_value:r.checked?'on':'off',filter_scope:'library'})});
}
/* Deep-link gaps (2026-11-09): chapter and story pages, data/text-pages.js from tools/build_text_pages.py; real paths to the static pages */
// A contents line is the part's number, then its title, unless the title already says the number. Mirror: toc_label() in tools/build_static.py.
function partsList(w){function tocLabel(num,title){var n=String(num).trim().toLowerCase(),t=String(title).trim().toLowerCase(),numeral=/^([0-9]+|[ivxlc]+)$/.test(n),q=n.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');if(t===n||(numeral&&new RegExp('^[a-z]+ '+q+'$').test(t))||(!numeral&&new RegExp('(^|[^a-z0-9])'+q+'($|[^a-z0-9])').test(t)))return title;return num+'. '+title};var T=window.TEXT_PAGES&&window.TEXT_PAGES[w.id];if(!T)return '';var g=T.g||{},ol='<ol class="text-parts'+(T.k==='ch'?' tp-own':'')+'">';return '<h2>'+esc(T.n)+'</h2>'+T.i.map(function(x,k){var h=g[x[0]]?(k?'</ol>':'')+'<h3>'+esc(g[x[0]])+'</h3>'+ol:(k?'':ol);return h+'<li><a href="/work/'+w.id+'/'+T.k+'/'+x[0]+'/">'+esc(T.k==='ch'?tocLabel(x[1],x[2]):x[2])+'</a></li>'}).join('')+'</ol>'}
/* Deep-link gaps (2026-11-09): writers outside the Catholic communion with their own static author page (LIBRARY_DATA.relatedAuthors) */
function relatedAuthor(w){return (C.relatedAuthors||[]).find(function(r){return r.workIds.indexOf(w.id)>=0})}
function raBadge(r){return '<span class="ef-badge tradition-badge" title="'+esc(r.evidence)+'">'+esc(r.badge+' · '+r.tradition)+'</span>'}
function relatedBy(w){var r=relatedAuthor(w);return r?'<a href="/author/'+r.id+'/">'+esc(w.author)+'</a> '+raBadge(r):esc(w.author)}
function relatedNote(w){var r=relatedAuthor(w);if(!r||!r.note||(r.noteWorks||[]).indexOf(w.id)<0)return '';var also=(r.readAlso||[]).map(function(id){var v=C.works.find(function(x){return x.id===id});return v?'<a href="/work/'+v.id+'/">'+esc(v.title)+'</a>'+(/^Anonymous/.test(v.author)?'':' by '+esc(v.author)):''}).filter(Boolean);return '<div class="ef-box"><div class="ef-h">Context note</div><p>'+esc(r.note)+'</p>'+(also.length?'<p>Read also: '+(also.length>2?also.slice(0,-1).join(', ')+', and '+also[also.length-1]:also.join(' and '))+'.</p>':'')+'<p class="small">Listing is not endorsement. See the <a href="/policy/">Fidelity &amp; Editorial Policy</a>.</p></div>'}
function seriesList(w){return (C.series||[]).filter(function(S){return S.items.some(function(i){return i.workId===w.id})}).map(function(S){return '<h2>'+esc(S.title)+'</h2><ol class="series-list">'+S.items.map(function(i){var v=i.workId&&C.works.find(function(x){return x.id===i.workId}),T=v&&window.TEXT_PAGES&&window.TEXT_PAGES[v.id],t=esc(i.title)+' ('+i.year+')';if(v&&v.id===w.id)t='<b>'+t+'</b>, this book';else if(v)t='<a href="/work/'+v.id+'/">'+esc(i.title)+'</a> ('+i.year+')';if(T)t+=': read here, '+T.i.length+' '+esc(T.n.toLowerCase())+' on their own pages';else if(v&&v.editions.some(function(e){return e.text}))t+=': read here';if(i.note)t+='. '+esc(i.note);if(i.contents)t+=' Stories: '+esc(i.contents.slice(0,-1).join(', ')+', and '+i.contents[i.contents.length-1])+'.';if(!v){var q=encodeURIComponent(i.title+' '+w.author);t+=' <a href="https://search.worldcat.org/search?q='+q+'" target="_blank" rel="noopener">WorldCat</a> · <a href="https://openlibrary.org/search?q='+q+'" target="_blank" rel="noopener">Open Library</a>'}return '<li>'+t+'</li>'}).join('')+'</ol>'}).join('')}
/* Affiliate preview (2026-11-09): "Buy in print" (renamed in the 2026-11-12 design pass) (Bookshop.org links for edition-guide picks with a verified ISBN,
   "Browse TAN Books", and the disclosure), the same HTML as the static page (data/print-editions.js from tools/build_print_editions.py).
   It comes after every free reading option; plain links, no analytics attributes. */
function printEditions(w){var P=window.PRINT_EDITIONS,x=P&&P.works&&P.works[w.id];return x?x.html:''}
/* Catalog names come as "Long, George, 1800-1879" or "St. John, Christopher (Christopher Marie), -1960": show "George Long", "Christopher St. John". */
function personName(n){n=String(n||'').split(/, (?=[0-9-])/)[0].replace(/\s*\([^)]*\)/g,'').replace(/,\s*-?\d+\??\s*-?\s*\d*\??\s*$/,'').trim();var m=/^([^,]+),\s*([^,]+)$/.exec(n);return m?m[2].trim()+' '+m[1].trim():n}
function editionReadLabel(edition){
 var names=(edition.contributors||[]).filter(function(c){return /translator/i.test(c.role)}).map(function(c){return personName(c.name)});
 return names.length ? 'Read translation by '+names.join(' and ') : 'Read here';
}
function firstSentence(t){t=String(t||'');var re=/([.!?])[”"’)]?\s+(?=[A-Z“"(])/g,m;while((m=re.exec(t))){var before=t.slice(0,m.index),word=(/(\S+)$/.exec(before)||['',''])[1].replace(/^[(\[“"]+/,'');if(m[1]==='.'&&(/^(St|Sts|Bl|Ven|Fr|Dr|Mr|Mrs|Msgr|Card|Abp|Bp|Rev|Vol|vol|ch|cf|ca|c|e\.g|i\.e|Jr|Sr|Ss|No|pp|p)$/.test(word)||/^[A-Z]$/.test(word)||/\.[A-Z]$/.test(word)))continue;return t.slice(0,re.lastIndex).trim()}return t}
// Design pass (owner-approved 2026-11-12, docs/DESIGN.md): one summary line per edition (edition, source, rights);
// the full note, checked date, and rights evidence sit behind "Source and rights details" on the same page.
// A recorded page check, in one plain line (mirror: page_check_text() in tools/build_static.py). Only where a real check is on record.
function pageCheckLine(e){var c=e&&e.pageCheck;if(!c||!c.words)return '';var pct=(Math.round((1-c.slips/c.words)*10000)/100).toFixed(2);return 'Page check: '+c.pages+' pages read in full against the scan, '+c.slips+(c.slips===1?' slip':' slips')+' in '+c.words.toLocaleString('en-US')+' words ('+pct+'% right). Not a full proofread.'}
function editionRow(w,e,primary){
 var who=(e.contributors||[]).map(function(c){return esc(c.role)+': '+esc(/translator/i.test(c.role)?personName(c.name):c.name)}).join(' · '),sp=w.id==='summa-theologiae'&&!e.retired?SUMMA_PARTS[e.id]:null;
 var acts=[];
 if(e.text){if(!primary&&!e.retired)acts.push('<a href="#/read/'+w.id+'/'+e.id+'">'+esc(editionReadLabel(e))+'</a>');if(sp)acts.push('<a href="/summa/'+sp[0]+'/">Questions &amp; articles</a>');acts.push('<a href="#/read/'+w.id+'/'+e.id+'/find">Search this book</a>');}
 else{}
 return '<li class="ed-row"><p class="ed-sum"><b>'+esc(editionLabel(e))+'</b> · '+esc(e.language||'English')+(who?' · '+who:'')+(window.BCRights?window.BCRights.badge(window.BCRights.edition(e)):'')+'</p>'+(pageCheckLine(e)?'<p class="ed-check small">'+esc(pageCheckLine(e))+'</p>':'')+(e.retired?'<p class="small muted">'+esc(e.retired.reason)+'</p>':'')+'<p class="ed-acts">'+acts.join(' · ')+'</p><details class="ed-details"><summary>Source and rights details</summary>'+(e.note?'<p>'+esc(e.note)+'</p>':'')+'<p>'+esc(e.rights)+' · Source checked '+esc(e.checked)+'</p></details></li>';
}
/* One quiet line: Bookshop.org and TAN only, with the affiliate note (owner, December 30, 2026). */
function bookBuyLine(html){if(!html)return '';var L=[];String(html).replace(/<a class="buy-b[^>]*href="([^"]+)"[^>]*>([^<]*)<\/a>/g,function(m,h,t){L.push('<a href="'+h+'" target="_blank" rel="noopener sponsored">'+t.replace(/^Browse /,'')+'</a>')});return L.length?'<p class="bk-buy">Buy in print: '+L.join(' · ')+'<span class="bk-disc">Affiliate links: we may earn a commission. <a href="/disclosure/">Details</a></span></p>':''}
function way(label,body,id){return body?'<li class="way"'+(id?' id="'+id+'"':'')+'><h3>'+label+'</h3><div class="way-body">'+body+'</div></li>':''}
function workAbout(w){
 var h='';
 if(w.about&&w.about.length)h+='<section class="work-about"><h2>About this work</h2>'+w.about.map(function(p){return '<p>'+esc(p)+'</p>'}).join('')+'</section>';
 if(w.excerpt&&w.excerpt.text){
  var paras=String(w.excerpt.text).trim().split(/\n\s*\n/);
  var body=paras.filter(Boolean).map(function(p){return '<p>'+(w.excerpt.verse?esc(p).replace(/\n/g,'<br>\n'):esc(p.replace(/\s+/g,' ').trim()))+'</p>'}).join('');
  h+='<section class="work-excerpt"><h2>From the text</h2><blockquote'+(w.excerpt.lang?' lang="'+esc(w.excerpt.lang)+'"':'')+'>'+body+'</blockquote>'+(w.excerpt.note?'<p class="small excerpt-credit">'+esc(w.excerpt.note)+'</p>':'')+'</section>';
 }
 if(w.contents&&w.contents.length)h+='<section class="work-contents"><h2>Contents</h2><ul'+(w.contents.some(function(c){return OWN_NUM.test(c)})?' class="own-numbers"':'')+'>'+w.contents.map(function(c){return '<li>'+esc(c)+'</li>'}).join('')+'</ul></section>';
 return h;
}
function work(render,id){var w=C.works.find(function(x){return x.id===id});if(!w){render('<h1>Work not found</h1><a href="#/library">Browse the library</a>','library');return}
 var full=w.editions.filter(function(e){return e.access==='full-text'&&!e.retired}),retired=w.editions.filter(function(e){return e.retired}),refs=w.editions.filter(function(e){return e.access==='reference'});
 var hosted=full.find(function(e){return e.text}),ext=!hosted&&full[0];
 var cta=hosted?'<a class="btn" href="#/read/'+w.id+'/'+hosted.id+'">Read here</a>'+(editionReadLabel(hosted)!=='Read here'?' <span class="small muted">'+esc(editionReadLabel(hosted).replace(/^Read translation by/,'Translated by'))+'</span>':''):'';
 if(w.status==='not-yet-available')cta='<p class="small">Not yet available online.</p>';
 var recs=audioFor(w.id);
 // Reading actions (owner-approved design, December 6, 2026): short labels; the full LibriVox title stays in the tooltip.
 var listenRow=recs.length?'<p>'+recs.map(function(r,i){if(r.own&&hosted){var ls={};try{ls=JSON.parse(localStorage.getItem('bc-listen:'+w.id)||'{}')||{}}catch(err){}var on=String(ls.rec)===String(r.id)&&ls.title&&(ls.sec>0||ls.t>5);return '<a class="listen-here" data-work="'+esc(w.id)+'" href="#/read/'+w.id+'/'+hosted.id+'" title="'+esc(r.title+' · '+r.time)+'">'+(on?'Continue listening · '+esc(ls.title)+(ls.t>5?' at '+fmtTime(ls.t):''):'Listen here · '+esc(r.title.replace(/^Read by /,'read by ')))+'</a>'}return '<a target="_blank" rel="noopener" href="'+esc(r.url)+'" title="'+esc(r.title)+(r.time?' · '+esc(r.time):'')+'">'+(i?'Reading '+(i+1):'LibriVox recording')+(r.lang&&r.lang!=='English'?' ('+esc(r.lang)+')':'')+'</a>'}).join(' · ')+'</p>'+(recs.some(function(r){return r.tracks})&&hosted?'<p class="small muted">Or press Listen in the reader to hear the chapters as you read.</p>':''):'';
 var opts=RO.options[w.id]||[];
 // Our own editions (source on our credits page) are not Gutenberg texts, so they do not point to Gutenberg's copy.
 if(hosted&&/bibliothecacatholica\.com\/credits/.test(hosted.source||''))opts=opts.filter(function(o){return !/gutenberg\.org/.test(o.url||'')});
 var dl=[],elsewhere=[];
 // Published EPUB of this edition (tools/build_epub.py --publish, data/epubs.js) first, then the plain text.
 var ep=hosted&&(window.EPUBS||{})[hosted.id];if(ep)dl.push('<a download href="'+esc(ep.url||'/'+ep.path)+'">EPUB</a>');if(ep&&ep.pdf)dl.push('<a download href="'+esc(ep.pdf.url)+'">PDF</a>');
 if(hosted)dl.push('<a download href="'+esc(creditedTxt(hosted))+'">Plain text</a>');
 // A work published as several books (the Summa, one per part): a line per book, each with its own files. Mirror: reading_actions().
 var byPart=ep&&ep.part?w.editions.filter(function(x){return x.text&&!x.retired&&(window.EPUBS[x.id]||{}).part}).map(function(x){var b=window.EPUBS[x.id];return esc(b.part)+': <a download href="'+esc(b.url||'/'+b.path)+'">EPUB</a>'+(b.pdf?' · <a download href="'+esc(b.pdf.url)+'">PDF</a>':'')+' · <a download href="'+esc(creditedTxt(x))+'">Plain text</a>'}):null;
 // Where we host the EPUB ourselves, no outside copies are offered (owner, December 18, 2026: host rather than send readers away).
  var dlRow=dl.length?'<p>'+(byPart?byPart.join('<br>')+'<br>':dl.join(' · ')+(ep||opts.length?' · ':''))+(ep||opts.length?'<a href="/guides/epub-on-your-device/">EPUB help</a>':'')+'</p>'+(elsewhere.length?'<p class="small muted">Other copies: '+elsewhere.join(' · ')+'</p>':''):'';
 var buy=printEditions(w).replace('<h2>Buy in print</h2>','');
 var q=encodeURIComponent(w.title+' '+(w.author||''));
 var excerpt='';
 var others=full.filter(function(e){return e!==hosted&&e!==ext});
 var waysList=way('Excerpt',excerpt)+way('Listen',listenRow,'way-listen')+way('Download',dlRow)+way('Read offline',hosted?'<div class="off-box" data-off-w="'+esc(w.id)+'" data-off-ed="'+esc(hosted.id)+'"></div>':'')+way('Buy in print',buy);

 // Part D title page (Orthodoxy pilot): a facts line computed from the hosted text, three choices, and About this edition.
 var PD=hosted&&(window.TEXT_PAGES||{})[w.id]&&window.TEXT_PAGES[w.id].d,titlePage='';
 if(PD){cta='<a class="btn" href="#/read/'+w.id+'/'+hosted.id+'">Read</a>';
  titlePage='<p class="work-facts">'+[factsWords(PD.words),factsTime(PD.minutes)].filter(Boolean).map(esc).join(' · ')+'</p>'}
 var hasRead=/class="btn"/.test(cta),mwId='more-ways-'+w.id;
 /* The heading names only what this book's section offers. Mirror: reading_actions() in tools/build_static.py. */
 var wn=[listenRow&&'Listen',dlRow&&'download',buy&&'print copies'].filter(Boolean),wh=wn.length>2?wn.slice(0,-1).join(', ')+', and '+wn[wn.length-1]:wn.join(' and ');wh=hasRead&&wh?wh.charAt(0).toUpperCase()+wh.slice(1):'Ways to read';
 var waysPanel=waysList?'<section class="more-ways'+(hasRead?' ways-open':'')+'" id="'+mwId+'" aria-label="'+wh+'"><h2>'+wh+'</h2><ul class="rows ways">'+waysList+'</ul></section>':'';
 var wArt=(window.SITE_COPY&&window.SITE_COPY.pageArt&&window.SITE_COPY.pageArt['work-'+w.id])||'';
 var lede='<p class="lede">'+(w.authorId?'<a href="/author/'+w.authorId+'/">'+esc(w.author)+'</a>':relatedBy(w))+(w.date?' <span class="muted">· '+esc(w.date)+'</span>':'')+'</p>';
 var tail=(refs.length?'<details class="work-refs"><summary>Bibliography &amp; publication references</summary>'+refs.map(function(e){return '<p>'+link(e.source,e.label)+'</p><p class="small">'+esc(e.note)+' '+esc(e.rights)+'</p>'}).join('')+'</details>':'')+((window.SITE_COPY&&window.SITE_COPY.bookAsks&&window.SITE_COPY.bookAsks[w.id])||'');
 if(hosted){
  /* Book page (owner-approved December 30, 2026): Read, then Contents, then one row to listen, download or keep, then one folded "About this edition". */
  var hid=hosted.id,readBtn='<a class="btn" href="#/read/'+w.id+'/'+hid+'">Read</a>'+(editionReadLabel(hosted)!=='Read here'?' <span class="small muted">'+esc(editionReadLabel(hosted).replace(/^Read translation by/,'Translated by'))+'</span>':'');
  var moreRead=others.filter(function(e){return e.text}).map(function(e){return '<a class="btn ghost" href="#/read/'+w.id+'/'+e.id+'" title="'+esc(editionReadLabel(e))+'">Read in '+esc(e.language||'another edition')+'</a>'}).join('');
  var pills=[];
  recs.forEach(function(r,i){if(r.own){var ls={};try{ls=JSON.parse(localStorage.getItem('bc-listen:'+w.id)||'{}')||{}}catch(err){}var on=String(ls.rec)===String(r.id)&&ls.title&&(ls.sec>0||ls.t>5);pills.push('<a class="listen-here" data-work="'+esc(w.id)+'" href="#/read/'+w.id+'/'+hid+'" title="'+esc(r.title+' · '+r.time)+'">'+(on?'Continue listening':'Listen')+'</a>')}else pills.push('<a target="_blank" rel="noopener" href="'+esc(r.url)+'" title="'+esc(r.title)+(r.time?' · '+esc(r.time):'')+'">'+(i?'Reading '+(i+1):'LibriVox recording')+(r.lang&&r.lang!=='English'?' ('+esc(r.lang)+')':'')+'</a>')});
  if(!byPart)pills=pills.concat(dl);
  var take='<section class="bk-take"><h2>Listen, download, keep</h2><div class="bk-pills">'+pills.join('')+'</div>'+(byPart?'<p class="bk-parts small">'+byPart.join('<br>')+'</p>':'')+'<div class="off-box bk-off" data-off-w="'+esc(w.id)+'" data-off-ed="'+esc(hid)+'"></div>'+bookBuyLine(buy)+'</section>';
  var contents=partsList(w),nParts=(contents.match(/<li>/g)||[]).length;
  if(contents){contents='<section class="bk-contents'+(nParts>30?' bk-clip':'')+'">'+contents.replace(/^<h2>[^<]*<\/h2>/,'<h2>Contents</h2>')+(nParts>30?'<button type="button" class="bk-more" aria-expanded="false">Show all '+nParts+'</button>':'')+'</section>'}
  var about='<details class="bk-about" id="bk-about"><summary>About this edition</summary>'+(PD?'<p>'+esc(PD.about)+'</p>':'')+(full.length?'<div class="work-editions"><ul class="rows">'+editionRow(w,hosted,true)+others.map(function(e){return editionRow(w,e,false)}).join('')+'</ul>'+(retired.length?'<details class="ed-details retired-editions"><summary>Earlier '+(retired.length===1?'edition':'editions')+', kept for reference</summary><ul class="rows">'+retired.map(function(e){return editionRow(w,e,false)}).join('')+'</ul></details>':'')+'</div>':'')+'<p class="small bk-links"><a href="/cite/?work='+encodeURIComponent(w.id)+'">Cite this edition</a>'+(ep?' · <a href="/guides/epub-on-your-device/">Opening an EPUB on your device</a>':'')+'</p></details>';
  render('<div class="page-head work-head bk-head has-cover'+(wArt?' has-art':'')+'">'+wArt+coverImg(hosted,'work-cover',220).replace(' loading="lazy"','')+'<div class="eyebrow">'+esc(w.category)+'</div><h1>'+esc(w.title)+'</h1>'+lede+'<p class="work-desc">'+esc(firstSentence(w.description))+'</p>'+relatedNote(w)+titlePage+'<div class="work-cta work-choices">'+readBtn+moreRead+'</div></div>'+contents+(w.id==='summa-theologiae'?'<section class="work-summa"><h2>By question and article</h2><p><a href="/summa/">The whole Summa, one page per question and article</a>: <a href="/summa/1/">First Part</a>, <a href="/summa/1-2/">First Part of the Second Part</a>, <a href="/summa/2-2/">Second Part of the Second Part</a>, <a href="/summa/3/">Third Part</a>, and <a href="/summa/supp/">Supplement</a>.</p></section>':'')+take+workAbout(w)+'<p class="notice work-saint" id="work-saint" hidden></p>'+seriesList(w)+about+tail,'library');
  var mc=document.querySelector('.bk-more');if(mc){var seen=0;Array.prototype.forEach.call(document.querySelectorAll('.bk-contents ol.text-parts'),function(ol){var lis=ol.querySelectorAll('li'),hid=0;Array.prototype.forEach.call(lis,function(li){if(seen++>=24){li.className='bk-x';hid++}});if(hid===lis.length){ol.className+=' bk-x';var h=ol.previousElementSibling;if(h&&h.tagName==='H3')h.className='bk-x'}})}
  if(mc)mc.addEventListener('click',function(){var sec=mc.parentNode,on=sec.classList.toggle('bk-open');mc.setAttribute('aria-expanded',on?'true':'false');mc.textContent=on?'Show fewer':'Show all '+nParts});
  if(window.BCOffline&&window.BCOffline.paint)window.BCOffline.paint();
 }else render('<a class="backlink" href="#/library">The reading room</a><div class="page-head work-head'+(wArt?' has-art':'')+'">'+wArt+coverImg(hosted,'work-cover',220).replace(' loading="lazy"','')+'<div class="eyebrow">'+esc(w.category)+'</div><h1>'+esc(w.title)+'</h1>'+lede+'<p class="work-desc">'+esc(firstSentence(w.description))+'</p>'+relatedNote(w)+titlePage+(cta?'<div class="work-cta">'+cta+'</div>':'')+(hasRead?'':waysPanel)+'</div>'+workAbout(w)
  +(full.length?'':'<p class="callout">The complete book is not available in this site’s reader. Excerpts and previews show only part of a book.</p>')
  +'<p class="notice work-saint" id="work-saint" hidden></p>'+(w.id==='summa-theologiae'?'<section class="work-summa"><h2>By question and article</h2><p><a href="/summa/">The whole Summa, one page per question and article</a>: <a href="/summa/1/">First Part</a>, <a href="/summa/1-2/">First Part of the Second Part</a>, <a href="/summa/2-2/">Second Part of the Second Part</a>, <a href="/summa/3/">Third Part</a>, and <a href="/summa/supp/">Supplement</a>.</p></section>':'')+partsList(w)+seriesList(w)
  +(full.length?'<section class="work-editions"><h2>'+(full.length>1?'Editions':'Edition')+'</h2><ul class="rows">'+(ext?editionRow(w,ext,false):'')+others.map(function(e){return editionRow(w,e,false)}).join('')+'</ul>'+(retired.length?'<details class="ed-details retired-editions"><summary>Earlier '+(retired.length===1?'edition':'editions')+', kept for reference</summary><ul class="rows">'+retired.map(function(e){return editionRow(w,e,false)}).join('')+'</ul></details>':'')+'</section>':'')+(hasRead?waysPanel:'')+tail,'library');
 document.title=w.title+' · Bibliotheca Catholica';if(window.BCReader&&window.BCReader.placeKept)window.BCReader.placeKept();
 if(window.BCSaints)window.BCSaints.load(function(){var el=document.getElementById('work-saint'),L=window.BCSaints.forWork(w.id,w.authorId);if(!el||!L.length)return;
  el.innerHTML=(L.length>1?'Saints in this book: ':'Saint: ')+L.map(function(x){return '<a href="'+esc(window.BCSaints.href(x))+'">'+esc(x.name)+'</a>'}).join(', ')+'.';el.hidden=false});
}
function factsWords(n){return 'about '+(Math.round(n/1000)*1000).toLocaleString('en-US')+' words'}
function factsTime(m){m=Math.round(m/10)*10;var h=Math.floor(m/60),r=m%60;return 'about '+(h?h+(h===1?' hour':' hours'):'')+(h&&r?' ':'')+(r?r+' minutes':'')+' of reading'}
function related(render){render('<div class="page-head"><div class="eyebrow">Explore Christian literature</div><h1>Related Christian Writers</h1><p class="lede">C. S. Lewis · Anglican · apologist and novelist</p><p>Start with an excerpt or a limited preview, then find a complete library copy. Each book below has its own reading link. These writings are identified by their tradition alongside the Catholic collection.</p><p><a href="/reading/related-christian/">Follow the reading path</a></p></div>'+cards(C.works.filter(function(w){return w.tradition==='Anglican'}))+((C.relatedAuthors||[]).length?'<h2>Writers with their own pages</h2><ul>'+C.relatedAuthors.map(function(r){return '<li><a href="/author/'+r.id+'/">'+esc(r.name)+' ('+r.born+'–'+r.died+')</a> '+raBadge(r)+'</li>'}).join('')+'</ul>':''),'library')}
// Standard Ebooks texts (The Incredulity of Father Brown, 2026-11-09): same words as SE_NOTICE in tools/build_static.py
var OWN_NUM=/^(?:[IVXLC]+|\d+)[.)]\s/;  // contents entries with their own numerals (tools/build_static.py OWN_NUM)
var AUTO_LABEL='Automatic layout: wrapped lines are joined and _underscored_ words shown in italics for easier reading. The text is unchanged; turn on Original line breaks in the Aa menu to see the file as it is.';
var SE_NOTICE='This text comes from the Standard Ebooks edition, which its producers dedicate to the public domain (CC0 1.0); it is not a Project Gutenberg eBook. Bibliotheca Catholica corrected it to the wording of the first printings where they differ; each correction is listed in the edition’s provenance record.';
var EBIBLE_NOTICE='This text comes from eBible.org. It is in the public domain in the United States. eBible.org notices are retained. It is not a Project Gutenberg eBook.';
var PEO_NOTICE='This text comes from Papal Encyclicals Online. It is in the public domain in the United States. Papal Encyclicals Online notices are retained. It is not a Project Gutenberg eBook.';
var PGA_NOTICE='This text comes from Project Gutenberg Australia, not from Project Gutenberg at gutenberg.org. It is in the public domain in the United States. Project Gutenberg Australia notices are retained.';
var GENERIC_NOTICE='This text is taken from the linked source. See the edition rights for what may be done with it. It is not from Project Gutenberg or from Standard Ebooks.';
var BC_NOTICE='This is a Bibliotheca Catholica edition of a public-domain work. Its text was checked against the dated printing named in the edition details, a scan of which is at the Internet Archive. It is not a Project Gutenberg eBook.';
var LANG_CODES={English:'en',Latin:'la',Spanish:'es',French:'fr',Italian:'it',German:'de',Portuguese:'pt'};
// BCP-47 code of an edition's text (same map as tools/lang_codes.py); '' for English or an unlisted language, so the page's lang="en" stands
function langAttr(e){var c=LANG_CODES[(e&&e.language)||'English'];return c&&c!=='en'?' lang="'+c+'"':''}
var TR_NOTICE='This English text is a translation made by Bibliotheca Catholica with a language model, and no person has reviewed it. Check it against the original, shown beside it in the reader. The translation is licensed CC BY 4.0; the original is in the public domain in the United States. It is not a Project Gutenberg eBook.';
var MLAT_NOTICE='This Latin text is the prologue of the Commentary on Isaiah by Jerome, taken from the Corpus Corporum edition of J. P. Migne, Patrologia Latina, volume 24 (Paris, 1845), at the University of Zurich, and collated against the 1845 Migne scan. It is in the public domain in the United States. It is not from Project Gutenberg or from Standard Ebooks.';
// Opt-in source-bound presentation. Keep textContent and block indexes exact for saved notes.
function renderReadingBlock(e,p,i,anchor){
 // Structured-text pilot (PR #24): a role class (title, byline, heading, chapter, contents) from data/structured/*.json,
 // shipped in data/text-pages.js (or attached as e.structure by the static builder); only for this exact TXT.
 var S=e.structure||(e.autoLayout&&e.autoLayout.structure)||(function(){var T=typeof window!=='undefined'&&window.TEXT_PAGES||{};for(var k in T)if(T[k].edition===e.id&&T[k].s)return {sha256:T[k].s.sha256,roles:T[k].s.r};return null})();
 var st=S&&S.sha256===e.sha256?S.roles.find(function(x){return x[0]===i}):null;
 // Precedence: scan-verified readerFormatting for the blocks it covers, then automatic display-only layout (e.autoLayout,
 // data/auto-layout/<edition>.json from tools/auto_layout.py, fetched with the text). Every character is kept, in order;
 // automatic emphasis keeps the source's underscores inside the span, hidden on screen. Mirror: tools/reader_formatting.py.
 var f=e.readerFormatting,active=!!f&&f.sha256===e.sha256,v=active?f.verse.find(function(x){return x.block===i}):null,prose=active&&f.proseRanges.some(function(r){return i>=r[0]&&i<=r[1]});
 var vem=active?(f.emphasis||[]).filter(function(x){return x.block===i}).map(function(x){return [x.start,x.end]}):[],verified=!!(v||prose||vem.length);
 var a=e.autoLayout,auto=!!a&&!verified&&a.sha256===e.sha256;if(auto)prose=a.reflow.some(function(r){return i>=r[0]&&i<=r[1]});
 // Italics from the structure file (Story of a Soul: its HTML's <i> spans), as [start,end,marked]; mirror: structure_em().
 var sem=S&&S.sha256===e.sha256&&!verified?(S.em||[]).filter(function(x){return x[0]===i}).map(function(x){return [x[1],x[2],x.length>3]}):[];
 // Display-only kinds from the file's own marks (tools/auto_layout.py block_kind): a class only, where nothing else names the block.
 var kind='';if(auto&&!st&&!v&&a.kinds)Object.keys(a.kinds).sort().some(function(k){if(a.kinds[k].some(function(r){return i>=r[0]&&i<=r[1]})){kind=k;return true}return false});
 var TM=auto&&!v&&!vem.length&&!(st&&(st[1]==='contents'||st[1]==='chapter'))?typoMarks(p):null;
 // Linked notes (modern open-access books; auto-layout fn): a call goes to its note, the note's number back to the text. Mirror: reading_block().
 var fnh=function(b){return e.fnBase?e.fnBase+'/'+Math.floor(b/35)+'/'+b:'#reading-p-'+b},back=null;
 if(auto&&a.fn&&a.fn.length){if(!a._fnt){var fc={},fnn={};a.fn.forEach(function(x){(fc[x[0]]=fc[x[0]]||[]).push([x[1],x[2],x[3]]);if(fnn[x[3]]==null)fnn[x[3]]=x[0]});a._fnt=[fc,fnn]}
  (a._fnt[0][i]||[]).forEach(function(x){if(TM&&TM[x[0]]&&TM[x[0]][2]==='s'&&TM[x[0]][0]===x[1]-x[0])TM[x[0]][3]=fnh(x[2])});if(a._fnt[1][i]!=null)back=fnh(a._fnt[1][i])}
 var cls=[st?'reading-'+st[1]:'',v?'reading-verse':prose?'reading-prose':'',kind?'reading-'+kind:'',st&&st[1]==='chapter'&&/^_?(chapter|book|part|discourse|lecture)\b/i.test(p)?'ch-named':'',(p.slice(0,6)==='[Page '||/^\[\d+\]/.test(p)||TM&&TM[0])&&!st?'lead-mark':'',TM&&TM[0]&&TM[0][2]&&!st?'numbered':''].filter(Boolean).join(' '),content;
 // Display-only quotation marks and dashes (December 20, 2026): the file's own characters stay in the page (class tqs, zero size on screen).
 function tesc(a,b){if(!TM)return esc(p.slice(a,b));var out='',at=a;Object.keys(TM).map(Number).sort(function(x,y){return x-y}).forEach(function(k){var m=TM[k];if(k<a||k+m[0]>b)return;var inner=esc(p.slice(k,k+m[0]));out+=esc(p.slice(at,k))+(m[2]==='n'?'<span class="pn">'+inner+'</span>':m[2]==='s'?'<sup class="nc'+(m[0]===1?' sym':'')+'">'+(m[3]?'<a class="fnref" href="'+esc(m[3])+'" title="Go to the note">'+inner+'</a>':inner)+'</sup>':'<span class="tq" data-t="'+m[1]+'"><span class="tqs">'+inner+'</span></span>');at=k+m[0]});return out+esc(p.slice(at,b))}
 function ems(spans,marked){var at=0,out='';spans.forEach(function(x){var m=marked==null?x[2]:marked;out+=tesc(at,x[0])+(m?'<em class="u"><span class="us">_</span>'+tesc(x[0]+1,x[1]-1)+'<span class="us">_</span></em>':'<em>'+tesc(x[0],x[1])+'</em>');at=x[1]});return out+tesc(at,p.length)}
 if(v){var starts=v.lineStarts.concat([p.length]);content=v.lineStarts.map(function(x,k){return '<span class="verse-line">'+esc(p.slice(x,starts[k+1]))+'</span>'}).join('')}
 else if(st&&st[1]==='chapter'&&/^[IVXLC]+\.? \S/.test(p)){var sp1=p.indexOf(' ');content='<span class="ch-n">'+esc(p.slice(0,sp1))+'</span> <span class="ch-t">'+esc(p.slice(sp1+1))+'</span>'}
 else if(vem.length)content=ems(vem,false);
 else if(auto||sem.length){var sp=(auto?a.em.filter(function(x){return x[0]===i}).map(function(x){return [x[1],x[2],true]}):[]).concat(sem).sort(function(x,y){return x[0]-y[0]||x[1]-y[1]}),at2=0;content=ems(sp.filter(function(x){if(x[0]<at2)return false;at2=x[1];return true}),null)}
 else content=esc(p);
 if(back){var bm=/^\[\d{1,3}\]/.exec(p);if(bm&&content.indexOf(esc(bm[0]))===0)content='<a class="fnback" href="'+esc(back)+'" title="Back to the text">'+esc(bm[0])+'</a>'+content.slice(esc(bm[0]).length)}
 return '<p'+(anchor?' id="reading-p-'+i+'"':'')+(cls?' class="'+cls+'"':'')+'>'+content+'</p>';
}
// Mirror of typo_marks() in tools/reader_formatting.py: {offset:[length,glyph]} for a straight quotation mark or apostrophe whose
// direction is certain from its neighbours, and for a double hyphen standing for a dash. Anything doubtful stays as the file has it.
function typoMarks(t){
 var LEAD_APOSTROPHE={tis:1,twas:1,twere:1,twill:1,twould:1,em:1,gainst:1,neath:1,mid:1,midst:1,tween:1,twixt:1,scape:1,cause:1,un:1,til:1,ere:1};
 var n=t.length,M={},OB=' \n\t([{\u2014\u2013',CA=' \n\t.,;:!?)]}\u2014\u2013*\u2020\u2021';
 function alpha(c){return c!==''&&c.toLowerCase()!==c.toUpperCase()}function digit(c){return c!==undefined&&c!==''&&c>='0'&&c<='9'}function space(c){return c===' '||c==='\n'||c==='\t'}
 function prev(i){i--;while(i>=0&&t[i]==='_')i--;return i>=0?[t[i],i]:['',-1]}
 function nxt(i){while(i<n&&t[i]==='_')i++;return i<n?[t[i],i]:['',n]}
 function opens(c,k){return c===''||OB.indexOf(c)>=0||(c==='-'&&k>=1&&t[k-1]==='-')}
 function closes(c,k){return c===''||CA.indexOf(c)>=0||(c==='-'&&k+1<n&&t[k+1]==='-')}
 var i=0,k=0;while(k<3&&k<n&&digit(t[k]))k++;
 if(k>0&&n>=80&&t.slice(k,k+2)==='. '&&((t[k+2]>='A'&&t[k+2]<='Z')||('"\'\u201c\u2018'.indexOf(t[k+2])>=0&&t[k+3]>='A'&&t[k+3]<='Z'))){M[0]=[k+1,'','n'];i=k+1}
 for(;i<n;i++){var c=t[i],P,X,p,x;
  if(c==='['&&i>0){k=i+1;while(k<n&&k-i<=3&&digit(t[k]))k++;if(k>i+1&&k<n&&t[k]===']'){M[i]=[k+1-i,'','s'];i=k;continue}}
  if('*\u2020\u2021'.indexOf(c)>=0&&i>0&&(alpha(t[i-1])||digit(t[i-1])||'.,;:!?\'")\u201d\u2019'.indexOf(t[i-1])>=0)&&(i+1===n||' \n\t.,;:!?)\u201d\u2019"\''.indexOf(t[i+1])>=0)){M[i]=[1,'','s'];continue}
  if(c==='-'&&t[i+1]==='-'&&(i===0||t[i-1]!=='-')&&t[i+2]!=='-'){if(!(i>0&&digit(t[i-1])&&i+2<n&&digit(t[i+2])))M[i]=[2,'\u2014'];i++;continue}
  if(c==='"'){P=prev(i);X=nxt(i+1);p=P[0];x=X[0];var o=opens(p,P[1])&&x!==''&&!space(x),cl=closes(x,X[1])&&p!==''&&!space(p);if(o!==cl)M[i]=[1,o?'\u201c':'\u201d']}
  else if(c==="'"){P=prev(i);X=nxt(i+1);p=P[0];x=X[0];
   if(alpha(p)&&alpha(x))M[i]=[1,'\u2019'];
   else if(p!==''&&!space(p)&&'([{\'"\u201c\u2018'.indexOf(p)<0&&(closes(x,X[1])||(x!==''&&'"\u201d'.indexOf(x)>=0)))M[i]=[1,'\u2019'];
   else if((opens(p,P[1])||(p!==''&&'"\u201c'.indexOf(p)>=0))&&(alpha(x)||digit(x))){var k=X[1];while(k<n&&alpha(t[k]))k++;M[i]=[1,digit(x)||LEAD_APOSTROPHE[t.slice(X[1],k).toLowerCase()]===1?'\u2019':'\u2018']}}
 }
 return M}
window.BCReadingBlock=renderReadingBlock;
// Notice rule 2 (owner, November 14, 2026): the Project Gutenberg License's own sentence (clause 1.E.1), verbatim, once per page:
// at the end of the last section. Same words as PG_LINE in tools/build_static.py.
var PG_LINE='This eBook is for the use of anyone anywhere in the United States and most other parts of the world at no cost and with almost no restrictions whatsoever. You may copy it, give it away or re-use it under the terms of the <a href=\"https://www.gutenberg.org/policy/license.html\" target=\"_blank\" rel=\"noopener\">Project Gutenberg™ License</a> included with this eBook or online at www.gutenberg.org. If you are not located in the United States, you will have to check the laws of the country where you are located before using this eBook.';
function sourceNotice(e,end){var src=e.source||'';var t=/bibliothecacatholica\.com\/credits\/#tr-/.test(src)?TR_NOTICE:/bibliothecacatholica\.com\/credits/.test(src)?BC_NOTICE:/gutenberg\.net\.au/.test(src)?PGA_NOTICE:/gutenberg\.org/.test(src)?PG_LINE:/archive\.org\//.test(src)?'This text is Bibliotheca Catholica’s transcription of public-domain scans at the Internet Archive, not a Project Gutenberg eBook.'+(end?'':' Obvious OCR errors were corrected; doubtful passages are marked on the <a href="/summa/supp/">Supplement pages</a>.'):/ccel\.org\//.test(src)?'This text is the public-domain Shaw translation from the Nicene and Post-Nicene Fathers (Series I, Volume II), taken from the CCEL Public Domain plain-text edition, not a Project Gutenberg eBook.':/standardebooks\.org\//.test(src)?SE_NOTICE:/ebible\.org/.test(src)?EBIBLE_NOTICE:/papalencyclicals\.net/.test(src)?PEO_NOTICE:/mlat\.uzh\.ch/.test(src)?MLAT_NOTICE:GENERIC_NOTICE;return t?'<p class="small pg-notice">'+t+'</p>':''}
// The short colophon at the end of a hosted book (owner direction, November 15, 2026): rights in one line, the source, the
// checked date, and a link to the full record on /credits/. Same words as colophon() in tools/credits_page.py.
var BASIS={'pd-date':'Public domain in the USA by date of publication.','pd-nonrenewal':'Public domain in the USA: first published in the United States, and its copyright was not renewed.'};
// Version of an edition (same rule as tools/edition_versions.py): its place in the chain of retired editions that it replaced.
var MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December'];
function versionLine(e){var by={};C.works.forEach(function(w){w.editions.forEach(function(x){if(x.retired&&x.retired.replacedBy)(by[x.retired.replacedBy]=by[x.retired.replacedBy]||[]).push(x)})});
 function depth(id){return 1+Math.max.apply(null,[0].concat((by[id]||[]).map(function(o){return depth(o.id)})))}
 var n=depth(e.id);if(n===1)return 'Version 1.';
 var date=(by[e.id]||[]).map(function(o){return o.retired.date}).sort().pop(),p=date.split('-');return 'Version '+n+', '+(+p[2])+' '+MONTHS[+p[1]-1]+' '+p[0]+'.'}
function colophon(e){var b=BASIS[e.rightsBasis]||(String(e.rights||'Rights not recorded.').split('. ')[0].replace(/\.$/,'')+'.'),cr=cleanCredit(e.editionCredit);
 return '<p class="small colophon">'+(cr?esc(cr)+'. ':'')+versionLine(e)+' '+esc(b)+(cr?' '+esc(creditReuse(e)):'')+' Source: <a href="'+esc(e.source)+'" target="_blank" rel="noopener">'+esc(editionLabel(e))+'</a>. Checked '+esc(e.checked)+'. <a href="/credits/#ed-'+esc(e.id)+'">Full record in Sources and credits</a>. <a href="/guides/how-we-make-our-editions/">How we make our editions</a>.</p>'+(e.sha256?'<details class="colophon-verify"><summary>Verified edition · SHA-256 <code>'+esc(String(e.sha256).slice(0,12))+'</code></summary><p class="small">Full SHA-256: <code class="colophon-hash">'+esc(e.sha256)+'</code> · <a href="https://texts.bibliothecacatholica.com/provenance/'+esc(e.id)+'.json" target="_blank" rel="noopener">Provenance JSON</a> · <a href="/credits/#ed-'+esc(e.id)+'">Credits record</a></p></details>':'')}
function formattingNote(e){var f=e.readerFormatting;return f?'<p class="small text-formatting">'+esc(f.note)+' <a href="'+esc(f.evidence)+'" target="_blank" rel="noopener">Formatting witness</a></p>':''}
function splitText(raw){return raw.replace(/\r/g,'').split(/\n\s*\n/).map(function(p){return p.trim()}).filter(Boolean)}
function read(render,id,editionId,part,anchor){
 var w=C.works.find(function(x){return x.id===id}),e=w&&w.editions.find(function(x){return x.id===editionId});
 if(!e||!e.text){work(render,id);return}
 var requestedHash=location.hash,key='bc-reading:'+e.id;
 render('<div class="page-head"><h1>'+esc(w.title)+'</h1><p role="status">Loading the reading edition…</p></div>','library');
 // Automatic layout (display only) travels in its own small file, bound to the TXT checksum; without it the text shows as before.
 var layout=fetch('/data/auto-layout/'+encodeURIComponent(e.id)+'.json').then(function(r){return r.ok?r.json():null}).catch(function(){return null});
 // Parallel text (Latin beside English): data/parallel/<edition>.json from tools/parallel_text.py, bound to the TXT checksum.
 var parl=fetch('/data/parallel/'+encodeURIComponent(e.id)+'.json').then(function(r){return r.ok?r.json():null}).catch(function(){return null});
 Promise.all([fetchReadingText(e),layout,parl]).then(function(got){var raw=got[0],lay=got[1],PAR=got[2];if(lay&&lay.sha256===e.sha256)e=Object.assign({},e,{autoLayout:lay,fnBase:'#/read/'+w.id+'/'+e.id});if(!(PAR&&(PAR.v===2||PAR.v===3)&&PAR.sha256===e.sha256&&PAR.latin&&PAR.pairs))PAR=null;
  if(location.hash!==requestedHash)return;
  var blocks=splitText(raw),size=35,total=Math.ceil(blocks.length/size),saved=null;
  var startAt=blocks.findIndex(function(p){return /\*\*\* ?START OF (THE |THIS )?PROJECT GUTENBERG/i.test(p)});
  // Our own transcriptions and hosted texts open with a provenance note and a marker line ("*** START OF THE TRANSCRIPTION ***"): the note is
  // edition detail, not reading text, so it folds into the same collapsed front matter (December 19, 2026). The marker's block can also hold the
  // first printed lines; those stay in the reading text, without the marker line. Display only: the TXT is untouched.
  var OWN_START=/^\*\*\* ?START OF THE (TRANSCRIPTION|HOSTED TEXT)[^\n]*\*\*\*[ \t]*(\n|$)/,ownStart=false;
  if(startAt<0){startAt=blocks.findIndex(function(p){return OWN_START.test(p)});ownStart=startAt>=0}
  // Step 2b (owner, November 14, 2026): blocks the structure file moves into the collapsed front matter (Orthodoxy: the proofreader's credit).
  var FRONT=(function(){var T=window.TEXT_PAGES||{};for(var k in T){var x=T[k];if(x.edition===e.id&&x.s&&x.s.sha256===e.sha256&&x.s.f)return x.s.f}return []})();
  // Part D (Orthodoxy pilot): a chapter ending after each chapter's last block: an ornament, "End of Chapter N", and the next chapter.
  var ENDS={};(function(){var T=(window.TEXT_PAGES||{})[w.id];if(!T||!T.d||T.edition!==e.id)return;T.i.forEach(function(x,k){var nx=T.i[k+1];
   ENDS[x[4]]='<div class="ch-end"><span class="ch-orn" aria-hidden="true">❦</span><p>End of '+esc(/^([0-9]+|[IVXLC]+)$/.test(x[1])?(T.k==='story'?'Story ':'Chapter ')+x[1]:x[1])+'</p>'+(nx?'<a href="#/read/'+w.id+'/'+e.id+'/'+Math.floor(nx[3]/size)+'/'+nx[3]+'">Next: '+esc(nx[1])+'. '+esc(nx[2])+'</a>':'')+'</div>'})})();
  try{var sv=localStorage.getItem(key);if(sv!==null)saved=Number(sv)}catch(err){}
  var page=part!=null&&part!=='find'?Number(part):saved!=null?saved:0;page=Number.isInteger(page)?Math.max(0,Math.min(total-1,page)):0;
  var base='#/read/'+w.id+'/'+e.id;
  var headings=[];blocks.forEach(function(p,i){if(p.length<140&&/^(BOOK|CHAPTER|CANTO|PART)\s+([IVXLCDM]+|\d+)([. :\n]|$)/i.test(p))headings.push({title:p.replace(/\s+/g,' '),index:i})});
  var mapped=window.TEXT_PAGES && window.TEXT_PAGES[w.id];
  if(mapped && mapped.edition===e.id) headings=mapped.i.map(function(item){
    return {title:item[1]+'. '+item[2],index:item[3]};
  });
  var fmHTML='',bodyHTML=(function(){var para=function(p,i){return renderReadingBlock(e,p,i,true)},lo=page*size,hi=Math.min(blocks.length,(page+1)*size),body='';for(var i=lo;i<hi;i++){if(page===0&&ownStart&&i===startAt){var rest=blocks[i].replace(OWN_START,'');if(rest.trim())body+=para(rest,i);else fmHTML+=para(blocks[i],i)}else if(page===0&&startAt>=0&&(i<=startAt||FRONT.indexOf(i)>=0))fmHTML+=para(blocks[i],i);else body+=para(blocks[i],i);if(ENDS[i])body+=ENDS[i]}return body})();
  render('<a class="backlink" href="/work/'+w.id+'/">'+esc(w.title)+': edition details</a><div class="page-head reader-head"><h1>'+esc(w.title)+'</h1><p class="reader-by">'+esc(w.author)+' · '+esc(editionLabel(e))+'</p>'+(e.translation&&!e.translation.humanReviewed&&!PAR?'<p class="small tr-label" role="note">'+TR_LABEL+'</p>':'')+(audioFor(w.id).length?'<button type="button" class="rb-btn rb-listen" id="reader-listen" title="Audio keeps playing as you turn sections">Listen</button>':'')+'</div>'+(PAR?'<div class="rt-view-row"><div class="rt-view" role="group" aria-label="Reading view"><button type="button" class="rt-view-btn" data-view="read" aria-pressed="true">Reading</button><button type="button" class="rt-view-btn" data-view="acad" aria-pressed="false">Academic</button></div><p class="rt-view-hint small" id="rt-view-hint"></p><input type="checkbox" id="reader-latin" hidden></div>':'')+'<div class="reader-tools"><label>Text size <select id="reader-size"><option value="19">Small</option><option value="21" selected>Medium</option><option value="26">Large</option><option value="30">Extra large</option></select></label><label>Line spacing <select id="reader-spacing"><option value="1.5">Compact</option><option value="1.65" selected>Comfortable</option><option value="2.1">Wide</option></select></label><label>Reading section <select id="reader-part">'+Array.from({length:total},function(_,i){return '<option value="'+i+'"'+(i===page?' selected':'')+'>'+(i+1)+' of '+total+'</option>'}).join('')+'</select></label><label class="rt-breaks"><input type="checkbox" id="reader-breaks"> Original line breaks</label>'+(PAR&&PAR.more?PAR.more.map(function(m){return '<label class="rt-latin"><input type="checkbox" id="reader-more-'+esc(m.key)+'"> Show '+esc(m.label)+'</label>'}).join(''):'')+'</div>'+(headings.length?'<details class="panel source-headings"><summary>Contents: source headings</summary><ul>'+headings.map(function(h){return '<li><a href="'+base+'/'+Math.floor(h.index/size)+'/'+h.index+'">'+esc(h.title)+'</a></li>'}).join('')+'</ul></details>':'')+'<details class="panel passage-search"><summary>Find a passage</summary><form id="reader-find" role="search" aria-label="Search this edition"><label for="reader-term" class="sr-only">Word or phrase in this edition</label><input type="search" id="reader-term" placeholder="Enter a word or phrase…" required minlength="2"><button type="submit">Find passages</button></form><div id="reader-hits" role="status"></div></details>'+'<article id="reading-text"'+langAttr(e)+' class="reading-text'+(((window.TEXT_PAGES||{})[w.id]||{}).d?' edition-designed'+(window.TEXT_PAGES[w.id].k==='story'?' noun-story':''):'')+'" aria-label="Reading text">'+bodyHTML+'</article>'+(page===total-1?'<div class="reader-notices">'+sourceNotice(e,true)+colophon(e)+'</div>':'')+'<nav class="reader-pagination" aria-label="Reading sections">'+(page?'<a class="btn ghost" href="'+base+'/'+(page-1)+'">Previous</a>':'')+'<span>Section '+(page+1)+' / '+total+'</span>'+(page<total-1?'<a class="btn ghost" href="'+base+'/'+(page+1)+'">Next</a>':'')+'</nav><details class="panel reader-source"><summary>Colophon &amp; source</summary><p>'+esc(w.author+'. '+w.title+'. '+editionLabel(e)+'. '+e.source)+'.</p><p>'+esc(e.rights)+'</p>'+formattingNote(e)+(e.autoLayout?'<p class="small">'+esc(e.autoLayout.label||AUTO_LABEL)+'</p>':'')+'<p><a download href="'+esc(creditedTxt(e))+'">Download TXT</a> · '+link(e.source,'Original edition')+'</p>'+(fmHTML?'<details class="pg-front"><summary>Source front matter</summary>'+fmHTML+'</details>':'')+'</details>','library');
  document.title=w.title+' · Reading · Bibliotheca Catholica';
  DOCK.here=(function(){if(!mapped||mapped.edition!==e.id)return null;var at=anchor!=null?Number(anchor):page*size,k=null;mapped.i.forEach(function(x,j){if(x[3]<=Math.max(at,mapped.i[0][3]))k=j});return k})();listenDock(w);if(DOCK.along)DOCK.along();var lb=document.getElementById('reader-listen');if(lb)lb.onclick=function(){if(!DOCK.el)return;var t=DOCK.el.querySelector('.ld-toggle');if(!DOCK.el.classList.contains('open'))t.click();var a=DOCK.el.querySelector('.ld-rec')||t;a.focus()};
  if(anchor!=null){var target=document.getElementById('reading-p-'+Number(anchor));if(target)target.scrollIntoView({block:'start'})}
  try{localStorage.setItem(key,String(page))}catch(err){}
  document.getElementById('reader-part').onchange=function(ev){location.hash=base+'/'+ev.target.value};
  (function(){var box=document.getElementById('reader-breaks'),art=document.getElementById('reading-text');if(!box||!art)return;try{box.checked=localStorage.getItem('bc:reader-breaks')==='1'}catch(err){}function apply(){art.classList.toggle('orig-breaks',box.checked);try{localStorage.setItem('bc:reader-breaks',box.checked?'1':'0')}catch(err){}}box.onchange=apply;apply()})();
  if(PAR)(function(){var box=document.getElementById('reader-latin'),art=document.getElementById('reading-text'),key2='bc:reader-latin';if(!box||!art)return;
   // Layers shown beside the English: the original (PAR.latin, pairs PAR.pairs) and any more (PAR.more[i]: key, lang, label, path, pairs), each with its own switch, so a second or third language can stack on the same English blocks.
   // Each paired English block keeps its own <p id="reading-p-N"> and text; each layer's passage is added as a sibling after it.
   var layers=[{box:box,meta:PAR.latin,pairs:PAR.pairs,heads:PAR.heads,text:null,lang:PAR.latin.lang||'la',skey:key2}].concat((PAR.more||[]).map(function(m){return {box:document.getElementById('reader-more-'+m.key),meta:m,pairs:m.pairs,heads:m.heads,text:null,lang:m.lang||'und',skey:'bc:reader-more-'+m.key}})).filter(function(L){return L.box&&L.pairs});
   var LN={la:'Latin',fr:'French',it:'Italian',es:'Spanish',de:'German',grc:'Greek',he:'Hebrew',pt:'Portuguese'};
   // Reading = English alone. Academic = the original on the left page and the English on the right, passage by passage (one layer); on a phone each original passage sits just above its English. A title-like English block just before a pair joins it, so each chapter title sits over its own language.
   function titleLike(n){if(!n||!/^reading-p-/.test(n.id||'')||n.classList.contains('la-has'))return false;var t=(n.textContent||'').trim();if(!t||t.length>70)return false;if(n.classList.contains('reading-chapter')||n.classList.contains('reading-heading')||n.classList.contains('reading-title'))return true;return /^[IVXLCDM0-9]+\.?$/.test(t)||!/[a-z]/.test(t)||(t.split(/\s+/).length<=8&&!/[.,;:!?]$/.test(t))}
   var OPENS=/^[«“"'‘\s]*\p{L}/u,OPENSL=/^(\d+\.?\s+)?[«“"'‘\s]*\p{L}/u;
   // Each chapter opens with its own heading over its own language (a gold fleuron under each); a side with no heading of its own leaves a matching space.
   var AUTO={closed:false};
   function paint(){var on=layers.filter(function(L){return L.box.checked&&L.text}),one=on.length===1;art.classList.toggle('parallel',on.length>0);art.classList.toggle('academic',one);['cols-3','cols-4'].forEach(function(c){art.classList.remove(c)});if(on.length>1)art.classList.add('cols-'+Math.min(on.length+1,4));art.querySelectorAll('.la-line,.rt-cols,.rt-note,.acad-head').forEach(function(n){n.remove()});art.querySelectorAll('.la-has,.la-title,.acad-open').forEach(function(n){n.classList.remove('la-has','la-title','la-end','acad-open','ac-h')});
    var hint=document.getElementById('rt-view-hint'),mainOn=layers[0].box.checked;Array.prototype.forEach.call(document.querySelectorAll('.rt-view-btn'),function(b){b.setAttribute('aria-pressed',String((b.getAttribute('data-view')==='acad')===!!mainOn))});
    if(hint)hint.textContent=mainOn?(LN[layers[0].lang]||'The original')+' and English, passage by passage.':'English only, as a book.';
    if(PAR&&e.translation&&!e.translation.humanReviewed){var nt=document.createElement('p');nt.className='rt-note small';nt.setAttribute('role','note');nt.textContent=TR_LABEL;art.insertBefore(nt,art.firstChild)}
    // Academic gives the book the full width: the contents sidebar closes (the Contents button still opens it) and comes back when Reading returns.
    (function(){var body=document.body,tb=document.querySelector('.rb-toc'),wide=matchMedia('(min-width:1100px)').matches;if(!tb||!wide)return;if(one&&!body.classList.contains('toc-collapsed')&&!AUTO.closed){AUTO.closed=true;var prev=null;try{prev=localStorage.getItem('bc-toc-collapsed')}catch(err){}tb.click();try{if(prev===null)localStorage.removeItem('bc-toc-collapsed');else localStorage.setItem('bc-toc-collapsed',prev)}catch(err){}}else if(!one&&AUTO.closed){AUTO.closed=false;if(body.classList.contains('toc-collapsed'))tb.click()}})();
    if(one){var L=on[0],opened=false,nextOpen=false,lab=document.createElement('div');lab.className='rt-cols';lab.setAttribute('aria-hidden','true');lab.innerHTML='<span>'+esc((LN[L.lang]||'Original')+(L.meta.label?' · '+L.meta.label.replace(/^Bibliotheca Catholica edition, transcribed from /,''):''))+'</span><span>'+esc('English'+(e.label&&e.label.length<60?' · '+e.label:''))+'</span>';art.insertBefore(lab,art.firstChild);
     L.pairs.forEach(function(g){var ens=g[0],las=g[1];if(!las.length||las.some(function(i){return L.text[i]==null}))return;var els=ens.map(function(i){return document.getElementById('reading-p-'+i)}).filter(Boolean);if(!els.length)return;
      var first=els[0],hd=L.heads&&L.heads[las[0]],tl=titleLike(first.previousElementSibling)?first.previousElementSibling:null;
      if(hd||tl){var anchor=tl||first,h=document.createElement('div');h.className='acad-head';h.lang=L.lang;if(hd)h.textContent=hd;else h.setAttribute('aria-hidden','true');anchor.insertAdjacentElement('beforebegin',h);if(!tl){var pad=document.createElement('div');pad.className='acad-head acad-pad';pad.setAttribute('aria-hidden','true');anchor.insertAdjacentElement('beforebegin',pad)}else tl.classList.add('la-title');nextOpen=true;opened=true}
      els.forEach(function(n,k){n.classList.add('la-has');if(k===els.length-1)n.classList.add('la-end')});
      var p=document.createElement('p');p.className='la-line';p.setAttribute('data-col','1');p.lang=L.lang;p.style.gridRow='span '+els.length;
      p.innerHTML=las.map(function(i){return (L.heads&&L.heads[i]&&!hd?'<span class="la-head">'+esc(L.heads[i])+'</span>':'')+'<span class="la-sec" data-b="'+i+'">'+esc(L.text[i]).replace(/_([^_]+)_/g,'<em>$1</em>')+'</span>'}).join('');
      first.insertAdjacentElement('beforebegin',p);
      var ft=(first.textContent||'').trim(),ach=els.length===1&&las.length===1&&L.text[las[0]].length<=70&&ft.length<=70&&!/[a-z]/.test(ft);
      if(ach){p.classList.add('ac-h');first.classList.add('ac-h');nextOpen=true;opened=true;return}
      if((nextOpen||(!opened&&page===0))&&OPENSL.test(L.text[las[0]])&&OPENS.test(ft)){p.classList.add('acad-open');first.classList.add('acad-open');var dm=/^(\d+\.?\s+)?([«“"'‘]*)(\p{L})/u.exec(L.text[las[0]]),sec=p.querySelector('.la-sec');if(dm&&sec&&!sec.querySelector('em')){var rest=L.text[las[0]].slice(dm[0].length);sec.innerHTML=(dm[1]?'<span class="sn">'+esc(dm[1].trim())+'</span>':'')+esc(dm[2])+'<span class="dc">'+esc(dm[3])+'</span>'+esc(rest).replace(/_([^_]+)_/g,'<em>$1</em>');p.classList.add('has-dc')}}
      nextOpen=false;opened=true})}
    else on.map(function(L,k){return [L,k]}).reverse().forEach(function(lk){var L=lk[0],k=lk[1];L.pairs.forEach(function(g){var ens=g[0],las=g[1],en=document.getElementById('reading-p-'+ens[ens.length-1]);if(!en||!las.length||las.some(function(i){return L.text[i]==null}))return;en.classList.add('la-has');var p=document.createElement('p');p.className='la-line';p.setAttribute('data-col',String(k+2));p.lang=L.lang;p.innerHTML=las.map(function(i){return (L.heads&&L.heads[i]?'<span class="la-head">'+esc(L.heads[i])+'</span>':'')+'<span class="la-sec">'+esc(L.text[i]).replace(/_([^_]+)_/g,'<em>$1</em>')+'</span>'}).join('');en.insertAdjacentElement('afterend',p)})});if(window.BCClickMatch)window.BCClickMatch.after(art,one?on[0]:null,e)}
   function load(L){if(L.text)return Promise.resolve();return fetch(L.meta.path).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){L.text=splitText(t).map(function(b){return b.replace(/^\*\*\* START OF THE HOSTED TEXT \*\*\*\n/,'').replace(/^\*\*\* ?START OF THE (TRANSCRIPTION|HOSTED TEXT)[^\n]*\*\*\*[ \t]*(\n|$)/,'').replace(/\n\*\*\* END OF THE HOSTED TEXT \*\*\*$/,'')})})}
   function apply(L){return function(){try{localStorage.setItem(L.skey,L.box.checked?'1':'0')}catch(err){}if(L.box.checked)load(L).then(paint).catch(function(){L.box.checked=false;paint()});else paint()}}
   // Books open in Reading; the reader's last choice is remembered (bc:reader-latin). The original is always one switch away, and the translation label (rule 13) stays above both views.
   layers.forEach(function(L,k){var st=null;try{st=localStorage.getItem(L.skey)}catch(err){}L.box.checked=st==='1';L.box.onchange=apply(L);if(L.box.checked)load(L).then(paint).catch(function(){L.box.checked=false;paint()})});Array.prototype.forEach.call(document.querySelectorAll('.rt-view-btn'),function(b){b.onclick=function(){var want=b.getAttribute('data-view')==='acad';if(layers[0].box.checked===want)return;layers[0].box.checked=want;layers[0].box.onchange()}});paint();setTimeout(paint,500)})();
  var calmDone=false;try{calmDone=localStorage.getItem('bc:reader-calm')==='1'}catch(err){}
  [['reader-size','fontSize','px'],['reader-spacing','lineHeight','']].forEach(function(setting){var input=document.getElementById(setting[0]);try{var pref=localStorage.getItem('bc:'+setting[0]);if(!calmDone&&(pref==='22'||pref==='1.8'))pref=null;if(Array.from(input.options).some(function(o){return o.value===pref}))input.value=pref}catch(err){}function apply(){document.getElementById('reading-text').style[setting[1]]=input.value+setting[2];try{localStorage.setItem('bc:'+setting[0],input.value)}catch(err){}}input.onchange=apply;apply()});try{localStorage.setItem('bc:reader-calm','1')}catch(err){}
  document.getElementById('reader-find').onsubmit=function(event){
    event.preventDefault();
    var term=document.getElementById('reader-term').value.trim();
    var results=document.getElementById('reader-hits');
    if(term.length<2){results.textContent='Enter at least two characters.';return}
    var pattern=new RegExp(term.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'iu');
    var cards=[],count=0,headingIndex=-1;
    blocks.forEach(function(block,index){
      while(headingIndex+1<headings.length && headings[headingIndex+1].index<=index)headingIndex++;
      var match=pattern.exec(block);
      if(!match)return;
      count++;
      if(cards.length>=50)return;
      var start=Math.max(0,match.index-65),end=Math.min(block.length,match.index+match[0].length+100);
      var section=Math.floor(index/size);
      var label=headingIndex>=0?headings[headingIndex].title:'Section '+(section+1);
      cards.push('<li><a href="'+base+'/'+section+'/'+index+'"><strong>'+esc(label)+'</strong><span>'+
        (start?'…':'')+esc(block.slice(start,match.index))+'<mark>'+esc(match[0])+'</mark>'+
        esc(block.slice(match.index+match[0].length,end))+(end<block.length?'…':'')+'</span></a></li>');
    });
    results.innerHTML=count?'<p>'+count+' matching paragraph'+(count===1?'':'s')+(count>50?' · first 50 shown':'')+'</p><ol>'+cards.join('')+'</ol>':'<p>No matching passages. Try a shorter phrase or a different spelling.</p>';
  };
  if(gaOnce('open_text',w.id+'/'+e.id)){gaReset('open_text');gaOnce('open_text',w.id+'/'+e.id);gaReset('reader_section');track('open_text',{work_id:w.id,edition_id:e.id,text_source:'hosted'})}
  if(gaOnce('reader_section',w.id+'/'+e.id+'/'+page))track('reader_section',{work_id:w.id,edition_id:e.id,section_index:page,sections_total:total});
  if(window.BCReader)window.BCReader.enhance({w:w,e:e,blocks:blocks,size:size,total:total,page:page,base:base,headings:headings,anchor:anchor});
  // Paragraph links and citations (scripts/cite.js): one small control per paragraph; the reading-p-N anchors are unchanged.
  if(window.BCCite)window.BCCite.reader(document.getElementById('reading-text'),w,e);
  if(part==='find'){
    var input=document.getElementById('reader-term');
    input.closest('details').open=true;
    input.focus();
  }
 }).catch(function(){if(location.hash===requestedHash)render('<h1>The reading edition could not load</h1><p>Please try again, or '+link(e.source,'read at the source')+'.</p><a href="/work/'+w.id+'/">Edition details</a>','library')});
}
/* TEXT_PAGES (chapter maps) and EPUBS (download links) are 1.2 MB of script that only book pages and the reader use: they are not in the
   head of every page. A book page or reader opened from anywhere else loads them first (January 2, 2027); pages that already carry them run at once. */
function needBook(cb){var V=(window.SITE_COPY||{}).dataV||{},files=[['text-pages.js','TEXT_PAGES'],['epubs.js','EPUBS']].filter(function(f){return !window[f[1]]}),left=files.length,done=false;
 function go(){if(done)return;done=true;cb()}
 if(!left||typeof document==='undefined'||!document.createElement||!document.head){cb();return}
 files.forEach(function(f){var sc=document.createElement('script');sc.src='/data/'+f[0]+(V[f[0]]?'?v='+V[f[0]]:'');sc.onload=sc.onerror=function(){if(--left<=0)go()};document.head.appendChild(sc)})}
function whenBook(fn){return function(){var args=arguments,h=location.hash,self=this;needBook(function(){if(location.hash!==h)return;fn.apply(self,args)})}}
window.BCLibrary={recentlyAdded:recentlyAdded,isNew:isNew,listenDock:listenDock,closeDock:closeDock,textUrl:textUrl,fetchReadingText:fetchReadingText,listen:listen,audioFor:audioFor,listenEdition:function(id){return listen(LV.edition[id])},sampleLinks:sampleLinks,libraryLinks:libraryLinks,formatLinks:formatLinks,library:library,work:whenBook(work),read:whenBook(read),related:related,authorWorks:authorWorks,entries:C.works.map(function(w){return {type:'Selected work',t:w.title,s:w.author+' · '+w.category+' · '+w.tradition,h:'#/work/'+w.id,x:w.title+' '+w.author+' '+w.category+' '+(w.description||''),w:4}}).concat([{type:'Author',t:'C. S. Lewis',s:'Anglican · related Christian writer',h:'#/related',x:'C. S. Lewis cs lewis clive staples anglican apologetics',w:4}])};
})();
