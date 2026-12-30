// Regression tests for site audit function fixes (PR 1: #5, #12, #30, #34, #35, #36b, #37, #38, #39, #43, #47, #51ab).
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const vm = require('vm');

test('#36b: /documents and /documents/ redirect to /magisterium/ in _redirects and app.js', () => {
  const redir = fs.readFileSync('_redirects', 'utf8');
  assert.match(redir, /^\/documents \/magisterium\/ 301$/m);
  assert.match(redir, /^\/documents\/ \/magisterium\/ 301$/m);
  const app = fs.readFileSync('app.js', 'utf8');
  assert.match(app, /case 'documents':\s*location\.replace\('\/magisterium\/'\);\s*break;/);
});

test('#5: 404 recovery copy links each destination once with clean paths', () => {
  const app = fs.readFileSync('app.js', 'utf8');
  const m = app.match(/function findDoors\(more\)\{([^}]+)\}/);
  assert.ok(m, 'findDoors exists');
  const ctx = {};
  vm.runInNewContext('function findDoors(more){' + m[1] + '} this.fn = findDoors;', ctx);
  const html404 = ctx.fn(true);
  assert.equal((html404.match(/>saints<\/a>/g) || []).length, 1, 'mentions saints link once');
  assert.equal((html404.match(/href="\/saints\/"/g) || []).length, 1, 'links /saints/ once');
  assert.equal((html404.match(/href="\/library\/"/g) || []).length, 1, 'links /library/ once');
  assert.ok(!html404.includes('#/'), 'uses canonical real paths');
});

test('#12 & #35: Summa work page names every active part, links to /summa/, and /summa/ has Part/Question/Article jump box', () => {
  const win = {};
  const ctx = {
    window: win,
    document: { getElementById: () => null, addEventListener() {}, querySelector: () => null, body: { classList: { add() {}, remove() {} } } },
    location: { hash: '' },
    localStorage: { getItem: () => null, setItem() {} },
    console,
  };
  win.document = ctx.document;
  win.location = ctx.location;
  for (const f of ['data/library.js', 'data/reading-options.js', 'data/librivox.js', 'data/print-editions.js', 'data/text-pages.js', 'data/editorial-flags.js', 'scripts/rights.js', 'scripts/library.js']) {
    vm.runInNewContext(fs.readFileSync(f, 'utf8'), ctx, { filename: f });
  }
  let html = '';
  win.BCLibrary.work(h => { html = h; }, 'summa-theologiae');
  for (const part of ['First Part (Prima Pars)', 'First Part of the Second Part (Prima Secundae)', 'Second Part of the Second Part (Secunda Secundae)', 'Third Part (Tertia Pars)', 'Supplement to the Third Part']) {
    assert.ok(html.includes(part), 'work page names ' + part);
  }
  assert.ok(html.includes('href="/summa/"'), 'work page links to /summa/');
  assert.ok(html.includes('href="/summa/1/"') && html.includes('href="/summa/2-2/"') && html.includes('href="/summa/supp/"'));
  if (fs.existsSync('summa/index.html')) {
    const s = fs.readFileSync('summa/index.html', 'utf8');
    assert.ok(s.includes('id="summa-jump"') && s.includes('id="sj-part"') && s.includes('id="sj-q"') && s.includes('id="sj-a"'));
  }
});

test('#30 & #37: static pages with <base href="/"> use full-path anchors, never bare #anchors', () => {
  if (fs.existsSync('prayers-of-the-saints/index.html')) {
    const p = fs.readFileSync('prayers-of-the-saints/index.html', 'utf8');
    const main = p.slice(p.indexOf('<main'), p.indexOf('</main>'));
    assert.ok(main.includes('href="/prayers-of-the-saints/#g-0"'));
    assert.ok(!main.includes('href="#g-'));
  }
  if (fs.existsSync('museum-editions/confessions/index.html')) {
    const m = fs.readFileSync('museum-editions/confessions/index.html', 'utf8');
    const main = m.slice(m.indexOf('<main'), m.indexOf('</main>'));
    assert.ok(main.includes('href="/museum-editions/confessions/#keepsake"'));
    assert.ok(!main.includes('href="#keepsake"'));
  }
  if (fs.existsSync('councils/subjects/index.html')) {
    const c = fs.readFileSync('councils/subjects/index.html', 'utf8');
    const main = c.slice(c.indexOf('<main'), c.indexOf('</main>'));
    assert.ok(main.includes('href="/councils/subjects/#sg-'));
    assert.ok(!main.includes('href="#sg-'));
  }
});

test('#34: Scripture verse numbers carry id="vN" anchors and cite.js exposes copyVerse', () => {
  const cite = require('../scripts/cite.js');
  assert.equal(typeof cite.copyVerse, 'function');
  if (fs.existsSync('work/book-of-genesis-douay-rheims/ch/01-chapter-1/index.html')) {
    const g = fs.readFileSync('work/book-of-genesis-douay-rheims/ch/01-chapter-1/index.html', 'utf8');
    assert.ok(g.includes('<span id="v26" class="vn">26</span>'));
  }
});

test('#43 & #47: Rites desktop table gets full width and Skip to content is high-contrast and routed safely', () => {
  const css = fs.readFileSync('styles.css', 'utf8');
  assert.ok(!css.includes('grid-template-columns:minmax(0,1fr) 430px'), '430px sidebar squeeze removed from .rites-layout');
  assert.match(css, /\.skip:focus,\.skip:focus-visible\{[^}]*position:fixed[^}]*z-index:10001/);
  if (fs.existsSync('library/index.html')) {
    const libHtml = fs.readFileSync('library/index.html', 'utf8');
    assert.ok(libHtml.includes('<a class="skip" href="/library/#main">Skip to content</a>'));
  }
});

test('#51b: no duplicate "and corrected and corrected" or ", corrected, corrected" in rendered credits or search manifest', () => {
  if (fs.existsSync('credits/index.html')) {
    const cr = fs.readFileSync('credits/index.html', 'utf8');
    assert.ok(!cr.includes('and corrected and corrected'));
    assert.ok(!cr.includes(', corrected, corrected'));
  }
  if (fs.existsSync('data/search/manifest.json')) {
    const man = fs.readFileSync('data/search/manifest.json', 'utf8');
    assert.ok(!man.includes('and corrected and corrected'));
    assert.ok(!man.includes(', corrected, corrected'));
  }
});
