/* Pray section audit (November 30, 2026): /saints/ sorting and Today line, the saints calendar (Jump to today, key,
   Prayer nav), and /prayers/ (Hodie links drawn once, jump bar, Regina Caeli collect). */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');

function fn(src,name){const i=src.indexOf('function '+name+'(');assert.ok(i>=0,name);
 for(let j=src.indexOf('{',i);j<src.length;j++){if(src[j]!=='}')continue;const c=src.slice(i,j+1);try{new vm.Script('('+c+')');return c}catch(e){if(!(e instanceof SyntaxError))throw e}}assert.fail(name)}

const APP=fs.readFileSync('app.js','utf8');
const SJS=fs.readFileSync('scripts/saints.js','utf8');
const ctx={window:{}};vm.runInNewContext(fs.readFileSync('data/saints.js','utf8'),ctx);
const RAW=JSON.parse(JSON.stringify(ctx.window.SAINTS_DATA));
const S=require('../scripts/saints.js');
const {sortKey,byName,flagLabel,key}=S.core;
const MONTHS=/January|February|March|April|May|June|July|August|September|October|November|December/;

test('saint names carry no "Saint " prefix, so they sort with the rest of the catalog',()=>{
 const bad=RAW.saints.filter(s=>/^Saint\s/.test(s.name)).map(s=>s.name);
 assert.deepEqual(bad,[]);
 for(const [id,n] of [['anne','Anne'],['joseph','Joseph'],['patrick','Patrick'],['peter-the-apostle','Peter']])
  assert.equal(RAW.saints.find(s=>s.id===id).name,n,id);
});

test('A–Z order and letter follow sortKey(): Mother Teresa files under T, with her initial',()=>{
 assert.equal(sortKey('Mother Teresa of Calcutta'),'teresa of calcutta');
 assert.equal(sortKey('Saint Anne'),'anne');
 assert.equal(key('Mother Teresa of Calcutta'),'mother teresa of calcutta','alias keys are unchanged');
 const all=RAW.saints.slice().sort(byName),names=all.map(s=>s.name);
 const i=names.indexOf('Mother Teresa of Calcutta');assert.ok(i>0);
 assert.ok(sortKey(names[i-1])<=sortKey(names[i])&&sortKey(names[i])<=sortKey(names[i+1]));
 assert.equal(sortKey(names[i-1]).charAt(0),'t','her neighbours are T names');
 for(let k=1;k<all.length;k++)assert.ok(sortKey(names[k-1]).localeCompare(sortKey(names[k]))<=0,names[k-1]+' / '+names[k]);
});

test('Michael shows Archangel once (status), not again as a flag; other flags are kept',()=>{
 const m=RAW.saints.find(s=>s.id==='michael-the-archangel');
 assert.equal(S.core.statusLabel(m),'Archangel');assert.equal(flagLabel(m),'');
 assert.equal(flagLabel(RAW.saints.find(s=>s.id==='christopher')),'Tradition and legend');
});

function stubs(boot){globalThis.SAINTS_DATA=JSON.parse(JSON.stringify(RAW));globalThis.BC_BOOT=boot;globalThis.location={hash:'',replace(){}};
 globalThis.document={querySelector:()=>null,getElementById:()=>null};}
function view(p,boot){stubs(boot);return new Promise(res=>S.view((h,k)=>res({h,k}),p))}

test('/saints/ Today line is dateless HTML, filled in by BCTodayLine on the reader’s side',async()=>{
 const sc=SJS.match(/var SAINTS_TODAY='([^']*)'/);assert.ok(sc,'SAINTS_TODAY');
 assert.doesNotMatch(sc[1],/\d/);assert.doesNotMatch(sc[1],MONTHS);
 const r=await view([],'saints');
 assert.ok(r.h.includes('id="saints-today"'));assert.doesNotMatch(r.h,/Today, \d/);
 assert.match(SJS,/root\.BCTodayLine\(document\.getElementById\('saints-today'\)\)/);
 assert.match(APP,/window\.BCTodayLine=function\(el\)\{todayLine\(el\)\}/);
 const py=fs.readFileSync('tools/site_copy.py','utf8').match(/SAINTS_TODAY=\(([\s\S]*?)\)\n/);assert.ok(py);
 assert.doesNotMatch(py[1],/\d/);assert.doesNotMatch(py[1],MONTHS);
});

test('the saints calendar is under Prayer in the masthead: its views set the prayers nav key',async()=>{
 const cal=await view(['calendar'],'saints/calendar');assert.equal(cal.k,'prayers');
 const day=await view(['calendar','11-30'],'saints/calendar/11-30');assert.equal(day.k,'prayers');
 const land=await view([],'saints');assert.equal(land.k,'saints','/saints/ itself is listed under Explore');
 const html=fs.readFileSync('tools/templates/index.html','utf8');
 assert.match(html,/data-nav="prayers rites">Prayer<\/a><ul class="nav-sub" aria-label="Prayer"><li><a href="\/prayers\/">[^<]+<\/a><\/li><li><a href="\/saints\/calendar\/">/);
});

