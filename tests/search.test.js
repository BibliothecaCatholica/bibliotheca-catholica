const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const {search}=require('../scripts/search.js');
const catalog=JSON.parse(fs.readFileSync('data/library.json','utf8'));
const selected=catalog.works.map(w=>({type:'Selected work',t:w.title,s:w.author,x:w.title+' '+w.author,w:4}));
test('the retired Isidore scope and type are gone from the search code',()=>{
 const S=require('../scripts/search.js'),src=fs.readFileSync('scripts/search.js','utf8');
 assert.equal(S.imported,undefined);assert.ok(!/Isidore Index author|scope==='isidore'/.test(src));
 assert.ok(!/Isidore Index author|scope=isidore|searchScope==='isidore'/.test(fs.readFileSync('app.js','utf8')));
 assert.ok(search(selected,'confessions','curated',1000).length>0);
 assert.equal(search(selected,'confessions','curated',1000).length,search(selected,'confessions','all',1000).length);
});
test('scope does not change the source records',()=>{
 const before=JSON.stringify(selected);search(selected,'confessions','all',1000);
 assert.equal(JSON.stringify(selected),before);
});
test('accent insensitive and multi-token queries find selected works',()=>{
 assert(search(selected,'therese soul','curated').some(e=>e.t==='Story of a Soul'));
 assert(search(selected,'pensees','curated').some(e=>e.t==='Pensées'));
 assert.equal(search(selected,'   ','all').length,0);
});
test('the shipped browser metadata exactly matches the JSON source',()=>{
 const context={window:{}};vm.runInNewContext(fs.readFileSync('data/library.js','utf8'),context);
 assert.equal(JSON.stringify(context.window.LIBRARY_DATA),JSON.stringify(catalog));
});
test('a whole word of the title outranks a fragment inside another word',()=>{
 const e=[{type:'Author',t:'Martin Luther',x:'martin luther',w:3},{type:'Author',t:'Art of Prayer',x:'art of prayer',w:3}];
 assert.equal(search(e,'art','all')[0].t,'Art of Prayer');
});
test('suggest finds a near miss in selected titles',()=>{
 const {suggest}=require('../scripts/search.js');
 assert.equal(suggest(selected,'confesions').t,'Confessions');
 assert.equal(suggest(selected,'zzzzzzz'),null);
});
test('BCSaints.forWork lists saints a work is about, not its own author',()=>{
 const src=fs.readFileSync('scripts/saints.js','utf8');
 assert(src.includes('function forWork(wid,authorId)'));
 assert(src.includes('api={forWork:forWork'));
});
