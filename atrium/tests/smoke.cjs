// Atrium browser smoke test (library app). Run from atrium/:
//   python3 -m http.server 8766 -d dist &   then   node tests/smoke.cjs
// Needs Playwright (npm install --no-save playwright) and Chrome or Chromium. PW_CHROME=/path/to/chrome to choose one.
const { chromium } = require(process.env.PW_MODULE || 'playwright');
const BASE = process.env.ATRIUM_URL || 'http://localhost:8766/';
const fail = m => { console.error('FAIL ' + m); process.exitCode = 1; };
(async () => {
  const browser = await chromium.launch(process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME } : {});
  const p = await browser.newPage({ viewport: { width: 1280, height: 1000 } });
  const errors = [];
  p.on('pageerror', e => errors.push(e.message));
  p.on('response', r => { if (r.status() >= 400 && !/\/hall\/hall\.js$/.test(r.url())) errors.push(r.status() + ' ' + r.url()); });
  await p.goto(BASE);
  await p.evaluate(() => { localStorage.clear(); localStorage.shelf = JSON.stringify(['w-confessions', 'a-thomas-aquinas']); });
  // a prototype address still opens its record
  await p.goto(BASE + '#w-confessions'); await p.waitForSelector('h1.title');
  if ((await p.textContent('h1.title')).trim() !== 'Confessions') fail('legacy #w-confessions');
  // prototype bookmarks were carried over
  await p.goto(BASE + '#/library/kept'); await p.waitForSelector('main h1');
  if ((await p.$$('main .rec')).length !== 2) fail('migrated bookmarks');
  // every main view renders real records
  for (const [hash, sel, min] of [['#/', '.alpha li', 26], ['#/collections', '.alpha li', 26], ['#/collection/R', '.rec', 10],
    ['#/authors', '.rec', 50], ['#/works', '.rec', 50], ['#/search/Bossuet', '.rec', 3], ['#/dashboard', 'table.grid tr', 5]]) {
    await p.goto(BASE + hash); await p.waitForSelector(sel);
    const n = (await p.$$(sel)).length;
    if (n < min) fail(`${hash}: ${n} < ${min}`);
  }
  // the reader loads a hosted text and checks its checksum
  await p.goto(BASE + '#/read/' + encodeURIComponent('bc:edition/pg-3296') + '/2'); await p.waitForSelector('.text p', { timeout: 30000 });
  if (!/matches/.test(await p.textContent('.badge'))) fail('checksum badge: ' + await p.textContent('.badge'));
  const cite = await p.textContent('#cite');
  if (!/Augustine/.test(cite) || !/Pusey/.test(cite)) fail('citation names author and translator');
  const prog = await p.evaluate(() => JSON.parse(localStorage.getItem('atrium:progress') || '{}'));
  if (!prog['bc:edition/pg-3296']) fail('reading position kept');
  // the hall route never breaks the app, with or without the module
  await p.goto(BASE + '#/hall'); await p.waitForTimeout(1000);
  if (!(await p.$('#hall'))) fail('hall container');
  if (errors.length) fail('errors: ' + errors.join(' | '));
  await browser.close();
  console.log(process.exitCode ? 'smoke: FAILED' : 'smoke: all checks passed');
})();
