/* GET /downloads/epub/<file>: Cloudflare Pages Function for retired content-hashed EPUB redirects.
 *
 * Moved out of `_redirects` on January 1, 2027 because 1,148 EPUB hash renames pushed `_redirects`
 * to 1,674 / 2,000 rules. Active EPUB files are served directly as static assets (or from R2);
 * this Function looks up retired filenames in /data/epub-redirects.json and returns a single-hop 301.
 */
let _cache = null;

async function loadMap(env, reqUrl) {
  if (_cache) return _cache;
  const url = new URL('/data/epub-redirects.json', reqUrl);
  const res = env && env.ASSETS ? await env.ASSETS.fetch(url) : await fetch(url);
  if (!res.ok) return {};
  _cache = await res.json();
  return _cache;
}

export async function handle(request, env, next, deps) {
  const map = (deps && deps.map) || (await loadMap(env, request.url));
  const pathname = new URL(request.url).pathname;
  const prefix = '/downloads/epub/';
  if (pathname.startsWith(prefix)) {
    const file = decodeURIComponent(pathname.slice(prefix.length));
    const dest = Object.prototype.hasOwnProperty.call(map, file) ? map[file] : null;
    if (dest && dest.startsWith('/downloads/epub/')) {
      return new Response(null, {
        status: 301,
        headers: {
          Location: new URL(dest, request.url).toString(),
          'Cache-Control': 'public, max-age=86400',
        },
      });
    }
  }
  return next ? next() : new Response('Not Found', { status: 404 });
}

export function onRequest(context) {
  return handle(context.request, context.env, context.next);
}
