const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const lib=fs.readFileSync('scripts/library.js','utf8'),css=fs.readFileSync('styles.css','utf8');
test('paired books offer Reading and Academic, and open in Reading unless the reader chose otherwise',()=>{
 assert.match(lib,/data-view="read" aria-pressed="true">Reading</);
 assert.match(lib,/data-view="acad"[^>]*>Academic</);
 assert.match(lib,/L\.box\.checked=st==='1';/);
 assert.doesNotMatch(lib,/PAR\.latin\.translation&&st!=='0'/);
});
test('the original is placed before its English, which keeps its own id (highlights, notes and paragraph links)',()=>{
 assert.match(lib,/start\.insertAdjacentElement\('beforebegin',p\)/);
 assert.doesNotMatch(lib,/p\.id=/);
});
test('Academic styles: the original on the left page, English on the right',()=>{
 assert.match(css,/\.reading-text\.academic>\.la-line\{grid-column:1/);
 assert.match(css,/\.reading-text\.academic>\.la-has,\.reading-text\.academic>\.la-title\{grid-column:2/);
});
