// The quote finder's Magisterium AI search function (functions/api/magisterium-search.js), against a stand-in for Magisterium AI.
const test=require('node:test'),assert=require('node:assert'),path=require('node:path'),{pathToFileURL}=require('node:url');
const load=()=>import(pathToFileURL(path.join(__dirname,'../functions/api/magisterium-search.js')).href);
const req=(q,h)=>new Request('https://bibliothecacatholica.com/api/magisterium-search?q='+encodeURIComponent(q),{headers:h||{}});
const LINE='Love, and do what you will';
const standIn=(body,status,calls)=>async(u,o)=>{(calls||[]).push({u:u,o:o});return new Response(JSON.stringify(body),{status:status||200})};
const memCache=()=>{const m={};return {m,match:async k=>m[k.url]?m[k.url].clone():undefined,put:async(k,r)=>{m[k.url]=r}}};

test('without a key it answers 503 and calls nobody',async()=>{
  const {handle}=await load(),calls=[];
  const r=await handle(req(LINE),{}, {fetch:standIn({},200,calls),cache:null});
  assert.strictEqual(r.status,503);assert.strictEqual(calls.length,0);
});
test('a short, long, or cross-site request is refused before any call',async()=>{
  const {handle}=await load(),calls=[],d={fetch:standIn({},200,calls),cache:null},env={MAGISTERIUM_API_KEY:'k'};
  assert.strictEqual((await handle(req('short'),env,d)).status,400);
  assert.strictEqual((await handle(req('x'.repeat(501)),env,d)).status,400);
  assert.strictEqual((await handle(req(LINE,{'Sec-Fetch-Site':'cross-site'}),env,d)).status,403);
  assert.strictEqual(calls.length,0);
});
test('it sends only the line, with the key in the header, and returns passages unaltered',async()=>{
  const {handle}=await load(),calls=[];
  const body={results:[{text:'  Dilige et quod vis fac.  ',citation:{author:'Augustine',title:'Homilies on 1 John, 7'},url:'https://example.org/a'},{content:'Second passage',source:'Council of Trent'},{foo:1}]};
  const r=await handle(req('  '+LINE+' '),{MAGISTERIUM_API_KEY:'secret-key'},{fetch:standIn(body,200,calls),cache:null});
  const j=await r.json();
  assert.strictEqual(r.status,200);assert.strictEqual(j.provider,'Magisterium AI');
  assert.deepStrictEqual(j.results,[{text:'Dilige et quod vis fac.',source:'Augustine, Homilies on 1 John, 7',url:'https://example.org/a'},{text:'Second passage',source:'Council of Trent',url:''}]);
  assert.strictEqual(calls.length,1);assert.match(calls[0].u,/\/search$/);
  assert.strictEqual(calls[0].o.headers.Authorization,'Bearer secret-key');
  assert.deepStrictEqual(JSON.parse(calls[0].o.body),{query:LINE,numResults:5});
  assert.ok(!JSON.stringify(j).includes('secret-key'));
});
test('the same line is answered from the cache the second time',async()=>{
  const {handle}=await load(),calls=[],cache=memCache(),d={fetch:standIn({results:[{text:'x passage'}]},200,calls),cache},env={MAGISTERIUM_API_KEY:'k'};
  await handle(req(LINE),env,d);const r2=await handle(req(LINE.toUpperCase()),env,d);
  assert.strictEqual(calls.length,1);assert.strictEqual((await r2.json()).results.length,1);
});
test('upstream trouble gives a plain error and is never cached',async()=>{
  const {handle}=await load(),cache=memCache(),env={MAGISTERIUM_API_KEY:'k'};
  assert.strictEqual((await handle(req(LINE),env,{fetch:standIn({},500),cache})).status,502);
  assert.strictEqual((await handle(req(LINE),env,{fetch:standIn({},429),cache})).status,429);
  assert.strictEqual((await handle(req(LINE),env,{fetch:async()=>{throw new Error('down')},cache})).status,502);
  assert.deepStrictEqual(Object.keys(cache.m),[]);
});
test('a link that is not http(s) is dropped',async()=>{
  const {normalize}=await load();
  assert.strictEqual(normalize({text:'t',url:'javascript:alert(1)'}).url,'');
});
test('the client shows each passage escaped, with its source, and only http links',()=>{
  const Q=require('../scripts/quote-finder.js');
  const h=Q.magHtml([{text:'A <b>passage</b> & more',source:'Augustine, Homilies',url:'https://example.org/a?x=1&y=2'},{text:'Plain',source:'',url:''}]);
  assert.ok(!h.includes('<b>'));assert.ok(h.includes('&lt;b&gt;passage&lt;/b&gt; &amp; more'));
  assert.ok(h.includes('href="https://example.org/a?x=1&amp;y=2"'));assert.ok(h.includes('rel="noopener"'));
  assert.strictEqual((h.match(/<li /g)||[]).length,2);
});
test('the status check says on only when a key is set, and calls nobody',async()=>{
  const {handle}=await load(),calls=[],d={fetch:standIn({},200,calls),cache:null};
  const q=new Request('https://bibliothecacatholica.com/api/magisterium-search?status=1');
  assert.strictEqual((await handle(q,{},d)).status,503);
  assert.strictEqual((await handle(q,{MAGISTERIUM_API_KEY:'k'},d)).status,200);
  assert.strictEqual(calls.length,0);
});
test('an unexpected response shape gives no passages, never an error page or a broken list',async()=>{
  const {handle}=await load(),env={MAGISTERIUM_API_KEY:'k'};
  for(const body of [null,'text',42,{},{results:'nope'},{results:[null,1,'x',{foo:'bar'}]},{error:{message:'quota'}},[{}]]){
    const r=await handle(req(LINE),env,{fetch:standIn(body),cache:null});
    assert.strictEqual(r.status,200);assert.deepStrictEqual((await r.json()).results,[]);
  }
  const bad=await handle(req(LINE),env,{fetch:async()=>new Response('<html>oops</html>',{status:200}),cache:null});
  assert.strictEqual(bad.status,502);
});
test('?shape=1 returns the response skeleton with no text in it',async()=>{
  const {handle}=await load();
  const r=await handle(new Request('https://bibliothecacatholica.com/api/magisterium-search?q='+encodeURIComponent(LINE)+'&shape=1'),{MAGISTERIUM_API_KEY:'k'},{fetch:standIn({data:[{content:'secret words',meta:{title:'T'}}]}),cache:memCache()});
  const j=await r.json(),s=JSON.stringify(j);
  assert.strictEqual(r.status,200);assert.ok(!s.includes('secret words'));assert.ok(s.includes('string(12)'));assert.ok(s.includes('"data"'));
});
