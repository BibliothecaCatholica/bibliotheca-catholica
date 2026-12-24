#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Cloudflare Pages has already run `npm clean-install` when it finds package-lock.json; install only when it has not.
[ -d node_modules ] || npm ci
python3 tools/assemble_published.py
# CI already rebuilds every EPUB on each pull request, so the live build reads the committed ones back (tools/build_epub.py).
BC_EPUB_FROM_FILES=1 npm run build
python3 tools/build_static.py
npm run build:study
python3 tools/assemble_dist.py
