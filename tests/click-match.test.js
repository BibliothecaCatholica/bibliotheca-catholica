const test=require('node:test'),assert=require('node:assert/strict');
const cm=require('../scripts/click-match.js');

test('norm spells Latin the way the word list keys it',()=>{
 assert.equal(cm.norm('Cœlum'),'coelum');assert.equal(cm.norm('sapientiæ'),'sapientiae');
 assert.equal(cm.norm('Jesus'),'iesus');assert.equal(cm.norm('vivit'),'uiuit');assert.equal(cm.norm('hæc'),'haec');
});
test('mapOffsets lines raw text up with the text the page shows',()=>{
 const raw='1. Magnus es, _Domine_, et\nlaudabilis.',shown='1.Magnus es, Domine, et laudabilis.';
 const m=cm.mapOffsets(raw,shown);assert.ok(m);
 assert.equal(shown.slice(m[raw.indexOf('Magnus')],m[raw.indexOf('Magnus')]+6),'Magnus');
 assert.equal(shown.slice(m[raw.indexOf('Domine')],m[raw.indexOf('Domine')+6]),'Domine');
 assert.equal(m[raw.length],shown.length);
});
test('mapOffsets refuses texts that do not match',()=>{
 assert.equal(cm.mapOffsets('Magnus es','Parvus es'),null);
});
test('wordAt finds the Latin word under the pointer, ligatures included',()=>{
 const t='Tu excitas, ut laudare te delectet; quia fecisti nos ad te, sapientiæ tuæ.';
 assert.equal(cm.wordAt(t,3),'excitas');assert.equal(cm.wordAt(t,t.indexOf('sapientiæ')+7),'sapientiæ');
 assert.equal(cm.wordAt(t,10),'excitas');assert.equal(cm.wordAt('a , b',2),'');
});
test('describeWord groups parsings under one headword and keeps at most three',()=>{
 const rows=cm.describeWord([['primus','adjective','genitive singular masculine','first'],['primus','adjective','nominative plural masculine','first'],['unus','numeral','genitive singular masculine','one'],['a','noun','x','1'],['b','noun','x','2']]);
 assert.equal(rows.length,3);assert.deepEqual(rows[0].parsings,['genitive singular masculine','nominative plural masculine']);
});
test('shortGloss cuts at a sense boundary',()=>{
 assert.equal(cm.shortGloss('make, build; create; do',12),'make, build …');
 assert.equal(cm.shortGloss('|short',20),'short');
});
