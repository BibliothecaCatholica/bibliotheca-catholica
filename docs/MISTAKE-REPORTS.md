# "Spotted a mistake?" reports

A quiet link on every chapter page and in the reading room's menu opens a small form (scripts/cite.js) that is already filled with the
work, part, edition, page address and any words the reader selected. It posts to functions/api/mistake.js.

**Kept:** exactly the fields on the form (work, edition, part, page address, the words as they stand, what they should say, and a
contact line only if the reader types one) and the time. **Not kept:** IP address, cookie, user agent, referrer. Reports sit in the
Pages KV binding `MISTAKES` and Cloudflare deletes each after 180 days. A person checks every report against the scan before any
hosted word changes. A hidden field catches form-filling bots; add a Cloudflare rate-limiting rule on `/api/mistake`.

**Setup still to do (after Micah approves):** create the KV namespace, bind it as `MISTAKES` on the Pages project, add the rate rule, and
add to the privacy page: "If you send a report from a text, we keep what you typed on the form, the page it came from, and the time,
for up to 180 days to correct the text. We do not set cookies or ask you to make an account."

# Page-check line

`pageCheck: {pages, words, slips, date, record}` on an edition in data/library.json shows one line on its book page:
"Page check: N pages read in full against the scan, S slips in W words (P% right). Not a full proofread." Only where a real
check is on record (the page-check ledgers). The PC's known-words read score is never used.
