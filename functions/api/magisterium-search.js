/* /api/magisterium-search?q=<line>: the quote finder's "Powered by Magisterium AI" search (Cloudflare Pages Function).

   Why a function: the Magisterium AI API needs a secret key, and a key must never sit in a page or in this repository.
   The key is the Pages environment secret MAGISTERIUM_API_KEY (Settings > Variables and Secrets, production only). With no
   key this answers 503 and the quote finder simply shows nothing extra, so the site works unchanged until a key is added.

   What it sends: the pasted line only (never an IP address, cookie, or page address) to Magisterium AI's Search endpoint.
   What it returns: up to MAXRESULTS passages, unaltered, each with the source Magisterium AI gives. Text is never edited
   here (their terms: do not alter output without disclosure). Answers are cached for one hour (brief caching is allowed in
   writing by Magisterium AI); the cache holds search results, not who asked.

   Optional env: MAGISTERIUM_API_BASE (default https://www.magisterium.com/api/v1), MAGISTERIUM_NUM_RESULTS (default 5).
   The upstream response shape is read defensively in normalize(); check it once against a live key (see docs/MAGISTERIUM-SEARCH.md). */
var BASE='https://www.magisterium.com/api/v1',MAXRESULTS=5,MINQ=12,MAXQ=500,TTL=3600,TIMEOUT=8000;

function str(v){return typeof v==='string'?v.trim():''}
/* One upstream result -> {text, source, url}, or null when it has no passage. Field names are tried in order. */
function normalize(r){
  if(!r||typeof r!=='object')return null;
  var text=str(r.text)||str(r.content)||str(r.passage)||str(r.excerpt)||str(r.snippet);
  if(!text)return null;
  var c=r.citation||r.source||r.document||r.metadata||{},source='';
  if(typeof c==='string')source=c.trim();
  else if(c&&typeof c==='object'){
    var title=str(c.title)||str(c.work)||str(c.name)||str(c.document_title),author=str(c.author);
    source=[author,title].filter(Boolean).join(', ')||str(c.citation)||str(c.reference);
    if(!source)source=str(r.title)||str(r.source_title);
  }
  var url=str(r.url)||str(r.link)||(c&&typeof c==='object'&&(str(c.url)||str(c.link)))||'';
  if(url&&!/^https?:\/\//i.test(url))url='';
  return {text:text,source:source,url:url};
}
function results(body,max){
  var list=Array.isArray(body)?body:(body&&(body.results||body.data||body.passages||body.documents))||[];
  if(!Array.isArray(list))return [];
  return list.map(normalize).filter(Boolean).slice(0,max);
}
/* The shape of a response with every value removed: keys, types, array lengths, and string lengths only. For checking field names. */
function skeleton(v,d){
  d=d||0;
  if(v===null)return 'null';
  if(Array.isArray(v))return d>4?'[...]':{array:v.length,first:v.length?skeleton(v[0],d+1):null};
  if(typeof v==='object'){if(d>4)return '{...}';var o={};Object.keys(v).slice(0,30).forEach(function(k){o[k]=skeleton(v[k],d+1)});return o}
  if(typeof v==='string')return 'string('+v.length+')';
  return typeof v;
}
/* A best-effort daily cap on calls to Magisterium AI (default 80, under the free tier's 100). The count lives in the colo's cache,
   so it is per Cloudflare location, not global: a Cloudflare rate-limiting rule is the real guard against a flood. Searches that
   are answered from our own cache cost nothing and are not counted; ?shape=1 calls count like any search. */
async function take(cache,origin,cap){
  if(!cache)return true;
  var day=new Date().toISOString().slice(0,10),k=new Request(origin+'/api/magisterium-search/count/'+day),n=0,hit=await cache.match(k);
  if(hit){n=parseInt(await hit.text(),10)||0}
  if(n>=cap)return false;
  await cache.put(k,new Response(String(n+1),{headers:{'Cache-Control':'public, max-age=86400'}}));
  return true;
}
function json(status,obj,cache){
  return new Response(JSON.stringify(obj),{status:status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':cache||'no-store','X-Content-Type-Options':'nosniff'}});
}
/* The request handler with its dependencies injected, so tests can stand in for Magisterium AI and the cache. */
async function handle(request,env,deps){
  var fetchFn=(deps&&deps.fetch)||fetch,cache=deps&&deps.cache!==undefined?deps.cache:(typeof caches!=='undefined'?caches.default:null);
  if(request.method!=='GET')return json(405,{error:'method'});
  var site=request.headers.get('Sec-Fetch-Site');
  if(site&&site!=='same-origin'&&site!=='none')return json(403,{error:'origin'});
  var url=new URL(request.url);
  if(url.searchParams.get('status')==='1')return env&&env.MAGISTERIUM_API_KEY?json(200,{enabled:true}):json(503,{enabled:false});
  var q=(url.searchParams.get('q')||'').replace(/\s+/g,' ').trim();
  if(q.length<MINQ||q.length>MAXQ)return json(400,{error:'query'});
  if(!env||!env.MAGISTERIUM_API_KEY)return json(503,{error:'not_configured'});
  var key=new Request(url.origin+'/api/magisterium-search?q='+encodeURIComponent(q.toLowerCase()),{method:'GET'});
  var wantShape=url.searchParams.get('shape')==='1';
  var cap=parseInt(env.MAGISTERIUM_DAILY_CAP,10)||80;
  if(cache&&!wantShape){var hit=await cache.match(key);if(hit)return hit}
  var max=Math.min(10,Math.max(1,parseInt(env.MAGISTERIUM_NUM_RESULTS,10)||MAXRESULTS)),base=(env.MAGISTERIUM_API_BASE||BASE).replace(/\/+$/,'');
  if(!(await take(cache,url.origin,cap)))return json(429,{error:'busy'});
  var sent={query:q,numResults:max},up;
  try{
    up=await fetchFn(base+'/search',{method:'POST',headers:{'Authorization':'Bearer '+env.MAGISTERIUM_API_KEY,'Content-Type':'application/json','Accept':'application/json'},
      body:JSON.stringify(sent),signal:AbortSignal.timeout(TIMEOUT)});
  }catch(e){return json(502,{error:'upstream'})}
  if(up.status===429)return json(429,{error:'busy'});
  if(!up.ok)return json(502,{error:'upstream'});
  var data;try{data=await up.json()}catch(e){return json(502,{error:'upstream'})}
  if(url.searchParams.get('shape')==='1')return json(200,{upstreamStatus:up.status,sent:{method:'POST',path:'/search',bodyFields:Object.keys(sent)},shape:skeleton(data)});
  var list=results(data,max),res=json(200,{provider:'Magisterium AI',results:list},list.length?'public, max-age='+TTL:'no-store');
  if(!list.length)return res;  // an empty answer is never cached
  if(cache&&deps&&deps.waitUntil)deps.waitUntil(cache.put(key,res.clone()));else if(cache)await cache.put(key,res.clone());
  return res;
}
export async function onRequestGet(ctx){return handle(ctx.request,ctx.env,{waitUntil:function(p){ctx.waitUntil(p)}})}
export {handle,normalize,results};
