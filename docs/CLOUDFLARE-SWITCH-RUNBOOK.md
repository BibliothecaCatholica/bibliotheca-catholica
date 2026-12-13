# Cloudflare build-on-deploy switch runbook

Round 8 and 9, Job E (November 23, 2026); readiness updated December 13, 2026. The steps to switch the production Pages project
`bibliotheca-catholica` from serving the committed repository to building on deploy (`bash tools/deploy_build.sh` into `dist/`, from
#135 and #138, both now on `main`). **Only on Micah's go.** The runbook first said not before December 27, 2026, to keep the Advent
run safe; on December 13 Micah asked to make the switch that day if it can be done, so the date is his to lift. Micah (or Business)
makes every Cloudflare setting change; nothing in this runbook touches DNS, the domain registrar, or R2. Plan and parity proof:
`docs/plans/build-on-deploy-plan.md`.

## Readiness record (December 13, 2026)

Repository steps 1 to 5 below are done on `main` `03af3644b1` (merge of #285):

- #135 and #138 are merged; `tools/deploy_build.sh`, `tools/assemble_dist.py`, and `tools/compare_tree.py` are on `main`.
- Parity proof (step 2): 6,692 generated files deleted (the plan section 6 set), `bash tools/deploy_build.sh` ran in 2 minutes 3 seconds,
  and `compare_tree.py` reported `MATCH: 9530 files identical by sha256` (0 missing, 0 extra, 0 changed). `git status` was clean afterwards.
- The same build ran again with networking off after `npm ci` and with a bare Python (no third-party packages): same 9,530-file match.
  The build needs only `npm ci` from the network and the Python standard library.
- Step 3: every listed file is in `dist/`; `_headers` has the `*.pages.dev` noindex rules, the CSP, and `Permissions-Policy`; `drafts/`
  (43 entries) is noindex, disallowed in `robots.txt`, and absent from the sitemap.
- Step 4: each of the 6,688 HTML pages has exactly one GA4 tag; `dist/build.json` id `bc-a4fc27a04ab2` equals the committed id;
  6,644 sitemap URLs in `dist/` and in the committed sitemap. No repository-only paths are in `dist/`.
- Run with Node 22.23.5 and Python 3.13.18. CI uses Python 3.12; the result was byte-identical, but set `PYTHON_VERSION=3.12` as step 6
  says. The repository has no `.node-version` or `.python-version` file, so the environment variables are what pin the versions.
- Not checked from the readiness session: the live site (`/build.json` id and response headers), which that session could not reach.
  Check it first (step A below).
- Any PR merged after `03af3644b1` that changes `tools/`, `src/`, `scripts/`, `styles/`, or `data/` is covered by CI's drift check, which
  rebuilds the same files, so the proof still holds for it.

## Cutover checklist for Micah (about 30 minutes)

A. Before touching Cloudflare, open `https://bibliothecacatholica.com/build.json` and note the `id`. If it equals the `id` in `build.json`
   on `main`, production is current and the comparison after the switch is clean.
B. Cloudflare dashboard, Workers & Pages, `bibliotheca-catholica`, Deployments: note the current production deployment (date and
   commit). That is the rollback target.
C. Settings, Builds: do step 6 below and write down the old values (both empty).
D. Deployments: retry the latest `main` deployment (step 7) and watch the build log finish (about 2 minutes).
E. Run the checks after the switch (below). If any fails and the cause isn't plain, roll back (one step, below) and tell Claude what
   the log or page showed.
F. Leave #280 (the removal PR) unmerged until two clean weeks have passed.

## Before the switch (repository)

1. #135 and #138 are restacked on current `main`, green in CI, and QA PASS for their head SHAs.
2. **Parity proof on that head** (plan section 4): in a fresh clone, record the SHA-256 of every committed public file, delete the
   generated files, run `bash tools/deploy_build.sh`, and run `python3 tools/compare_tree.py committed.sha dist/`. It must report
   0 missing, 0 extra, 0 changed. Record the result and the commit in the PR.
3. Check in `dist/`: `CNAME`, `.nojekyll`, `.well-known/atproto-did`, `google3b007babfa8923a4.html`, `_headers` (CSP, security headers,
   `*.pages.dev` noindex), `_redirects` (once #183 merges), `robots.txt`, `sitemap.xml`, `404.html`, `build.json`, and `drafts/` (noindex, not in the sitemap).
4. One GA4 tag per page in `dist/` (`tests/test_analytics.py` logic run against `dist/`), and the build ID in `dist/build.json` equals the
   committed `build.json` of the same commit.
5. Merge #135 and #138 **without** removing generated files from git. Production keeps serving the committed tree until step 6.

## The switch (Cloudflare, Business)

6. Pages project `bibliotheca-catholica`, Settings, Builds: build command `bash tools/deploy_build.sh`, output directory `dist`, root
   directory empty. Environment variables (production and preview): `NODE_VERSION=22`, `PYTHON_VERSION=3.12`. Record the old values
   (empty build command, empty output directory) in the change note.
7. Trigger a production deployment of `main` (Deployments, Retry deployment on the latest `main` commit, or push an empty-content
   docs commit through a normal PR).
8. No DNS, custom-domain, or R2 change is part of the switch.

## Checks after the switch (within 30 minutes)

- The deployment log shows `deploy_build.sh` finishing in about 2 minutes, with no npm or Python errors.
- `https://bibliothecacatholica.com/build.json` `id` equals `git show origin/main:build.json` `id`.
- Spot pages: `/`, `/library/`, `/work/orthodoxy/`, a chapter page, `/summa/1-1/q1/a1/`, `/saints/`, `/reading/advent-2026/`, `/study/`,
  `/credits/`, `/drafts/` (noindex), and a 404 path. Each returns 200 (the 404 path redirects as today) with one GA4 tag.
- Headers on `/`: the CSP and `Permissions-Policy` from `_headers`; on a `*.pages.dev` deployment URL: `X-Robots-Tag: noindex`.
- `https://bibliothecacatholica.com/sitemap.xml` has the same URL count as the committed one; `robots.txt` matches.
- The reader opens a hosted text (texts.bibliothecacatholica.com first, local fallback).
- No `tools/`, `tests/`, `docs/` (except `docs/CATALOG.md`), `data/sources/`, or `node_modules/` paths are served (404).

## Rollback (one step)

**Pages, Deployments: open the last deployment from before the switch and choose "Rollback to this deployment".** It serves the
previous committed-tree deployment at once, with no rebuild. Then set the build command and output directory back to empty (the
recorded old values) so the next push deploys the committed tree again. No repository change is needed to roll back, because the
generated files stay committed until the later removal PR (plan section 6), which runs only after two clean weeks on build-on-deploy.

## After two clean weeks

The removal PR (plan section 6) stops committing generated pages, updates AGENTS.md rules 6 and 8, CI, and the docs. It needs QA
and Micah's go like any hosting change.
