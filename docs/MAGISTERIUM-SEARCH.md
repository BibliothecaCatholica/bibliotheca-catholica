# Magisterium AI in the quote finder

Written Dec 28, 2026. Permission and rules come from Magisterium AI's CTO (email of Dec 24, 2026).

## What it does
When `/quote-finder/` finds neither an exact nor a close match (a close match in different wording counts as found in our library), `scripts/quote-finder.js` asks `/api/magisterium-search?q=<line>`.
That Cloudflare Pages Function (`functions/api/magisterium-search.js`) calls Magisterium AI's Search API and returns up to five passages.
They appear in their own section, **Powered by Magisterium AI** (plain text linked to magisterium.com, no logo until their brand guide arrives), apart from our own results.
Passages are shown exactly as returned, with the source they name. We do not use Chat, so no composed answer is shown.

## What is needed to turn it on (nothing in the repository)
1. A Magisterium AI developer account and API key (https://www.magisterium.com/developers). Micah or their assistant creates it; no one else should.
2. In Cloudflare Pages, project `bibliotheca-catholica`, Settings, Variables and Secrets, Production: add the secret `MAGISTERIUM_API_KEY`. Without it the function answers 503 (also to `?status=1`), the page keeps its old promise that nothing typed leaves the browser, and the section never appears. The privacy wording switches to the Magisterium AI version only when the status check says the search is on. If the free quota runs out or the service fails, the section quietly stays hidden and our own result stands.
3. Check the response once against a live key: `normalize()` reads `results[]` with `text|content|passage`, and a source from `citation|source|document`, with `url|link`. Adjust that one function if the real field names differ.
4. Optional: a Cloudflare rate-limiting rule on `/api/magisterium-search` (Pro includes one) to cap cost.

## Cost (pricing as read Dec 22 to 23; see project notes)
Free Preview tier: 100 requests a day. Pay as you go: Search $4.00 per 1,000 requests (up to 20 results), $8.00 per 1,000 (up to 75); we ask for five. Answers are cached for an hour, so a repeated line costs once. No spending cap was found in their public docs.

## Rules kept
- The key lives only in the Pages secret; never in a page, the repository, or a response.
- Only the pasted line is sent. The page says so, beside the form and in "What this can and cannot tell you".
- Their output is not altered; the section is labelled and kept apart from library results.
- Brief caching (one hour) is allowed in writing; nothing is stored about who asked.
- The label appears on the quote finder only, not site-wide.
- Deploys: a Pages git build picks up `functions/` at the repository root. A `wrangler pages deploy dist` upload must be run from the repository root so it finds `functions/` too (and the secret must exist on the project).

## Live test once the key is set (after the build is live)
1. Not in our books: paste `The joys and the hopes, the griefs and the anxieties of the men of this age` (Gaudium et Spes 1) at /quote-finder/. Expect "Not found in the ... editions hosted here", then a "Powered by Magisterium AI" section with passages, and the form note about the line being sent to Magisterium AI.
2. In our books: paste `Our Father, who art in heaven; Hallowed be Thy name; Thy Kingdom come`. Expect "Found word for word", no Magisterium AI section, nothing sent.
3. Status check: `/api/magisterium-search?status=1` answers 200 `{"enabled":true}` with the key, 503 without it.
If the section stays hidden on test 1, the function answered with an error or an unfamiliar shape: look at the response of `/api/magisterium-search?q=<the line>` in the browser's network tab and adjust `normalize()`.
Docs could not be read from the build sandbox (magisterium.com returns 429 to it), so the field names in `normalize()` are unverified guesses until this test is run.

## Diagnostics and cap (Dec 29, 2026)
- `/api/magisterium-search?q=<line>&shape=1` returns the upstream status, the body field names we sent, and the response with every value removed (keys, types, lengths). No text, no headers, no key. It counts against the daily cap like a normal search. Remove it once `normalize()` is confirmed.
- Daily cap: `MAGISTERIUM_DAILY_CAP` (default 80) per Cloudflare location, kept in the cache, so it is a best-effort guard, not a global limit. Add a Cloudflare rate-limiting rule on `/api/magisterium-search` as the real guard.
- Empty answers are never cached.
