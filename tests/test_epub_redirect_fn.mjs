// Unit test for functions/downloads/epub/[file].js (run with: node tests/test_epub_redirect_fn.mjs)
import assert from 'node:assert/strict';
import { handle } from '../functions/downloads/epub/[file].js';

const map = {
  'old-book.aaaa11112222.epub': '/downloads/epub/new-book.bbbb33334444.epub',
};

// 1. Mapped retired EPUB -> 301 single-hop redirect with cache header
{
  const req = new Request('https://bibliothecacatholica.com/downloads/epub/old-book.aaaa11112222.epub');
  const res = await handle(req, {}, () => new Response('miss', { status: 404 }), { map });
  assert.equal(res.status, 301);
  assert.equal(res.headers.get('Location'), 'https://bibliothecacatholica.com/downloads/epub/new-book.bbbb33334444.epub');
  assert.equal(res.headers.get('Cache-Control'), 'public, max-age=86400');
}

// 2. Unknown / active EPUB -> falls through to next()
{
  let called = false;
  const req = new Request('https://bibliothecacatholica.com/downloads/epub/active-book.cccc55556666.epub');
  const res = await handle(req, {}, () => {
    called = true;
    return new Response('asset', { status: 200 });
  }, { map });
  assert.equal(called, true);
  assert.equal(res.status, 200);
}

// 3. Prototype property name must not trigger redirect
{
  const req = new Request('https://bibliothecacatholica.com/downloads/epub/constructor');
  const res = await handle(req, {}, () => new Response('miss', { status: 404 }), { map });
  assert.equal(res.status, 404);
}

console.log('test_epub_redirect_fn: 3 passed, 0 failed');
