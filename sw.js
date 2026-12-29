/* Offline reading. Network first, always: an online reader gets exactly what the server sends, and each good
   same-site response (and each hosted text from texts.bibliothecacatholica.com) is kept so that pages and books
   already opened can be read again without a connection. Nothing is precached, analytics and audio are never
   touched, and the cache is trimmed to MAX entries. Books a reader chose to save (scripts/offline.js) live in their own cache, SAVED:
   it is never trimmed and never deleted here, and a saved file is refreshed whenever the network answers. To retire this worker, ship a sw.js that unregisters itself. */
var CACHE='bc-offline-v1',SAVED='bc-saved-v1',MAX=400,TEXTS='https://texts.bibliothecacatholica.com';
self.addEventListener('install',function(){self.skipWaiting()});
self.addEventListener('activate',function(ev){ev.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k.indexOf('bc-offline-')===0&&k!==CACHE}).map(function(k){return caches.delete(k)}))}).then(function(){return self.clients.claim()}))});
function wanted(req,url){
  if(req.method!=='GET'||req.headers.has('range'))return false;
  if(url.origin===TEXTS)return true;
  if(url.origin!==self.location.origin)return false;
  return !/^\/(downloads|data\/audio|pagefind|api)\//.test(url.pathname)&&!/\.(mp3|m4a|m4b|ogg|epub|pdf)$/i.test(url.pathname);
}
function trim(cache){return cache.keys().then(function(ks){if(ks.length<=MAX)return;return Promise.all(ks.slice(0,ks.length-MAX).map(function(k){return cache.delete(k)}))})}
function refreshSaved(req,copy){caches.open(SAVED).then(function(c){return c.match(req).then(function(hit){if(hit)return c.put(req,copy)})}).catch(function(){})}
function keep(req,res){if(!res||res.status!==200||(res.type!=='basic'&&res.type!=='cors'))return;refreshSaved(req,res.clone());var copy=res.clone();caches.open(CACHE).then(function(c){return c.put(req,copy).then(function(){return trim(c)})}).catch(function(){})}
self.addEventListener('fetch',function(ev){
  var req=ev.request,url;try{url=new URL(req.url)}catch(e){return}
  if(!wanted(req,url))return;
  ev.respondWith(fetch(req).then(function(res){keep(req,res);return res}).catch(function(){
    return caches.match(req).then(function(hit){
      if(hit)return hit;
      if(url.origin===self.location.origin)return caches.match(req,{ignoreSearch:true}).then(function(h2){
        if(h2)return h2;
        if(req.mode==='navigate')return caches.match('/').then(function(home){return home||Response.error()});
        return Response.error()});
      return Response.error()})}))});
