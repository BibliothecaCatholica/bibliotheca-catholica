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
