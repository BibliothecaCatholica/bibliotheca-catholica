/* POST /api/mistake: the "Spotted a mistake?" form (Cloudflare Pages Function).

   A reader reports a slip in a hosted text without an account. The page sends what the form holds: the work, the edition,
   the part, the page address, the words as they stand, what they should say, and a contact line only if the reader typed one.
   Nothing else is read from the request: no IP address, cookie, user agent or referrer is stored.
   Where it goes: the Pages KV binding MISTAKES (Settings > Functions > KV bindings), each report kept 180 days then deleted by
   Cloudflare itself (expirationTtl). With no binding this answers 503 and the form says it did not send, so the site is
   unchanged until the store exists. A person checks every report against the scan before any hosted word changes.
   A hidden field ("site") is a trap for form-filling bots; a real reader never fills it. A Cloudflare rate-limiting rule on
   this path is the real guard against a flood (see docs/MISTAKE-REPORTS.md). */
var TTL=180*24*3600,LIM={work:80,edition:80,title:200,part:300,label:300,url:400,words:600,fix:1200,contact:200};

function clip(v,n){return typeof v==='string'?v.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g,'').trim().slice(0,n):''}
function json(status,obj){return new Response(JSON.stringify(obj),{status:status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}})}
/* The request handler with its dependencies injected, so tests can stand in for the store. */
async function handle(request,env,deps){
  if(request.method!=='POST')return json(405,{error:'method'});
  var site=request.headers.get('Sec-Fetch-Site');
  if(site&&site!=='same-origin')return json(403,{error:'origin'});
  var ct=request.headers.get('Content-Type')||'';
  if(ct.indexOf('application/json')!==0)return json(415,{error:'type'});
  var raw=await request.text();
  if(raw.length>6000)return json(413,{error:'size'});
  var b;try{b=JSON.parse(raw)}catch(e){return json(400,{error:'json'})}
  if(!b||typeof b!=='object')return json(400,{error:'json'});
  if(typeof b.site==='string'&&b.site.trim())return json(200,{ok:true});  /* the trap: look accepted, keep nothing */
  var rec={};Object.keys(LIM).forEach(function(k){rec[k]=clip(b[k],LIM[k])});
  if(!rec.fix||!rec.work)return json(400,{error:'empty'});
  if(rec.url&&!/^https:\/\/(www\.)?bibliothecacatholica\.com\//.test(rec.url)&&!/^http:\/\/localhost[:\/]/.test(rec.url))rec.url='';
  var store=(deps&&deps.store)||(env&&env.MISTAKES);
  if(!store)return json(503,{error:'store'});
  var now=(deps&&deps.now)||new Date().toISOString(),id=now+'-'+Math.random().toString(36).slice(2,8);
  rec.at=now;
  await store.put('m:'+id,JSON.stringify(rec),{expirationTtl:TTL});
  return json(200,{ok:true});
}
export async function onRequest(context){return handle(context.request,context.env)}
export {handle};
