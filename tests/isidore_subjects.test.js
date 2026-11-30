/* P1 (November 29, 2026): the Isidore Index shows canonical subjects, moves source and format tags out of the subject
   list, hides untagged off-topic books by default, and sorts by a curated order by default. Raw data is unchanged. */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const ctx={window:{}};vm.createContext(ctx);
vm.runInContext(fs.readFileSync('scripts/isidore-subjects.js','utf8'),ctx);
const S=ctx.window.BCIsoSubjects;
const R=JSON.parse(fs.readFileSync('data/books.json','utf8'));
const APP=fs.readFileSync('app.js','utf8');
const label=t=>{const c=S.classify(t);return c&&c.label};
test('15 to 25 canonical subjects, named after the reading room shelves where they overlap',()=>{
 assert.ok(S.list.length>=15&&S.list.length<=25,String(S.list.length));
 for(const shelf of ['Theology','Philosophy','Spiritual life','Church Fathers','Scripture','History','Biography','Apologetics'])assert.ok(S.list.includes(shelf),shelf);
});
test('variant tags merge into one subject',()=>{
 assert.equal(label('Catechism'),'Catechisms');assert.equal(label('Catechisms'),'Catechisms');
 for(const t of ['Aquinas','Thomas Aquinas','Thomas -- Aquinas Saint -- 1225?-1274','Thomas Aquinas Saint 1225?-1274','Thomism'])assert.equal(label(t),'Thomas Aquinas & Thomism',t);
 for(const t of ['Saint','saints','Saints & Sainthood','Christian saints'])assert.equal(label(t),'Saints & hagiography',t);
 assert.equal(label('Second Vatican Council (1962-65)'),'Magisterium & councils');assert.equal(label('Vatican II'),'Magisterium & councils');
});
test('source and format tags are metadata, not subjects',()=>{
 assert.deepEqual({...S.classify('DeepL translation')},{kind:'format',label:'Machine translation (DeepL)'});
 assert.deepEqual({...S.classify('Sample Book')},{kind:'format',label:'Sample or preview'});
 assert.deepEqual({...S.classify('Google')},{kind:'source',label:'Google Books scan'});
 assert.deepEqual({...S.classify('CCEL')},{kind:'source',label:'CCEL'});
 assert.equal(S.classify('General'),null);
 const o=S.of(['CCEL','Christian Classics Ethereal Library','Catechism','Catechisms']);
 assert.deepEqual([...o.subjects],['Catechisms']);assert.equal(o.meta.length,1);
});
test('across the whole catalog, books show at most the canonical subjects',()=>{
 const seen=new Set();for(const r of R.books)for(const s of S.of(r[4].map(i=>R.tags[i])).subjects)seen.add(s);
 assert.ok(seen.size<=S.list.length);for(const s of seen)assert.ok(S.list.includes(s),s);
});
function fn(src,name){const i=src.indexOf('function '+name+'(');assert(i>=0,name);
 for(let j=src.indexOf('{',i);j<src.length;j++){if(src[j]!=='}')continue;const c=src.slice(i,j+1);try{new vm.Script('('+c+')');return c}catch(e){if(!(e instanceof SyntaxError))throw e}}assert.fail(name)}
const line=re=>{const m=re.exec(APP);assert(m,String(re));return m[0]};
test('the Catholic & related filter hides untagged off-topic titles and keeps Catholic ones',()=>{
 const c={};vm.createContext(c);vm.runInContext([line(/var OFFT=[^\n]*;/),line(/var RELT=[^\n]*;/),line(/var OFFN=[^\n]*;/),line(/var RELN=[^\n]*;/),fn(APP,'offTopic')].join('\n'),c);
 const book=(t,tg=[],a=[['X','']])=>({t,tg,a});
 for(const t of ['101 Things to Do With a Dutch Oven','Mastering Blender','Absolute FreeBSD','What Is ChatGPT Doing … and Why Does It Work?','Bitcoin Basics: 101 Questions and Answers','The Bitcoin Standard'])assert.equal(c.offTopic(book(t)),true,t);
 for(const t of ['The Catechism of the Council of Trent','Dictionnaire de théologie catholique','A Manual of Canon Law','Summa Theologiae'])assert.equal(c.offTopic(book(t)),false,t);
 assert.equal(c.offTopic(book('Mastering Blender',[],[['Someone','g-k-chesterton']])),false,'an author with a page here keeps a book');
 const books=R.books.map(r=>book(r[1],r[4].map(i=>R.tags[i]),r[2].map(i=>R.authors[i])));
 const left=books.filter(b=>!c.offTopic(b)&&/dutch oven|blender|freebsd|chatgpt|bitcoin/i.test(b.t)).map(b=>b.t);
 assert.deepEqual(left,[]);
});
test('the default sort is the curated order; A to Z stays in the menu; subjects use the canonical list',()=>{
 assert.match(APP,/var BF=\{[^}]*sort:'rel'/);assert.match(APP,/BF\.ontopic=true;BF\.sort='rel'\}/);
 assert.match(APP,/<option value="rel">Curated: authors with a page here first<\/option><option value="title">English first, A → Z<\/option><option value="az">Title A → Z/);
 assert.match(APP,/var ct=counts\(base\('tag'\),isoSubj\)/);
 const html=fs.readFileSync('index.html','utf8');assert.ok(html.indexOf('scripts/isidore-subjects.js')<html.indexOf('src="app.js'));
});
