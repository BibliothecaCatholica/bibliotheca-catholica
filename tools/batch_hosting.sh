#!/usr/bin/env bash
# Combine several hosting branches into one batch branch with a single rebuild (docs/OPERATIONS.md, "Batching hosting PRs").
#
#   tools/batch_hosting.sh <batch-branch> <host-branch>...      e.g. claude/batch-1 claude/host-devout claude/host-castle
#
# Starts from origin/main, merges each branch, and on conflict resolves ONLY generated files (linguist-generated
# pages, pagefind/, build.json, docs/static-pages.txt, root index.html) by taking the batch side, because the rebuild
# rewrites them. Any other conflicted file stops the run so a person resolves it (for example data/library.json,
# data/covers.json, or the shared tools/lexicon word lists). Then runs the build, static, and study steps once,
# commits the regenerated output, and checks for drift. Pushes nothing.
# data/published/<slug>.json shards differ per edition, so they merge cleanly; the build reassembles data/pdfs.json,
# data/r2-manifest.json, and docs/R2-INVENTORY.md (git-ignored) first.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n 2,3p "$0" | sed 's/^# \?//'; exit 2; }
batch=$1; shift
git diff --quiet && git diff --cached --quiet || { echo "working tree not clean" >&2; exit 1; }
git fetch -q origin main "$@"
git checkout -q -B "$batch" origin/main
for b in "$@"; do
  echo "== merging $b"
  if git merge --no-edit "origin/$b" >/dev/null 2>&1; then continue; fi
  git diff --name-only --diff-filter=U > .batch-unmerged
  # One check-attr call for all conflicted paths; generated ones are taken from the batch side in bulk.
  git check-attr linguist-generated --stdin < .batch-unmerged | awk -F': ' '$3=="true"{print $1}' > .batch-gen
  grep -E '^(index\.html$|study/index\.html$|pagefind/|build\.json$|docs/static-pages\.txt$|sitemap\.xml$|robots\.txt$|404\.html$)' .batch-unmerged >> .batch-gen || true
  sort -u .batch-gen -o .batch-gen
  sort -u .batch-unmerged | comm -23 - .batch-gen > .batch-manual
  if [ -s .batch-manual ]; then
    echo "STOP: $b has conflicts in source files; resolve by hand, then rerun the rest:" >&2
    sed 's/^/  /' .batch-manual >&2; rm -f .batch-unmerged .batch-gen .batch-manual; exit 1
  fi
  xargs -a .batch-gen -d '\n' git checkout --ours -- 2>/dev/null || true
  rm -f .batch-unmerged .batch-gen .batch-manual
  git add -A
  git commit -q --no-edit
done
echo "== rebuilding once"
npm run build >/dev/null && python3 tools/build_static.py >/dev/null && npm run build:study >/dev/null
git add -A
git diff --cached --quiet || git commit -q -m "Rebuild generated output for batch $batch"
bash tools/validate.sh --drift
echo "batch ready on $batch"