test('setNav underlines the Prayer group for prayers and rites (and the calendar)',()=>{
 for(const k of ['prayers','rites']){
  const links=[['/library/','library reading'],['/authors/','authors saints'],['/prayers/','prayers rites'],[ '/saints/calendar/',null]].map(([h,g])=>({h,dataset:g?{nav:g}:{},cls:new Set(),attrs:{},
   classList:{toggle(c,on){on?this._s.add(c):this._s.delete(c)}},getAttribute(){return h},setAttribute(a,v){this.attrs[a]=v},removeAttribute(a){delete this.attrs[a]}}));
  links.forEach(l=>{l.classList._s=l.cls});
  const el={classList:{remove(){}},setAttribute(){}};
  const run=new Function('document','$','location','window',fn(APP,'setNav')+';return setNav;')({querySelectorAll:()=>links},()=>el,{hash:'#/'+k},{});
  run(k);
  assert.deepEqual(links.filter(l=>l.cls.has('on')).map(l=>l.h),['/prayers/'],k);
 }
});

test('calendar: Jump to today, a key for shaded days, and American spelling',async()=>{
 const r=await view(['calendar'],'saints/calendar');const md=S.core.mdOf();
 assert.ok(r.h.includes('<p class="cal-jump"><a class="btn ghost" href="/saints/calendar/'+md+'/">Jump to today'),'jump link');
 assert.match(r.h,/class="cal-legend[^"]*"/);assert.ok(r.h.includes('aria-current="date"'));
 assert.doesNotMatch(SJS,/colour/i);assert.doesNotMatch(r.h,/class="btn"/,'no filled button on the calendar');
});

function prayersCtx(){const c={window:{}};vm.runInNewContext(fs.readFileSync('data/prayers.js','utf8'),c);
 const PR=c.window.PRAYERS;const hub=JSON.parse(fs.readFileSync('data/catholic-hub.json','utf8'));
 const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
 const f=new Function('PR','esc',[fn(APP,'season'),fn(APP,'dailyPanel'),fn(APP,'prayersJump'),fn(APP,'prayerText'),fn(APP,'prayersBlock')].join('\n')+';return {dailyPanel,prayersJump,prayersBlock};')(PR,esc);
 return {PR,R:hub.resources.filter(r=>r.section==='prayers'),f}}

test('/prayers/: Hodie draws the Daily resources once, and the directory below leaves them out',()=>{
 const {R,f}=prayersCtx();const h=f.dailyPanel(R);const daily=R.filter(r=>r.category==='Daily');
 assert.ok(daily.length>=5);for(const r of daily)assert.ok(h.includes('>'+r.name.replace(/&/g,'&amp;')+' ↗</a>'),r.name);
 assert.match(h,/catholicculture\.org\/culture\/liturgicalyear\/calendar\/day\.cfm\?date=\d{4}-\d\d-\d\d/);
 assert.match(APP,/if\(k==='prayers'\)\{h\+=prayersJump\(\)\+dailyPanel\(R\)\+prayersBlock\(\);R=R\.filter\(function\(r\)\{return r\.category!=='Daily'\}\);cats=cats\.filter/);
 assert.doesNotMatch(APP,/\['Today’s Mass readings','USCCB'/,'no second hardcoded list of daily links');
});

test('/prayers/: a jump bar of buttons (Essential · Our Lady · Saints · Rosary · Resources) with real targets',()=>{
 const {f}=prayersCtx();const j=f.prayersJump(),b=f.prayersBlock();
 assert.deepEqual([...j.matchAll(/data-jump="[^"]+">([^<]+)</g)].map(x=>x[1]),['Essential','Our Lady','Saints','Rosary','Resources']);
 assert.match(j,/^<nav class="pr-jump" aria-label="On this page">/);assert.doesNotMatch(j,/href="#/,'no #anchors: the hash router reads them as routes');
 for(const id of ['pr-g-0','pr-g-1','pr-g-2','pr-rosary'])assert.ok(b.includes('id="'+id+'"'),id);
 assert.match(APP,/' id="pr-res"'/);
 assert.match(APP,/aria-label="Filter '\+esc\(s\.t\)\+'"/,'the filter field has a label');
});

test('Regina Caeli ends with its collect, like the Angelus',()=>{
 const {PR}=prayersCtx();const all=PR.groups.flatMap(g=>g.items);
 const reg=all.find(p=>p.id==='regina'),ang=all.find(p=>p.id==='angelus');
 assert.match(ang.en,/\nLet us pray\. /);assert.match(reg.en,/\nLet us pray\. O God, who by the resurrection of thy Son[^]*Through the same Christ our Lord\. Amen\.$/);
 assert.match(reg.la,/\nOremus\. Deus, qui per resurrectionem Filii tui[^]*Amen\.$/);
});
