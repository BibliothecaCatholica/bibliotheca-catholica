# Deploying the site from GitHub (draft)

Why: Cloudflare's Git build queue held the live site for hours on December 22 and 23, 2026 (one build at a time, previews ahead of production, 800+ builds in the month). This workflow builds in GitHub and uploads the finished files once per merge.

## Turning it on
1. Create a Cloudflare API token with only Account > Cloudflare Pages > Edit. Add repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.
2. In Cloudflare, Workers & Pages > bibliotheca-catholica > Settings > Builds & deployments, turn off automatic production deployments (otherwise each merge is also built on Cloudflare) and set preview deployments to None or Custom. Cloudflare says a Git-connected project cannot be converted to direct upload, so the Git link stays; only automatic deployments are paused.
3. Run the workflow once by hand with target "preview" (Actions > deploy-pages > Run workflow). It uploads to the branch `github-upload-test`; open the preview address it prints and check a book page, an EPUB, a PDF, an old redirect and the home page. Then run it once with target "production".
4. Until the two secrets exist, every run ends green with a notice and uploads nothing.

## Turning it off again
Turn automatic production deployments back on in the same settings page and disable this workflow. Nothing else changes.

## Rolling back
Workers & Pages > bibliotheca-catholica > Deployments > pick the last good production deployment > Rollback to this deployment. Or re-run this workflow on an earlier commit (Actions > Run workflow only builds the branch head, so revert the bad commit on main instead).

## Limits to know
- A deployment may hold at most 20,000 files on the Free plan (100,000 on paid plans). dist is 19,905 files on December 23, 2026. The workflow fails if it passes 20,000.
- Pull-request previews are not produced by this workflow.
