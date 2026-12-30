/* Open a Bible verse (December 30, 2026): the Study Desk's Scripture form, now in Search and pointing at our own Douay-Rheims. */
const test=require('node:test'),assert=require('node:assert'),fs=require('fs');
const V=require('../scripts/verse.js'),IDX=JSON.parse(fs.readFileSync('data/bible-index.json','utf8'));
const one=t=>{const r=V.lookup(IDX,t);assert.ok(r.results&&r.results.length,t);return r.results[0]};
test('every book and chapter in the index is a page we host',()=>{
 assert.equal(IDX.length,73);
 for(const b of IDX)for(const [n,slug] of b.c)assert.ok(fs.existsSync('work/'+b.id+'/ch/'+slug+'/index.html'),b.id+' '+n);
});
test('Daniel 13 and 14 (Susanna, Bel and the Dragon) open our own chapters',()=>{
 assert.equal(one('Daniel 13').href,'/work/prophecy-of-daniel-douay-rheims/ch/13-chapter-13/');
 assert.equal(one('dan 14:5-7').href,'/work/prophecy-of-daniel-douay-rheims/ch/14-chapter-14/#v5');
});
test('common names and numbered books',()=>{
 assert.equal(one('John 3:16').href,'/work/gospel-of-john-douay-rheims/ch/03-chapter-3/#v16');
 assert.equal(one('1 Cor 13:4-7').id,'corinthians-1-douay-rheims');assert.equal(one('i cor 13').id,'corinthians-1-douay-rheims');
 assert.equal(one('1st John 4').id,'john-1-douay-rheims');assert.equal(one('Song of Songs 2:4').id,'canticle-of-canticles-douay-rheims');
 assert.equal(one('Revelation 22').id,'apocalypse-douay-rheims');assert.equal(one('Isaiah 7:14').id,'prophecy-of-isaias-douay-rheims');
 assert.equal(one('Tobit 2').id,'book-of-tobias-douay-rheims');assert.equal(one('Matt 5.3').href,'/work/gospel-of-matthew-douay-rheims/ch/05-chapter-5/#v3');
});
test('Kings is numbered differently in modern Bibles: both books are offered',()=>{
 const r=V.lookup(IDX,'1 Kings 3').results;assert.deepEqual(r.map(x=>x.id).sort(),['first-book-of-kings-douay-rheims','third-book-of-kings-douay-rheims']);
});
test('a missing book or chapter says so, in plain words',()=>{
 assert.match(V.lookup(IDX,'Zzz 1').error,/No book called/);assert.match(V.lookup(IDX,'Gen 99').results[0].error,/50 chapters/);assert.ok(V.lookup(IDX,'!!').error);
});
