#!/usr/bin/env python3
"""Typeset PDFs of the hosted editions: build each from its published EPUB (tools/build_pdf.py), upload it to R2 under a
content-hashed key (pdf/<work>-<edition>.<sha256[:12]>.pdf, immutable), verify it, and record it in data/pdfs.json.

`python3 tools/build_epub.py --publish` (part of `npm run build`) reads data/pdfs.json and adds a `pdf` entry to an edition's
row in data/epubs.json only while the record's `epubSha256` still matches the published EPUB, so a rebuilt EPUB drops the PDF
link until the PDF is made again. PDF bytes are not stable across Chromium versions, which is why the record, not a rebuild,
is what the site follows.

  python3 tools/publish_pdfs.py pg-130 pg-3296            # build only, into /tmp/bc-pdf-build (dry run)
  CLOUDFLARE_API_TOKEN=proxy-injected python3 tools/publish_pdfs.py pg-130 --apply   # upload, verify, record
Owner approval for R2 writes applies (R2-RUNBOOK.md in the private bibliotheca-ops repository, site-notes/docs/); nothing is uploaded without --apply.
"""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_pdf  # noqa: E402
import published  # noqa: E402
import r2_upload  # noqa: E402

CACHE = 'public, max-age=31536000, immutable'


def load():
    return published.load_pdfs()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('editions', nargs='+')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--rebuild', action='store_true', help='make a new PDF even where one is recorded for this EPUB (a changed PDF layout or notice)')
    ap.add_argument('--out', default='/tmp/bc-pdf-build')
    a = ap.parse_args()
    manifest = published.load_manifest()
    epubs = json.loads((ROOT / 'data/epubs.json').read_text())['epubs']
    rec = load()
    client = r2_upload.client_from_env(manifest) if a.apply else None
    for ed in a.editions:
        e = epubs[ed]
        if not a.rebuild and rec['pdfs'].get(ed, {}).get('epubSha256') == e['sha256']:
            print('skip   %s (recorded for this EPUB)' % ed)
            continue
        pdf = build_pdf.build(ed, a.out)
        body = pdf.read_bytes()
        digest = hashlib.sha256(body).hexdigest()
        key = 'pdf/%s-%s.%s.pdf' % (e['work'], ed, digest[:12])
        r2_upload.check_key(key)
        print('built  %s %.1f MB -> %s' % (ed, len(body) / 1e6, key))
        if not a.apply:
            continue
        client.put(key, body, 'application/pdf', CACHE)
        got, n, ctype, cache = client.get(key)
        if (got, n) != (digest, len(body)) or (ctype or '').split(';')[0] != 'application/pdf' or cache != CACHE:
            raise SystemExit('verification failed for %s; roll back with tools/r2_upload.py --delete %s --apply' % (key, key))
        rec['pdfs'][ed] = {'key': key, 'url': manifest['publicBase'].rstrip('/') + '/' + key, 'sha256': digest, 'size': len(body),
                           'epubSha256': e['sha256']}
        published.save_pdfs(rec)
        print('upload %s verified' % key)


if __name__ == '__main__':
    main()
