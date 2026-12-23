const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
// updateMeta() in app.js writes the runtime meta description. Defects seen on the live site (December 22, 2026): the scraped text glued the
// author's name to a work's summary, picked up a footnote on saint pages, and ended /library/ with its link text. bootDesc() and
// trimTail() are the two fixes; both are one-line functions in app.js.
const app=fs.readFileSync('app.js','utf8');
const src=['bootDesc','trimTail'].map(n=>{const m=app.match(new RegExp('^function '+n+'\\(.*$','m'));assert(m,n+'() is defined on one line in app.js');return m[0]}).join('\n');
const ctx={};vm.runInNewContext(src+';this.bootDesc=bootDesc;this.trimTail=trimTail;',ctx);
const STATIC='Confessions by Augustine of Hippo: Augustine looks back on his conversion and examines memory, desire, time, and Genesis.';
test('a pre-rendered page opened at its own path keeps the description its HTML carries',()=>{
 assert.equal(ctx.bootDesc('','work/confessions',STATIC),STATIC);
 assert.equal(ctx.bootDesc('#credits','credits',STATIC),STATIC);          // an in-page fragment is still the same page
 assert.equal(ctx.bootDesc('#/authors','work/confessions',STATIC),'');    // an app route scrapes its own text
 assert.equal(ctx.bootDesc('','',STATIC),'');                              // the home page has its own copy
 assert.equal(ctx.bootDesc('','saints/agnes-of-rome','short'),'');         // too short to be a description
});
test('a sentence that ends in a link loses the link text',()=>{
 const t='Classic Catholic books to read here, with their sources and every other way to read them. Choose a reading path';
 assert.equal(ctx.trimTail(t,'Choose a reading path'),'Classic Catholic books to read here, with their sources and every other way to read them.');
 assert.equal(ctx.trimTail('Augustine of Hippo','Augustine of Hippo'),'Augustine of Hippo');   // a bare link is kept
 assert.equal(ctx.trimTail('Read the Summa and Contra Gentiles','Contra Gentiles'),'Read the Summa and Contra Gentiles'); // inline link mid-sentence
});
