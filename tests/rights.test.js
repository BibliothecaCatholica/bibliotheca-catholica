/* v16 rights badges: only hostable statuses offer files; a reading-room edition maps to its basis. The Isidore Index record tests were removed with the Index (December 2026). */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const RT=require('../scripts/rights.js');
const lib=JSON.parse(fs.readFileSync('data/library.json','utf8'));
test('only the first three statuses are hostable',()=>{
 assert.deepEqual(RT.ORDER.filter(RT.hostable),['public_domain_us','open_license','permission_granted']);
 assert.equal(RT.hostable('link_only'),false);assert.equal(RT.hostable('unknown'),false);assert.equal(RT.hostable('nonsense'),false)});
test('every hosted reading-room edition maps to public domain (US), or open license for a translation of ours or a modern open-access book; external editions are link only',()=>{
 let n=0;for(const w of lib.works)for(const e of w.editions){const x=RT.edition(e);
  if(e.text){n++;assert.equal(x.status,(e.translation||e.rightsBasis==='open-license')?'open_license':'public_domain_us',e.id);
   if(e.translation)assert.equal(RT.edition(w.editions.find(o=>o.id===e.translation.of)).status,'public_domain_us',e.id)}else if(e.access==='reference')assert.equal(x,null);else assert.equal(x.status,'link_only',e.id)}
 assert(n>=50)});
test('rights.js no longer carries the Isidore record lookup or a data loader',()=>{
 for(const k of ['resolve','record','load','line'])assert.equal(RT[k],undefined,k);
 assert.ok(!fs.existsSync('data/rights.js'));assert.ok(!/RIGHTS_DATA|rights\.js/.test(fs.readFileSync('scripts/rights.js','utf8').replace(/\/\*[\s\S]*?\*\//g,'')))});
test('badges are calm and accessible: a link to #/rights with evidence and checked date in the title',()=>{
 const e=lib.works.flatMap(w=>w.editions).find(x=>x.text&&RT.edition(x)&&RT.edition(x).status==='public_domain_us');
 const h=RT.badge(RT.edition(e));assert.match(h,/href="#\/rights"/);assert.match(h,/title="Public domain \(US\)\. .+ Checked \d{4}-\d{2}-\d{2}\. Not legal advice\."/);assert(!/!|warning|illegal|pirat/i.test(h))});
