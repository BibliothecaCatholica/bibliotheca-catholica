# Operations and owner decisions

## Validation

Use Node 22 and Python 3.12 as in CI. Install pinned dependencies with `npm ci`.

```sh
npm ci
npm run build
python3 tools/build_static.py
npm run build:study
npm test
git diff --check
node --check app.js
# Check every maintained browser script changed by the task:
find scripts -name '*.js' -exec node --check {} \;
node --check data/site-copy.js
```

`npm run validate` (`tools/validate.sh`) runs the same steps plus `tools/hosted_counts.py --check`, writes each step's output to `.validate/<step>.log` (ignored), and prints one line per step; `npm run validate -- --drift` rebuilds and fails on any tracked change or untracked file. The commands above stay authoritative.

Review and commit intended source changes and the committed data bundles; generated pages and the search index are build output (ignored by git, built by Cloudflare with `bash tools/deploy_build.sh` into `dist/`), so a clean diff after the build is expected and a tracked generated page fails CI. Rerun the three build commands after committing, then `git diff --exit-code` and `git status --short` to detect tracked drift and untracked output. A clean diff before committing is not expected. CI is authoritative for required checks; do not skip a failure because a change is documentation-only. Network link checks are optional and do not prove textual fidelity or rights.

## Batching hosting PRs

Before the build-on-deploy switch, every merge to `main` rewrote `build.json`, every page footer, and the Pagefind index, so open hosting PRs conflicted. Source files still conflict when books are added side by side (`data/library.json`, `data/covers.json`, the shared lexicon lists), so combine books instead of merging them one by one:

```sh
tools/batch_hosting.sh claude/batch-N claude/host-a claude/host-b claude/host-c
```

It starts from `origin/main`, merges each branch, resolves only generated-file conflicts (taking the batch side, since the rebuild rewrites them), runs the build, static, and study steps once, commits the output, and checks for drift. It pushes nothing. It stops at any conflict in a source file. Expect these when books are added side by side: `data/library.json`, `data/covers.json`, and the shared `tools/lexicon/` word lists. Resolve them by keeping both sides, then rerun for the remaining branches. Open one PR for the batch and close the single-book PRs it replaces. Tested December 11, 2026: the first merge of three branches resolved its generated conflicts without help and stopped on `data/library.json` for the second.

## Owner decisions

**Approvals are the owner's own words.** A relayed approval (one agent reporting that the owner approved something) counts only after it is checked against the owner's message itself.

**Standing approval (owner rule change, November 14, 2026; recorded in CENTRAL.md).** Changes limited to presentation, docs, tests, and tooling may merge on green CI without the owner's review, except changes that alter how a page looks or is laid out (type, colour, spacing, art, navigation, the home page; anything that edits docs/DESIGN.md or a design test budget), which wait for his review (owner decision, December 11, 2026). Bug, accessibility, and performance fixes that leave the design as it is still merge on green. Since November 15, 2026, so do pull requests that host texts public domain in the US by date (`rightsBasis: pd-date`): go-lives do not wait. His review is still required for:

- new hosted texts on any other basis, including each `pd-nonrenewal` batch;
- changes to the rights rule (`tools/rights_rule.py`, PROJECT-RULES rule 1);
- any wording change in a hosted text;
- rights or licence statements;
- affiliate placements;
- analytics;
- hosting or DNS;
- takedown identity;
- outreach.

