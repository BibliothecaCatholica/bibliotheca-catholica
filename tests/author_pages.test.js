/* Phase A item 2: app.js auIntro() gives the same intro as the static author pages (tools/author_pages.py intro()),
   for every author with no hosted work, and those authors never show the Wikipedia excerpt in the app. */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
function fn(src,name){const i=src.indexOf('function '+name+'(');assert(i>=0,name);let d=0,q=null;
 for(let j=src.indexOf('{',i);j<src.length;j++){const c=src[j];
  if(q){if(c==='\\')j++;else if(c===q)q=null;continue}
  if(c==="'"||c==='"')q=c;else if(c==='{')d++;else if(c==='}'&&--d===0)return src.slice(i,j+1)}}
const APP=fs.readFileSync('app.js','utf8');
const jsvar=(f)=>{const s=fs.readFileSync(f,'utf8');return JSON.parse(s.slice(s.indexOf('=')+1).trim().replace(/;$/,''))};
const hub=JSON.parse(fs.readFileSync('data/catholic-hub.json','utf8'));
const lib=JSON.parse(fs.readFileSync('data/library.json','utf8'));
const flags=JSON.parse(fs.readFileSync('data/editorial-flags.json','utf8'));
const GD=jsvar('data/guide.js');
const ctx={window:{LIBRARY_DATA:lib}};vm.createContext(ctx);
vm.runInContext([/var AU_ROLE=\{[^\n]*\};/.exec(APP)[0],...['auHosted','auOxford','auIntro'].map(n=>fn(APP,n))].join('\n'),ctx);
const unesc=s=>s.replace(/&#x27;/g,"'").replace(/&quot;/g,'"').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
const ERA={};hub.eras.forEach(e=>{ERA[e.id]=e.label});
const skip=new Set((flags.hubAuthors||[]).concat(JSON.parse(fs.readFileSync('data/authors-folded.json','utf8')).ids));  // folded pages (December 31, 2026) have no page to compare
const noHosted=hub.authors.filter(a=>!skip.has(a.id)&&!ctx.auHosted(a.id));
test('335 authors have no hosted work; 69 do (January 2, 2027: Joris-Karl Huysmans hosted; Mother Mary Loyola and Francois Mauriac hosted; December 31, 2026: 72 pages folded into the Authors page, 26 hosted books got their authorId; December 31, 2026: Lemius, Guiney and one more author hosted from the passing reads; Henry Suso hosted; December 29, 2026: Catherine of Genoa, Anne Catherine Emmerich and Louis of Granada hosted; December 28, 2026: Scheeben hosted; December 23, 2026: six rebuilt reads hosted, Fulton Sheen moved one author to hosted; easy-wins Tier 2 batch A (Newman), 2026-12-22; easy-wins batch 2, 2026-12-21; Leo XIII and Bonaventure, 2026-12-21; Eusebius, 2026-12-21; Knox added 2026-11-15; Maurice Baring, C, 2026-11-20; Prudentius and Jerome, 2026-11-21; Anselm, 2026-12-11; three more authors, 2026-12-19; six saints whose hosted books gained their author link, 2026-12-20)',()=>{assert.equal(noHosted.length,335)});
test('auIntro() matches the static intro on every page without a hosted work',()=>{
 for(const a of noHosted){
  const html=fs.readFileSync('author/'+a.id+'/index.html','utf8');
  const m=/<p class="au-intro">([^<]*)<\/p>/.exec(html);assert(m,a.id);
  const js=ctx.auIntro(a,ERA[a.era]||'',GD.editions.filter(e=>e.aid===a.id).length,a.works.filter(w=>w.url).length);
  assert.equal(js,unesc(m[1]),a.id)}});
test('the four rebuilt pages carry hand-written intros',()=>{
 for(const id of ['trent-horn','thomas-e-woods','warren-h-carroll','scott-hahn']){
  const a=hub.authors.find(x=>x.id===id);assert(a.intro&&a.intro.length>120,id);assert(!/—/.test(a.intro),id)}});
test('the app shows the intro, not the Wikipedia excerpt, for authors with no hosted work',()=>{
 assert.match(APP,/\(!auHosted\(a\.id\)\?'<p class="au-intro" id="au-intro">'\+esc\(a\.intro\|\|''\)\+'<\/p>'\+auBooks\(a\):a\.extract\?/)});
