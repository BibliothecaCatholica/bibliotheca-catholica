// Shareable filter state on /library/ (December 22, 2026): q, topic, format, hosted, and sort live in the query string.
const test=require('node:test'),assert=require('node:assert'),fs=require('fs'),vm=require('vm');
const src=fs.readFileSync('scripts/library.js','utf8');
const a=src.indexOf('var LQ=['),b=src.indexOf('function lfWrite');
assert(a>0&&b>a,'URL state helpers are in scripts/library.js');
const ctx={URLSearchParams};vm.runInNewContext(src.slice(a,b)+';this.from=lfFromUrl;this.to=lfToSearch;',ctx);
test('state round-trips through the query string',()=>{
 const st={q:'city of god',topic:'Church Fathers',format:'Online',sort:'title',readable:true};
 const s=ctx.to(st,'');assert.equal(s,'?q=city+of+god&topic=Church+Fathers&format=Online&hosted=1&sort=title');
 assert.deepEqual({...ctx.from(s)},st);
});
test('defaults leave the URL clean and other parameters (utm_) stay',()=>{
 assert.equal(ctx.to({q:' ',topic:'',format:'',sort:'curated',readable:false},''),'');
 assert.equal(ctx.to({q:'',topic:'',format:'',sort:'curated',readable:false},'?utm_source=x&topic=Art&sort=title'),'?utm_source=x');
 assert.equal(ctx.to({q:'',topic:'Art',format:'',sort:'curated',readable:false},'?utm_source=x'),'?utm_source=x&topic=Art');
});
test('restoring ignores nothing it should read and caps q',()=>{
 assert.equal(ctx.from('?hosted=0').readable,undefined);
 assert.equal(ctx.from('?q='+'a'.repeat(500)).q.length,200);
 assert.deepEqual({...ctx.from('')},{});
});
test('the filter query never reaches page_location or page_path',()=>{
 const A=require('../scripts/analytics.js');
 const loc=A.pageLocation('/library/',A.landingSearch('?q=secret&topic=Art&hosted=1&sort=title&utm_source=x',''));
 assert.equal(loc,'https://bibliothecacatholica.com/library/?utm_source=x');
 assert.equal(A.pagePath('','library'),'/library/');
});
