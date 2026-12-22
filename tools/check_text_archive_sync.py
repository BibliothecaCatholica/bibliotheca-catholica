#!/usr/bin/env python3
"""List hosted editions that are not yet in the bibliotheca-texts delivery copy.

Usage: python3 tools/check_text_archive_sync.py [MANIFEST]
MANIFEST is a path to manifest.json in a bibliotheca-texts checkout, or a URL.
It defaults to the live https://texts.bibliothecacatholica.com/manifest.json.
Exits 1 when editions are missing, so it can gate a hosting routine. Run
tools/build_text_archive.py --output <checkout> to export them. The exporter
never deletes, so retired editions stay in the archive and are not reported.
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = 'https://texts.bibliothecacatholica.com/manifest.json'


def main(argv):
    source = argv[1] if len(argv) > 1 else DEFAULT
    if source.startswith('http'):
        manifest = json.load(urllib.request.urlopen(source, timeout=60))
    else:
        manifest = json.loads(Path(source).read_text())
    archived = {d['editionId'] for d in manifest['documents']}
    library = json.loads((ROOT / 'data/library.json').read_text())
    missing = [(w['id'], e['id']) for w in library['works'] for e in w['editions']
               if e.get('text') and e['id'] not in archived]
    print(f'{len(archived)} editions in the archive, {len(missing)} hosted editions missing')
    for work, edition in missing:
        print(f'  {work} / {edition}')
    return 1 if missing else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
