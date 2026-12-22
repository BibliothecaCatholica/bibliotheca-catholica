/* Save a whole book for offline (December 22, 2026). The reader (and the work page) offers "Save this book for offline": the text, its
   display layout files, the work page, and the site shell are kept in their own cache (bc-saved-v1) that sw.js never trims and never
   deletes, so ordinary browsing cannot push a saved book out. sw.js refreshes a saved file whenever the network answers, and this file
   re-checks saved books about twice a day, so a published correction reaches the saved copy. Audio, EPUB, and PDF are never saved.
   What is saved is listed in localStorage (bc-offline-books); the cache is the truth, and a listed book whose text is gone is dropped.
   Display only: nothing here touches the text, reader storage, or analytics. */
(function(){
'use strict';
var SAVED='bc-saved-v1',KEY='bc-offline-books',SHELL='__shell',RECHECK=12*3600*1000,ST={};
function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function load(){try{var m=JSON.parse(localStorage.getItem(KEY)||'{}');return m&&typeof m==='object'&&!Array.isArray(m)?m:{}}catch(err){return {}}}
function store(m){try{localStorage.setItem(KEY,JSON.stringify(m));return true}catch(err){return false}}
function secure(){return !!(window.caches&&'serviceWorker' in navigator&&(window.BC_PROD||/^(localhost|127\.0\.0\.1)$/.test(location.hostname)))}
function find(wid,eid){var C=window.LIBRARY_DATA;if(!C)return null;var w=C.works.find(function(x){return x.id===wid}),e=w&&w.editions.find(function(x){return x.id===eid});return e&&e.text?{w:w,e:e}:null}
function absolute(u){return new URL(u,location.origin+'/').href}
function textUrl(e){var C=window.LIBRARY_DATA||{},ta=C.textArchive;return ta&&ta.enabled?ta.baseUrl+encodeURIComponent(e.text.split('/').pop()):e.text}
function size(n){return n>=1048576?(n/1048576).toFixed(1)+' MB':Math.max(1,Math.round(n/1024))+' KB'}
function day(t){try{return new Date(t).toLocaleDateString(undefined,{year:'numeric',month:'short',day:'numeric'})}catch(err){return ''}}
function say(msg){var a=document.getElementById('bc-announce')||document.querySelector('[aria-live="polite"]');if(a)a.textContent=msg}

/* Fetch one file into the saved cache. Returns its size, or -1 when the server has no such file (an optional file). */
function grab(cache,url,plain){
 return fetch(url,{cache:'reload'}).then(function(r){
  var ct=String((r.headers&&r.headers.get&&r.headers.get('content-type'))||'');
  /* The archive host answers a file it lacks with its HTML index page and status 200: only text/plain counts as the text. */
  if(!r.ok||(plain&&!/^text\/plain\b/i.test(ct)))return -1;
  var copy=r.clone();
  return r.arrayBuffer().then(function(b){return cache.put(url,copy).then(function(){return b.byteLength})})});
}
/* The site shell: the entry page, its scripts and styles, and the fonts the styles name, so the reader opens with no network. */
function shellUrls(cache){
 return fetch('/',{cache:'reload'}).then(function(r){if(!r.ok)throw Error('shell');var copy=r.clone();return r.text().then(function(t){return cache.put(absolute('/'),copy).then(function(){return t})})}).then(function(html){
  var urls=[],m,re=/(?:src|href)="([^"#]+\.(?:js|css|woff2?)(?:\?[^"]*)?)"/g;
  while((m=re.exec(html))){var u;try{u=new URL(m[1],location.origin+'/')}catch(err){continue}if(u.origin===location.origin&&urls.indexOf(u.href)<0)urls.push(u.href)}
  var done=[absolute('/')],i=0;
  function next(){
   if(i>=urls.length)return Promise.resolve(done);
   var u=urls[i++];
   return fetch(u).then(function(r){
    if(!r.ok)return;var copy=r.clone(),isCss=/\.css(\?|$)/.test(u);
    return cache.put(u,copy).then(function(){done.push(u);if(!isCss)return;return r.text().then(function(css){var f,fr=/url\(["']?([^"')]+\.woff2?(?:\?[^"')]*)?)["']?\)/g;while((f=fr.exec(css))){var fu=new URL(f[1],u).href;if(urls.indexOf(fu)<0&&fu.indexOf(location.origin)===0)urls.push(fu)}})})
   }).catch(function(){}).then(next)}
  return next()});
}
function persistHint(){try{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist()}catch(err){}}

function paintAll(){
 var m=load();
 Array.prototype.forEach.call(document.querySelectorAll('.off-box'),function(el){
  var w=el.getAttribute('data-off-w'),ed=el.getAttribute('data-off-ed'),h=boxHtml(w,ed,m);
  if(el.getAttribute('data-sig')!==h){el.setAttribute('data-sig',h);el.innerHTML=h}});
 Array.prototype.forEach.call(document.querySelectorAll('[data-off-sum]'),function(el){
  var on=!!m[el.getAttribute('data-off-sum')],t=on?'Saved offline':'Offline';if(el.textContent!==t)el.textContent=t});
}
function boxHtml(w,ed,m){
 var s=ST[ed]||{},b=m[ed],id='data-off-w="'+esc(w)+'" data-off-ed="'+esc(ed)+'"';
 if(!secure())return '<p class="off-status">Saving a book for offline reading needs a browser that allows it, and it is not available in this one'+(window.caches?' (or in a private window)':'')+'. Books you have already opened may still open without a connection.</p>';
 if(s.busy)return '<p class="off-status" role="status">'+esc(s.msg||'Saving…')+'</p>';
 var err=s.err?'<p class="off-err" role="alert">'+esc(s.err)+'</p>':'';
 if(b)return '<p class="off-status"><b>Saved on this device</b> · '+esc(size(b.bytes))+' · '+esc(day(b.at))+'. It opens with no connection and updates itself when we correct the text.</p>'+err+'<button type="button" class="off-link" data-off-act="remove" '+id+'>Remove saved copy</button>';
 return err+'<p class="off-status">Keep this whole book on this device so it opens with no connection. Audio, EPUB, and PDF files are not included.</p>'+(navigator.onLine===false?'<p class="off-status muted">Connect to the internet to save it.</p>':'<button type="button" class="off-link" data-off-act="save" '+id+'>Save this book for offline</button>');
}
function setState(ed,o){ST[ed]=o||{};paintAll()}

function save(wid,eid){
 var f=find(wid,eid);if(!f||!secure()||(ST[eid]&&ST[eid].busy))return;
 var cache,added=[],bytes=0,started=Date.now(),gotText=false;
 setState(eid,{busy:true,msg:'Saving…'});
 /* A service worker must be in charge of the page so the saved files are served offline. */
 navigator.serviceWorker.ready.then(function(){return caches.open(SAVED)}).then(function(c){
  cache=c;
  var shell=load()[SHELL]?Promise.resolve(null):(setState(eid,{busy:true,msg:'Saving the reading room…'}),shellUrls(c));
  return shell}).then(function(sh){
  var m=load();if(sh)m[SHELL]={urls:sh,at:started};
  var tu=textUrl(f.e),files=[{u:absolute(tu),plain:tu!==f.e.text,text:true},{u:absolute('/data/auto-layout/'+encodeURIComponent(eid)+'.json')},{u:absolute('/data/parallel/'+encodeURIComponent(eid)+'.json')},{u:absolute('/work/'+wid+'/')}],i=0;
  if(tu!==f.e.text)files.push({u:absolute(f.e.text),plain:true,text:true,fallback:true});
  function next(){
   if(i>=files.length)return Promise.resolve();
   var x=files[i++];if(x.fallback&&gotText)return next();setState(eid,{busy:true,msg:'Saving '+(f.w.title)+'… '+i+' of '+files.length});
   return grab(cache,x.u,x.plain).then(function(n){
    if(n<0)return;
    added.push(x.u);bytes+=n;if(x.text)gotText=true}).catch(function(err){if(err&&err.name==='QuotaExceededError')throw err;if(x.text&&(x.fallback||!files[files.length-1].fallback))throw err}).then(next)}
  return next().then(function(){
   if(!gotText)throw Error('missing');
   m[eid]={w:wid,e:eid,title:f.w.title,author:f.w.author,at:Date.now(),checked:Date.now(),bytes:bytes,urls:added};
   if(!store(m))throw Object.assign(Error('storage'),{name:'QuotaExceededError'});
   persistHint();setState(eid,{});say('Saved '+f.w.title+' for offline reading.')})
 }).catch(function(err){
  var q=err&&(err.name==='QuotaExceededError'||/quota/i.test(String(err.message)));
  Promise.all(added.map(function(u){return cache?cache.delete(u):0})).catch(function(){});
  setState(eid,{err:q?'There is not enough storage on this device to save this book. Remove a saved book or free some space, then try again.':'The book could not be saved. Check your connection and try again.'})});
}
function dropShellIfUnused(m){
 var left=Object.keys(m).filter(function(k){return k!==SHELL});
 if(left.length||!m[SHELL])return Promise.resolve();
 var urls=m[SHELL].urls||[];delete m[SHELL];
 return caches.open(SAVED).then(function(c){return Promise.all(urls.map(function(u){return c.delete(u)}))}).catch(function(){});
}
function remove(eid){
 var m=load(),b=m[eid];if(!b)return;
 delete m[eid];store(m);
 var shared=function(u){return Object.keys(m).some(function(k){return k!==SHELL&&(m[k].urls||[]).indexOf(u)>=0})};
 caches.open(SAVED).then(function(c){return Promise.all((b.urls||[]).filter(function(u){return !shared(u)}).map(function(u){return c.delete(u)}))}).then(function(){return dropShellIfUnused(m)}).then(function(){store(m)}).catch(function(){}).then(function(){setState(eid,{});paintList();say('Removed '+b.title+' from offline storage.')});
}

/* The home page's short list of saved books. */
function row(){
 var m=load(),keys=Object.keys(m).filter(function(k){return k!==SHELL&&find(m[k].w,k)});
 if(!keys.length)return '';
 return '<section class="continue-reading off-saved" aria-labelledby="off-h"><div class="cr-head"><div><div class="eyebrow">On this device</div><h2 id="off-h">Saved for offline</h2></div></div><ul class="off-list">'+keys.map(function(k){var b=m[k];
  return '<li><a href="#/read/'+esc(b.w)+'/'+esc(k)+'"><b>'+esc(b.title)+'</b><span>'+esc(b.author)+'</span><span class="cr-pos">'+esc(size(b.bytes))+' · saved '+esc(day(b.at))+'</span></a><button type="button" class="off-link" data-off-act="remove" data-off-w="'+esc(b.w)+'" data-off-ed="'+esc(k)+'" aria-label="Remove '+esc(b.title)+' from offline storage">Remove</button></li>'}).join('')+'</ul><p class="small cr-note">These books open without a connection. Saved only in this browser; audio, EPUB, and PDF files are not included.</p></section>';
}
function paintList(){var el=document.querySelector('.off-saved');if(!el)return;var h=row();if(!h){el.remove();return}var t=document.createElement('div');t.innerHTML=h;el.replaceWith(t.firstChild)}

/* Quiet upkeep: forget a saved book the browser has cleared, and refresh the others (online only, at most twice a day). */
function upkeep(){
 if(!secure()||navigator.onLine===false)return;
 var m=load(),keys=Object.keys(m).filter(function(k){return k!==SHELL});if(!keys.length)return;
 if(navigator.connection&&navigator.connection.saveData)return;
 caches.open(SAVED).then(function(c){
  var chain=Promise.resolve(),changed=false;
  keys.forEach(function(k){chain=chain.then(function(){
   var b=m[k];
   return c.match(b.urls[0]).then(function(hit){
    if(!hit){delete m[k];changed=true;return}
    if(Date.now()-(b.checked||0)<RECHECK)return;
    return Promise.all(b.urls.map(function(u){return fetch(u,{cache:'no-cache'}).then(function(r){if(!r.ok||(u===b.urls[0]&&/text\/html/.test(r.headers.get('content-type')||'')))return;return c.put(u,r.clone())}).catch(function(){})})).then(function(){b.checked=Date.now();changed=true})})})});
  return chain.then(function(){if(changed){store(m);paintList();paintAll()}})}).catch(function(){});
}

document.addEventListener('click',function(ev){
 var b=ev.target.closest&&ev.target.closest('[data-off-act]');if(!b)return;
 var act=b.getAttribute('data-off-act'),w=b.getAttribute('data-off-w'),ed=b.getAttribute('data-off-ed');
 if(act==='save')save(w,ed);else if(act==='remove')remove(ed);
});
var pending=false,mo=window.MutationObserver&&new MutationObserver(function(){if(pending)return;pending=true;(window.requestAnimationFrame||setTimeout)(function(){pending=false;paintAll()})});
function start(){var main=document.getElementById('main');if(mo&&main)mo.observe(main,{childList:true,subtree:true});paintAll();setTimeout(upkeep,4000)}
window.addEventListener('online',paintAll);window.addEventListener('offline',paintAll);
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
window.BCOffline={row:row,save:save,remove:remove,paint:paintAll,saved:function(){return load()}};
})();
