/* P2 (November 29, 2026): reading room shelves, Recently added rows, the Hosted here only toggle, home Copy buttons,
   and one newsletter call to action on the home page. */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const LIB=fs.readFileSync('scripts/library.js','utf8'),APP=fs.readFileSync('app.js','utf8');
function fn(src,name){const i=src.indexOf('function '+name+'(');assert(i>=0,name);
 for(let j=src.indexOf('{',i);j<src.length;j++){if(src[j]!=='}')continue;const c=src.slice(i,j+1);try{new vm.Script('('+c+')');return c}catch(e){if(!(e instanceof SyntaxError))throw e}}assert.fail(name)}
const lib=JSON.parse(fs.readFileSync('data/library.json','utf8'));
const ctx={};vm.createContext(ctx);
vm.runInContext([/var SHELF_OF=\{[^\n]*\};/.exec(LIB)[0],fn(LIB,'shelfOf'),fn(LIB,'recentGroups')].join('\n'),ctx);
test('subjects with fewer than five works sit on a broader shelf; records keep their category',()=>{
 const n={};for(const w of lib.works){const s=ctx.shelfOf(w);n[s]=(n[s]||0)+1}
 for(const c of ['Education','Monastic life','Liturgy','Fiction'])assert.ok(!(c in n),c);
 const small=Object.entries(n).filter(([,v])=>v<5).map(([k])=>k);assert.ok(small.length<=1,small.join());
 assert.ok(lib.works.some(w=>w.category==='Fiction'),'data unchanged');
 assert.match(LIB,/if\(SHELF_OF\[topic\]\)topic=SHELF_OF\[topic\]/,'old #/library/<category> links open the new shelf');
});
test('Recently added groups one author\'s additions on one day into one row',()=>{
 const R=lib.works.map((w,i)=>({w,i})).filter(x=>x.w.added).sort((a,b)=>a.w.added<b.w.added?1:a.w.added>b.w.added?-1:a.i-b.i).map(x=>x.w);
 const G=ctx.recentGroups(R),six=G.slice(0,6);
 for(const g of G)assert.ok(g.works.every(w=>w.added===g.works[0].added&&(w.authorId||w.author)===(g.works[0].authorId||g.works[0].author)));
 const authors=six.map(g=>g.works[0].authorId||g.works[0].author);
 for(let i=1;i<authors.length;i++)assert.ok(!(authors[i]===authors[i-1]&&six[i].works[0].added===six[i-1].works[0].added));
 assert.equal(G.reduce((n,g)=>n+g.works.length,0),R.length,'no title is lost');
});
test('All works heading and a one-click Hosted here only toggle that drives the existing filter',()=>{
 assert.ok(LIB.includes('<h2 class="lib-all-h">All works in the reading room</h2>'));
 assert.ok(LIB.includes('<button type="button" id="library-hosted" class="btn ghost" aria-pressed="false">Hosted here only</button>'));
 assert.ok(LIB.includes("filter_name:'Read on this site'"),'the same filter_use event and name as before');
 assert.match(LIB,/hb\.addEventListener\('click',function\(\)\{r\.checked=!r\.checked;hsync\(\);draw\(\);r\.dispatchEvent\(new Event\('change'\)\)\}\)/);
});
test('Copy buttons are buttons added by the app, with no analytics',()=>{
 const f=fn(APP,'copyQs');assert.ok(f.includes("b.type='button'")&&f.includes('navigator.clipboard'));assert.ok(!/track\(|gtag|BCAnalytics/.test(fn(APP,'copyText')));assert.ok(!/track\(|gtag|BCAnalytics/.test(f));
 assert.match(APP,/function render\(html,k\)\{main\.innerHTML=html;oneDiscl\(\);copyQs\(main\);/);
 const html=fs.readFileSync('index.html','utf8');assert.ok(!html.includes('class="sp-copy"'),'no Copy button in the static HTML');
 assert.ok(html.includes('<p id="sp-copy-status" class="sr-only" role="status"></p>'));
});
test('one newsletter call to action on the home page: the footer\'s (redesign, December 9, 2026)',()=>{
 const html=fs.readFileSync('index.html','utf8'),main=html.slice(html.indexOf('<main'),html.indexOf('</main>')),foot=html.slice(html.indexOf('<footer'));
 assert.equal((main.match(/newsletter-box/g)||[]).length,0);assert.equal((foot.match(/class="footer-newsletter"/g)||[]).length,1);
 assert.doesNotMatch(fs.readFileSync('styles.css','utf8'),/footer-newsletter\{display:none\}/);
});

test('Recently added shows an original and our translation once, English title first; a day batch names one title',()=>{
 const lib=JSON.parse(require('node:fs').readFileSync(require('node:path').join(__dirname,'..','data/library.json'),'utf8')).works;
 const c={esc:s=>String(s)};vm.createContext(c);vm.runInContext([fn(LIB,'raPair'),fn(LIB,'raLink')].join('\n'),c);
 const link=id=>c.raLink(lib.find(w=>w.id===id)).replace(/<[^>]+>/g,'');
 assert.equal(link('la-vie-intellectuelle-sertillanges'),'The Intellectual Life (La vie intellectuelle)');
 assert.equal(link('regole-della-vita-matrimoniale'),'Rules of Married Life (Regole della vita matrimoniale)');
 assert.equal(link('jerome-isaiah-prologue'),'Commentary on Isaiah, Prologue');
 assert(LIB.includes(`raLink(w)+' and <a href="#/library/recent">'+(L.length-1)+' more</a>'`));
});