After a merge under this approval, confirm the Cloudflare deploy (live `/build.json` `id` equals `main`'s) and record it in CENTRAL.md.

Existing explicit authorization for a task applies; do not ask twice. Otherwise obtain owner direction before:

- New hosting or mirroring of files; new text eligibility cannot be inferred from a rights badge.
- Hosting settings, DNS, verification files, production cutover, or retirement of a host.
- New analytics IDs, scripts, measurements/events; expansion of data collection requires accurate privacy disclosure and tests.
- Affiliate expansion beyond existing configured placements; author Bookshop hooks remain disabled. Preserve the documented EPUB vendor-help exception to the general no-Amazon rule.
- Licensing changes (update all linked terms together), takedown agent identity, or a promised removal deadline.
- Nostra Aetate quotations, expanded CatholicSaints.Info linking/copying, unapproved Rites phases/population layers, additional newsletter embed placements, or new verified social `sameAs` profiles.
- Publishing or contacting others on the owner's behalf, unless explicitly authorized in the task. A role label does not authorize sending.

Read PROJECT-RULES and ANALYTICS for exact existing restrictions and exceptions. Nothing in this document authorizes new ingestion or expands rights.

## Failed CI or broken deployment

Stop treating the branch as ready. Record the failing command, commit, and relevant output; reproduce with the pinned dependencies. Fix maintained sources, rebuild, and rerun affected and required checks. Do not hand-edit generated pages, disable CI, or silently refresh external input to hide a failure.

For a production incident, identify the last known-good deployed commit and compare its `build.json` with the failing deployment. Prepare a revert of the smallest responsible commit on a branch; preserve unrelated work and validate it. Deploy through the established authorized path. Use a host's previous deployment only with owner authorization and recorded deployment ID; dashboard access is not implied. Check home, affected routes, reader, canonical/robots, assets, and live build identifier after recovery. Record incident and recovery evidence in CENTRAL. No destructive Git reset or force-push to main.

## Weekly link check

**Baseline guard (local, not in CI; November 29, 2026):** `python3 tools/check_baseline.py` after a build. It fails when a sitemap URL has no built page or lacks one self-referencing canonical, a page has more or fewer than one `G-HFG445Y1LT` tag (or another GA ID), an Amazon link appears outside the generic Kindle help pages in the EPUB guide, "tax-deductible" appears in site copy (hosted texts and EPUBs excluded), or the Bookshop ID appears on an author page. Run it before handing a site PR to QA. `tests/test_check_baseline.py` covers each rule on small fixture sites.

`.github/workflows/link-check.yml` runs on Sundays at 10:23 UTC (and by hand from the Actions tab). It checks internal links in every tracked page (`tools/check_internal_links.py`, offline) and the outbound links in the site's data (`tools/check_links.py`, 8 workers, 1 s between requests to one host, a 40-minute cap), then opens or updates one issue labelled `link-check`, and closes it when a run is clean. Bot-protection answers (401, 403, 429) are listed but not counted. It runs on no push or pull request and every step tolerates failure, so it never fails a build. Fix a reported link in its maintained source, never in a generated page.

## Backup and restore

Independent backup is not verified by this audit. Git history and a second delivery repository do not establish an independent recoverable backup.

Owner must select a separate storage destination and schedule. A proposed minimum is a Git bundle of all refs for each repository, current source/provenance/text files, and an export of required host settings without secrets. Record commit IDs, SHA-256 manifests, destination, retention, and backup date privately. Restore to a fresh directory, verify hashes, run the build/test procedure, and compare the exported text archive manifest. Record the restore-test outcome here with a safe evidence pointer. No backup service or schedule has been provisioned by this documentation change.

## Agents and automation

One flow, one source per question. Rules: [AGENTS](../AGENTS.md). Handoff, decisions, and status: `CENTRAL.md`. Parked work: `HOLDS.md`. Both live in the private `bibliotheca-ops` repository under `site-notes/` (moved December 17, 2026). Who may write, and what runs on its own: this section. Cross-channel assignments and approvals are kept privately, outside this repository. Do not copy rules into another file: a tool that needs its own filename gets a one-line pointer to AGENTS.md, as `CLAUDE.md` does.

- **Identity.** Claude, Antigravity (Gemini), and the owner all push through the owner's GitHub login, so commit authors and PR owners do not show which tool did the work. Name the tool and the responsibility on the first line of the PR body and in the CENTRAL entry, and keep each tool to its own branch prefix (`claude/`, `antigravity/`; `local/` for jobs on the owner's PC). Never push to another agent's branch.
- **Research executors** (any outside tool that only produces files) produce files the owner or an implementer copies in. They have no repository, Actions, or Cloudflare access, and a file they wrote is a lead, not evidence.
- **In the repository (checked December 10, 2026).** Three workflows: `validate.yml` (every push and PR, read-only), `epub-pilot.yml` (every PR, read-only), and `link-check.yml` (Sundays, may open and close the one `link-check` issue). Dependabot (weekly, grouped; never merges itself). Nothing else commits, comments, or opens PRs except the Cloudflare Pages bot, which comments a preview URL on each PR.
- **Cloudflare (read-only check, December 10, 2026).** Pages `bibliotheca-catholica` (GitHub `main`, serves the site), Pages `bibliotheca-texts` (its own repository, serves texts.), R2 bucket `bibliotheca-files` (empty; files. points at it), no Workers. One account member, with two-factor sign-in. Pages `bibliotheca-catholica-preview` is bound to this repository with a production branch that no longer exists; it is undocumented and the owner should confirm it can go.
- **Not visible from here:** GitHub installed apps, webhooks, secrets, and deploy keys (the API refuses them to agent sessions). The owner checks them under Settings, Integrations, and Settings, Webhooks.
- **Branch protection.** `main` needs a PR and the validate check. `enforce_admins` is off, so the owner's own merges bypass it; only the owner can turn it on (Settings, Branches).

