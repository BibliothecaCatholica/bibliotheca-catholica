// Paragraph links and citations (scripts/cite.js) and the text search page (scripts/text-search.js).
const test=require('node:test'),assert=require('node:assert'),fs=require('fs');
const C=require('../scripts/cite.js'),T=require('../scripts/text-search.js');

test('citation names author, title, translator, part, the edition as credited, the site, and the paragraph URL',()=>{
  const url='https://bibliothecacatholica.com/work/orthodoxy/ch/02-the-maniac/#reading-p-30';
  assert.strictEqual(C.citation({author:'G. K. Chesterton',title:'Orthodoxy',translators:[],part:'Chapter II, “The Maniac”',edition:'Project Gutenberg #130',url}),
    'G. K. Chesterton. Orthodoxy. Chapter II, “The Maniac.” Project Gutenberg #130. Bibliotheca Catholica. '+url);
  assert.strictEqual(C.citation({author:'Augustine of Hippo',title:'Confessions',translators:['E. B. Pusey'],part:'',edition:'Bibliotheca Catholica edition, checked against the printing (Oxford, 1838)',url:'U'}),
    'Augustine of Hippo. Confessions. Translated by E. B. Pusey. Bibliotheca Catholica edition, checked against the printing (Oxford, 1838). Bibliotheca Catholica. U');
  assert.strictEqual(C.citation({author:'A',title:'Why?',translators:['X','Y','Z'],edition:'E.',url:'U'}),'A. Why? Translated by X, Y, and Z. E. Bibliotheca Catholica. U');
  assert.doesNotMatch(C.citation({author:'A',title:'B',edition:'C',url:'U'}),/[–—]/);
});

test('paragraph URLs: a designed chapter page when the paragraph is on one, else the reader',()=>{
  const parts=[['01-intro','I','Introduction',15,22],['02-the-maniac','II','The Maniac',23,43]];
  assert.strictEqual(C.paragraphUrl('orthodoxy','pg-130-r2',30,parts,'ch'),'https://bibliothecacatholica.com/work/orthodoxy/ch/02-the-maniac/#reading-p-30');
  assert.strictEqual(C.paragraphUrl('orthodoxy','pg-130-r2',3,parts,'ch'),'https://bibliothecacatholica.com/#/read/orthodoxy/pg-130-r2/0/3');
  assert.strictEqual(C.paragraphUrl('confessions','pg-3296',700,[],'ch'),'https://bibliothecacatholica.com/#/read/confessions/pg-3296/20/700');
  assert.strictEqual(C.partLabel(parts[1],'Chapter'),'Chapter II, “The Maniac”');
  assert.strictEqual(C.partLabel(['01-book-i','I','Book I',15,53],'Book'),'Book I');
  assert.deepStrictEqual(C.translators([{role:'translator',name:'Marcus Dods, 1834-1909'},{role:'adapter',name:'Q'}]),['Marcus Dods']);
});

test('the paragraph control adds no text to the paragraph and is a labelled button',()=>{
  const js=fs.readFileSync('scripts/cite.js','utf8');
  assert.match(js,/b\.type='button';b\.className='pmark'/);
  assert.match(js,/aria-label','Link or cite the paragraph beginning “'\+lead\+'”'/);
  assert.doesNotMatch(js,/b\.textContent|b\.innerHTML|appendChild\(document\.createTextNode/);
  const css=fs.readFileSync('styles/reader.css','utf8');
  assert.match(css,/\.reading-text \.pmark::before\{content:"¶"\}/);
  assert.match(css,/\.reading-text \.pmark:focus-visible/);
  assert.match(css,/@media print\{\.reading-text \.pmark,\.pmenu\{display:none!important\}\}/);
  const tpl=fs.readFileSync('tools/templates/index.html','utf8');
  assert.ok(tpl.indexOf('scripts/reader.js')<tpl.indexOf('scripts/cite.js')&&tpl.indexOf('scripts/cite.js')<tpl.indexOf('app.js?'));
  assert.match(fs.readFileSync('scripts/library.js','utf8'),/window\.BCCite\.reader\(document\.getElementById\('reading-text'\),w,e\)/);
});

test('search helpers: parsing, postings, intersecting, ranking, snippets, links',()=>{
  const P=T.parse('“The Ethics of Elfland” fairy',['the','of']);
  assert.deepStrictEqual(P.look,['ethics','elfland','fairy']);
  assert.deepStrictEqual(P.phrases,[['the','ethics','of','elfland']]);
  assert.ok(T.hasPhrase(T.words('IV. THE ETHICS OF ELFLAND'),P.phrases[0]));
  assert.ok(!T.hasPhrase(T.words('the ethics in elfland'),P.phrases[0]));
  assert.deepStrictEqual(T.postings('0:a,2;1c:0,1'),{0:[10,12],48:[0,1]});
  assert.deepStrictEqual(T.intersect([1,4,9,12],[4,5,12]),[4,12]);
  assert.deepStrictEqual(T.rank({0:[5],3:[1,2]}),[{k:3,b:1},{k:3,b:2},{k:0,b:5}]);
  const s=T.snippet('Thoroughly   worldly people never <understand> even the world.',['worldly','understand'],[]);
  assert.strictEqual(s,'Thoroughly <mark>worldly</mark> people never &lt;<mark>understand</mark>&gt; even the world.');
  assert.strictEqual(T.snippet('Glória in excélsis',['excelsis'],[]),'Glória in <mark>excélsis</mark>');
  // a phrase is marked whole, and the snippet starts near it rather than at an earlier common word
  const long='Nor does this take away from the dignity of this doctrine. '+'x '.repeat(80)+'Since therefore grace does not destroy nature but perfects it.';
  const q=T.parse('"grace does not destroy nature"',['does','not']);
  const sn=T.snippet(long,q.look,q.phrases);
  assert.match(sn,/<mark>grace does not destroy nature<\/mark> but perfects it\.$/);
  assert.doesNotMatch(sn,/Nor does/);
  const ed={w:'orthodoxy',e:'pg-130-r2'};
  assert.strictEqual(T.hitHref(ed,30,[23,'Chapter II. The Maniac','work/orthodoxy/ch/02-the-maniac/',43]),'/work/orthodoxy/ch/02-the-maniac/#reading-p-30');
  assert.strictEqual(T.hitHref(ed,300,[23,'Chapter II. The Maniac','work/orthodoxy/ch/02-the-maniac/',43]),'/#/read/orthodoxy/pg-130-r2/8/300');
  assert.strictEqual(T.hitHref(ed,300,null),'/#/read/orthodoxy/pg-130-r2/8/300');
  assert.deepStrictEqual(T.headFor([[1,'a'],[9,'b']],5),[1,'a']);
});

test('a paragraph link on a static page keeps the page (app.js)',()=>{
  const js=fs.readFileSync('app.js','utf8');
  assert.match(js,/function pageFragment\(\)\{return !!window\.BC_BOOT&&!!location\.hash&&!\/\^#\\\/\/\.test\(location\.hash\)&&staticOnly\(window\.BC_BOOT\)/);
  assert.match(js,/path==='search-texts'\|\|/);
});
