/* P3 polish and code fixes (November 30, 2026):
   warm sepia-charcoal dark theme, 3-column footer groups, Today ribbon with liturgical dot,
   Isidore author and off-topic tag routing, retired edition disclosures, nav highlighting,
   heading hierarchy, and /study/ token, button, Pagefind, and Copy parity. */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');

function fn(src,name){const i=src.indexOf('function '+name+'(');assert.ok(i>=0,name);
 for(let j=src.indexOf('{',i);j<src.length;j++){if(src[j]!=='}')continue;const c=src.slice(i,j+1);try{new vm.Script('('+c+')');return c}catch(e){if(!(e instanceof SyntaxError))throw e}}assert.fail(name)}

function ratio(h1,h2){
 const lum=h=>{const v=[1,3,5].map(i=>{const x=parseInt(h.slice(i,i+2),16)/255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)});return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]};
 const a=lum(h1),b=lum(h2);return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05);
}

const APP=fs.readFileSync('app.js','utf8');
const LIB=fs.readFileSync('scripts/library.js','utf8');
const SAINTS=fs.readFileSync('scripts/saints.js','utf8');
const TL=fs.readFileSync('scripts/timeline.js','utf8');
const STUDY_JS=fs.readFileSync('assets/study/study.js','utf8');
const STUDY_CSS=fs.readFileSync('assets/study/study.css','utf8');
const CSS=fs.readFileSync('styles.css','utf8');
const HOME_CSS=fs.readFileSync('styles.css','utf8');

