/* The Isidore Index was removed in December 2026. Old #/isidore and #/books hash routes go to the nearest page on this site
   (BCSearch.isidoreRedirect, wired in app.js legacyIsidore); the server-side paths are in _redirects (tests/test_isidore_removed.py). */
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {isidoreRedirect}=require('../scripts/search.js');
const M=JSON.parse(fs.readFileSync('data/isidore-matches.json','utf8')).matches;
const lib=JSON.parse(fs.readFileSync('data/library.json','utf8'));
const hub=JSON.parse(fs.readFileSync('data/catholic-hub.json','utf8'));
const works={};lib.works.forEach(w=>{works[w.id]=1});
const hosted={};Object.keys(M).forEach(w=>{if(works[w])M[w].forEach(x=>{if(!hosted[x.id])hosted[x.id]=w})});
test('a matched book id goes to its work page; an unmatched id goes to the reading room',()=>{
 assert.ok(Object.keys(hosted).length>=20);
 for(const [id,w] of Object.entries(hosted))assert.equal(isidoreRedirect('book/'+id,hosted,hub.authors),'/work/'+w+'/',id);
 assert.equal(isidoreRedirect('book/2897',hosted,hub.authors),'/work/confessions/');
 assert.equal(isidoreRedirect('book/1',hosted,hub.authors),'/library/');
 assert.equal(isidoreRedirect('book/1',null,hub.authors),'/library/');
 assert.equal(isidoreRedirect('book/abc',hosted,hub.authors),'/search/?q=book%2Fabc');
});
test('author=, q=, free text, filters, folders, and the bare route',()=>{
 const A=[{id:'thomas-aquinas',name:'Thomas Aquinas'},{id:'augustine-of-hippo',name:'Augustine of Hippo'}];
 assert.equal(isidoreRedirect('author=Aquinas, Thomas, St., 1225-1274',{},A),'/author/thomas-aquinas/');
 assert.equal(isidoreRedirect('author=Augustine of Hippo',{},A),'/author/augustine-of-hippo/');
 assert.equal(isidoreRedirect('author=Nobody, Nemo',{},A),'/authors/');
 assert.equal(isidoreRedirect('q=rule of benedict',{},A),'/search/?q=rule%20of%20benedict');
 assert.equal(isidoreRedirect('q=',{},A),'/library/');
 assert.equal(isidoreRedirect('Chesterton',{},A),'/search/?q=Chesterton');
 for(const r of ['','lang=eng','era=medieval','tag=Theology','fmt=EPUB','book'])assert.equal(isidoreRedirect(r,{},A),'/library/',r);
 assert.equal(isidoreRedirect('folders',{},A),'/authors/');
});
test('a redirect target is always a path on this site, never a script or another host',()=>{
 for(const r of ['book/1','author=//evil.example','q=javascript:alert(1)','<script>','//evil.example','author=x'])assert.match(isidoreRedirect(r,{1:'a b'},[]),/^\/[a-z0-9]/,r);
});
test('app.js sends #/isidore and #/books through the redirect and loads the match file only for a book id',()=>{
 const app=fs.readFileSync('app.js','utf8');
 assert.match(app,/case 'isidore':case 'books':legacyIsidore\(p\);break;/);
 assert.match(app,/location\.replace\(window\.BCSearch\.isidoreRedirect\(rest,hosted,A\)\)/);
 assert.match(app,/\/\^book\\\/\\d\+\/\.test\(rest\)\)lazy\('isidore-matches\.js','ISIDORE_MATCHES',go\)/);
 assert.ok(!/loadBooks|books\.js|isidore-authors|HUB_ISIDORE|BCIsoSubjects/.test(app));
});
test('no page loads the retired catalog bundles or the match file on every page',()=>{
 const t=fs.readFileSync('tools/templates/index.html','utf8');
 for(const f of ['books.js','isidore-authors.js','rights.js','isidore-matches.js','isidore-subjects.js','BOOKS_COUNT'])assert.ok(!t.includes(f.replace('rights.js','data/rights.js')),f);
 for(const f of ['data/books.js','data/isidore-authors.js','data/rights.js','scripts/isidore-subjects.js'])assert.ok(!fs.existsSync(f),f);
});