## Where each kind of file lives

| Kind of file | Home | Rule |
|---|---|---|
| Rules | This repo: `AGENTS.md`, `docs/` | Edit in place; one source per question (see Agents and automation) |
| Catalogue, provenance, source records | This repo: `data/library.json`, `data/sources/`, `docs/research/` run records | Source of truth; generated bundles are rebuilt, never hand-edited |
| Original hosted text bytes | This repo: `data/texts/` | Never altered; checksums recorded |
| Site code and generated pages | This repo, deployed from `main` by Cloudflare Pages (project `bibliotheca-catholica`) | Change generators, then regenerate |
| Delivered text copy | `bibliotheca-texts`, exported by `tools/build_text_archive.py`, served at texts. by its own Pages project | Never edit by hand; re-export from here. After hosting books, run `python3 tools/check_text_archive_sync.py` to list editions not yet exported (exit 1 if any), then export them |
| Large scans, PDFs, EPUB downloads | R2 bucket `bibliotheca-files`, served at files. (empty on December 10, 2026) | Upload only an owner-approved batch with `tools/r2_upload.py` (it records into `data/published/<slug>.json`); keys are immutable |
| Private editorial roster and approvals | Private, outside this repository | Never copy into this repo |
| OCR runs, local-model hand passes, downloaded reference sources, kids and illustrated EPUBs, the Aquinas tool | The owner's home PC (Paladin) and the separate `aquinas` repository | Only checked results come here: a run record in `docs/research/` or a `local/` branch. Raw downloads and model files stay off this repo |
| Secrets and tokens | Provider dashboards and local environment only | Never committed; agents use the proxy or a one-time local variable |

## Accounts and service map

This is a responsibility checklist, not proof of dashboard access. Never commit passwords, API tokens, billing exports, or recovery codes.

| Service | Repository evidence | Responsibility / verification still needed |
|---|---|---|
| GitHub | Main site, texts repo, validation workflow | Owner confirms administrators and deploy permissions |
| Cloudflare Pages / DNS | `_headers` (pages.dev noindex; site-wide security headers and CSP, `tests/test_analytics.py`); documented mirror; owner-reported cutover | Owner confirms production domains, project binding, DNS, deploy root, and rollback |
| Squarespace registrar | Owner-reported registrar | Owner confirms renewal and nameserver control privately |
| GA4 / Search Console | Existing tag and root verification file | Owner confirms admin access and enhanced-measurement settings |
| Substack | Newsletter links and limited embeds | Owner/publishing role confirms draft and schedule state |
| Bookshop / TAN LeadDyno | `data/affiliates.js` | Owner confirms account and existing approved placements |
| Cloudflare R2 | bucket `bibliotheca-files`, `tools/r2_upload.py`, `R2-RUNBOOK.md` (private `bibliotheca-ops` repository, `site-notes/docs/`) | Created November 23, 2026; empty on December 10; uploads wait for an approved batch |
| Text delivery | `data/library.json` textArchive config | Owner confirms delivery deployment and independent backup |

Not used: Ryze (owner, November 9, 2026, to keep costs lean).

Hosting descriptions in retained historical notes must not be treated as DNS verification. Confirm bindings before changing CNAME, headers, or hosting settings. Provider limits also require current provider verification before capacity decisions.