test('warm sepia-charcoal dark palette meets WCAG AA text (4.5:1) and field (3:1) contrast on all dark surfaces',()=>{
 const m=CSS.match(/\[data-theme=dark\]\{([^}]*)\}/);assert.ok(m,'dark theme block');
 const tok={};for(const [,k,v] of m[1].matchAll(/--([a-z0-9-]+):(#[0-9a-f]{6})/g))tok[k]=v;
 for(const bg of ['bg','bg2','card']){
  for(const fg of ['ink','ink2','muted','rubric','gold','gold-ink','blue']){
   assert.ok(ratio(tok[fg],tok[bg])>=4.5,`${fg} (${tok[fg]}) on ${bg} (${tok[bg]}): ${ratio(tok[fg],tok[bg]).toFixed(2)}`);
  }
  assert.ok(ratio(tok.field,tok[bg])>=3.0,`field (${tok.field}) on ${bg} (${tok[bg]}): ${ratio(tok.field,tok[bg]).toFixed(2)}`);
 }
 assert.ok(ratio(tok['on-rubric'],tok.rubric)>=4.5,'on-rubric on rubric');
 assert.match(CSS,/\.sr-only\{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect\(0 0 0 0\);white-space:nowrap\}/);
});

test('footer uses four balanced link columns (Study tools, Libraries, About, Rights & disclosure) on home and /study/',()=>{
 assert.match(CSS,/\.footer-groups\{display:grid;grid-template-columns:repeat\(4,minmax\(0,1fr\)\);gap:var\(--s-5\)\}/);
 for(const p of ['index.html','study/index.html']){
  const html=fs.readFileSync(p,'utf8'),foot=html.slice(html.indexOf('<footer'));
  const heads=[...foot.matchAll(/<nav class="footer-links"[^>]*><h2>([^<]+)<\/h2>/g)].map(x=>x[1]);
  assert.deepEqual(heads,['Study tools','Libraries','About','Rights &amp; disclosure'],p);
  assert.ok(foot.includes('href="/magisterium/"'),p);
 }
});

test('home Today ribbon sits above Saints and authors and wires a liturgical-color dot',()=>{
 const html=fs.readFileSync('index.html','utf8'),main=html.slice(html.indexOf('<main'),html.indexOf('</main>'));
 assert.ok(main.indexOf('id="home-today"')<main.indexOf('class="home-people"'),'Today ribbon precedes Saints and authors');
 assert.match(HOME_CSS,/\.home-today\{[^}]*border-block:1px solid var\(--line\)/);
 const ctx={};vm.createContext(ctx);
 vm.runInContext(fn(APP,'todayColor'),ctx);
 assert.equal(ctx.todayColor({name:'Saint Andrew, Apostle',rank:4},'violet'),'red');
 assert.equal(ctx.todayColor({name:'Mary, Mother of God',grade:'SOLEMNITY',rank:6},'white'),'white');
 assert.equal(ctx.todayColor({name:'First Sunday of Advent',rank:7},'violet'),'violet');
 assert.equal(ctx.todayColor(null,'green'),'green');
 assert.ok(fn(APP,'todayLine').includes('class="sw sw-\'+esc(col||s.c)+\'" aria-hidden="true"'));
});

test('Isidore unmapped authors route to #/isidore/author= and off-topic tags disable BF.ontopic',()=>{
 const ctx={AID:{'thomas-aquinas':1},esc:s=>String(s),encodeURIComponent,OFFT:/\b(physics|calculus|programming|cookbook)\b/i};
 vm.createContext(ctx);
 vm.runInContext([/var OFF_SUBJ=\{[^\n]*\};/.exec(APP)[0],fn(APP,'bookAuthors'),fn(APP,'tagOffTopic')].join('\n'),ctx);
 assert.match(ctx.bookAuthors({a:[['Unknown Writer',null]]}),/href="#\/isidore\/author=Unknown%20Writer"/);
 assert.match(ctx.bookAuthors({a:[['Thomas Aquinas','thomas-aquinas']]}),/href="#\/author\/thomas-aquinas"/);
 assert.equal(ctx.tagOffTopic('Science & mathematics'),true);
 assert.equal(ctx.tagOffTopic('Computing & technology'),true);
 assert.equal(ctx.tagOffTopic('Quantum physics'),true);
 assert.equal(ctx.tagOffTopic('Dogmatic theology'),false);
 assert.match(fn(APP,'books'),/if\(BF\.tag&&tagOffTopic\(BF\.tag\)\)BF\.ontopic=false/);
 assert.ok(!APP.includes('href="#/books/\'+encodeURIComponent'),'no broken #/books/<author> links remain');
});

test('retired editions are folded into .retired-editions without a Read here action on work pages and hidden in /study/',()=>{
 const workFn=fn(LIB,'work'),edRowFn=fn(LIB,'editionRow');
 assert.ok(edRowFn.includes('if(!primary&&!e.retired)acts.push'));
 assert.ok(edRowFn.includes('e.retired.reason'));
 assert.ok(workFn.includes('retired-editions'));
 const trent=fs.readFileSync('work/council-of-trent/index.html','utf8');
 assert.ok(trent.includes('<details class="ed-details retired-editions"><summary>Earlier edition, kept for reference</summary>'));
 const retBlock=trent.slice(trent.indexOf('retired-editions'),trent.indexOf('</details>',trent.indexOf('retired-editions')));
 assert.ok(!retBlock.includes('Read here'),'retired static edition row has no Read here link');
 assert.ok(retBlock.includes('Thirty-four transcription typos'),'retired static edition row explains retirement');
 assert.match(STUDY_JS,/if\(edition\.text&&!edition\.retired\)/);
});

test('navigation mapping covers councils, credits, disclosure, saints calendar days, and author pages in keepStatic',()=>{
 const html=fs.readFileSync('index.html','utf8');
 assert.match(html,/data-nav="[^"]*\bcouncils\b[^"]*">Read<\/a>/);assert.match(html,/data-nav="[^"]*\brelated\b[^"]*">Explore<\/a>/);
 const foot=html.slice(html.indexOf('<footer'));for(const p of ['/disclosure/','/licensing/'])assert.ok(foot.includes('href="'+p+'"'),p);  // December 9, 2026: no About group; rights links live in the footer
 assert.ok(fs.readFileSync('licensing/index.html','utf8').includes('href="/credits/"'));  // December 22, 2026: one footer link for the pair; /credits/ is linked from /licensing/
 const ks=fn(APP,'keepStatic');
 assert.ok(ks.includes("path==='councils'?'councils'"));
 assert.ok(ks.includes("path==='credits'?'credits'"));
 assert.ok(ks.includes("/^saints\\/calendar\\//.test(path)?'prayers'"));
 assert.ok(ks.includes("/^author\\//.test(path)?'related':'library'"));
 assert.ok(APP.includes("case 'disclosure':render(SC.disclosure||"));
});

test('heading hierarchy avoids h1 -> h3/h4 skips across author panels, saints, and timeline',()=>{
 for(const f of ['auWorks','auComm','auRel','readFree','authorBooks'])assert.ok(fn(APP,f).includes('<h2>'),f);
 assert.ok(!fn(APP,'readFree').includes('<h4>'),'readFree uses h3 instead of h4');
 assert.ok(fn(LIB,'authorWorks').includes('<h2>'));
 assert.ok(fn(SAINTS,'authorPanel').includes("livesBlock(s,'h2')"));
 assert.ok(!SAINTS.includes("return '<section class=\"saint-today\">'"),'dead unreachable code after landing() return removed');
 assert.ok(fn(TL,'person').includes('<h3>Writings by ')&&!fn(TL,'person').includes('<h4>'));
});

test('/study/ uses ghost secondary buttons, Pagefind aria-label, and Copy buttons without analytics',()=>{
 const studyHtml=fs.readFileSync('study/index.html','utf8');
 assert.ok(studyHtml.includes('<p id="sp-copy-status" class="sr-only" role="status"></p>'));
 assert.match(STUDY_CSS,/#copy-citation,#download-citation,#open-scan\{background:transparent;color:var\(--rubric\);border:1px solid var\(--rubric\)\}/);
 assert.ok(STUDY_JS.includes("pfInput.setAttribute('aria-label','Search the hosted editions')"));
 assert.ok(STUDY_JS.includes("b.className='sp-copy'")&&STUDY_JS.includes('navigator.clipboard'));
 const copySlice=STUDY_JS.slice(STUDY_JS.indexOf('function copyText('),STUDY_JS.indexOf('try{'));
 assert.ok(!/gtag|BCAnalytics|study_partner_click/.test(copySlice),'Copy button handler fires no analytics');
});
