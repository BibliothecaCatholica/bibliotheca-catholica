/* Edition guides offer the copy we host, and tying one never adds a print pick to a work page. */
const test=require('node:test'),assert=require('node:assert'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const guides=require('../scripts/guides.js'),root=path.join(__dirname,'..');
function load(file,name){const ctx={window:{}};vm.runInNewContext(fs.readFileSync(path.join(root,file),'utf8'),ctx);return ctx.window[name]}
const data=load('data/guide.js','GUIDE_DATA'),catalog=JSON.parse(fs.readFileSync(path.join(root,'data/library.json'),'utf8')).works;
const hosted=w=>w.editions.some(e=>e.text);

/* The same book under the guide's name. A new guide or hosted work that matches must be tied or listed here. */
const HOSTED={confessions:['confessions'],cityofgod:['city-of-god'],summa:['summa-theologiae'],apfathers:['apostolic-fathers'],
 devout:['introduction-to-the-devout-life'],johncross:['dark-night-of-the-soul','ascent-of-mount-carmel'],teresa:['interior-castle'],
 spiritualcombat:['spiritual-combat'],truedevotion:['true-devotion-to-the-blessed-virgin']};

test('every guide whose work we host offers the hosted copy',()=>{
 const byId=Object.fromEntries(data.editions.map(e=>[e.id,e]));
 for(const [id,works] of Object.entries(HOSTED)){
  const offered=guides.works(byId[id],catalog).filter(hosted).map(w=>w.id);
  for(const w of works)assert(offered.includes(w),id+' does not offer '+w);
  assert(guides.available(byId[id],catalog,{}).here,id);
 }
 const norm=s=>guides.norm(s).replace(/^the /,'').replace(/[^a-z]+/g,' ').trim();
 for(const g of data.editions)for(const w of catalog.filter(hosted))
  if(norm(g.t)===norm(w.title)&&norm(w.author).includes(norm(g.a).split(' ').pop()||' '))assert(guides.works(g,catalog).some(x=>x.id===w.id),g.id+' should offer '+w.id);
 for(const g of data.editions)for(const id of g.hostedIds||[])assert(catalog.some(w=>w.id===id&&hosted(w)),id);
});

test('the Bible guide points to the Scripture shelf, which holds hosted books',()=>{
 const bible=data.editions.find(e=>e.id==='bible');
 assert.equal(bible.hostedShelf,'Scripture & Liturgy');
 assert(guides.available(bible,catalog,{}).here);
 assert(catalog.some(w=>w.category==='Scripture'&&hosted(w)));
});

test('works tied only for reading carry no print pick from a guide',()=>{
 const print=JSON.parse(fs.readFileSync(path.join(root,'data/print-editions.json'),'utf8')).works;
 const picked=new Set(data.editions.flatMap(e=>e.workIds||[]));
 for(const g of data.editions)for(const id of g.hostedIds||[]){
  assert(!picked.has(id),id+' is in workIds, which adds affiliate picks to its page');
  assert(!print[id]||print[id].bookshop===0,id);
  if(print[id])assert(!print[id].html.includes('/editions/'),id);
 }
});
