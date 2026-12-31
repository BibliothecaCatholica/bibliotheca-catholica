// The "Spotted a mistake?" function (functions/api/mistake.js), against an in-memory stand-in for the KV store.
const test=require('node:test'),assert=require('node:assert'),path=require('node:path'),{pathToFileURL}=require('node:url');
const load=()=>import(pathToFileURL(path.join(__dirname,'../functions/api/mistake.js')).href);
const store=()=>{const m={};return {m,put:async(k,v,o)=>{m[k]={v,o}}}};
const post=(b,h)=>new Request('https://bibliothecacatholica.com/api/mistake',{method:'POST',headers:Object.assign({'Content-Type':'application/json'},h||{}),body:JSON.stringify(b)});
const OK={work:'manual-for-interior-souls',edition:'ia-x',title:'Manual',part:'Chapter 5',url:'https://bibliothecacatholica.com/work/x/ch/05/',words:'teh',fix:'the'};
test('keeps only the form fields, for 180 days',async()=>{const {handle}=await load(),s=store();
  const r=await handle(post(Object.assign({ip:'1.2.3.4',extra:'x'},OK),{'User-Agent':'secret'}),{},{store:s});
  assert.strictEqual(r.status,200);const k=Object.keys(s.m);assert.strictEqual(k.length,1);
  const rec=JSON.parse(s.m[k[0]].v);assert.strictEqual(s.m[k[0]].o.expirationTtl,180*24*3600);
  assert.deepStrictEqual(Object.keys(rec).sort(),['at','contact','edition','fix','label','part','title','url','words','work'].sort())});
test('no store answers 503; the trap keeps nothing; empty and foreign origin are refused',async()=>{const {handle}=await load(),s=store();
  assert.strictEqual((await handle(post(OK),{},{})).status,503);
  assert.strictEqual((await handle(post(Object.assign({site:'http://spam'},OK)),{},{store:s})).status,200);assert.strictEqual(Object.keys(s.m).length,0);
  assert.strictEqual((await handle(post({work:'a',fix:' '}),{},{store:s})).status,400);
  assert.strictEqual((await handle(post(OK,{'Sec-Fetch-Site':'cross-site'}),{},{store:s})).status,403)});
test('a page address outside our site is dropped',async()=>{const {handle}=await load(),s=store();
  await handle(post(Object.assign({},OK,{url:'https://evil.example/x'})),{},{store:s});assert.strictEqual(JSON.parse(Object.values(s.m)[0].v).url,'')});
