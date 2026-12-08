#!/usr/bin/env python3
"""Same approved source (ce1913-wikisource): the article titles of the Catholic Encyclopedia (1913) on Wikisource,
with page and revision ids, through the API. usage: python3 fetch_titles.py OUT  (OUT holds fetch_ce1913.py's files)"""
import gzip, hashlib, json, sys, time
from pathlib import Path
from fetch_ce1913 import call, UA, API

out = Path(sys.argv[1])
PREFIX = 'Catholic Encyclopedia (1913)/'
rows, cont = [], {}
while True:
    d = call({'action': 'query', 'generator': 'allpages', 'gapnamespace': '0', 'gapprefix': PREFIX, 'gaplimit': '500',
              'gapfilterredir': 'nonredirects', 'prop': 'info', **cont})
    rows += [{'title': p['title'], 'pageid': p['pageid'], 'revid': p['lastrevid']} for p in d.get('query', {}).get('pages', [])]
    if 'continue' not in d:
        break
    cont = d['continue']
rows.sort(key=lambda r: r['title'])
with gzip.GzipFile(out / 'titles.jsonl.gz', 'wb', mtime=0) as f:
    f.write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode('utf-8'))
log = {'source': 'ce1913-wikisource', 'what': 'article titles of the Catholic Encyclopedia (1913)', 'api': API, 'client': UA,
       'finished': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'titles': len(rows), 'file': 'titles.jsonl.gz',
       'fileBytes': (out / 'titles.jsonl.gz').stat().st_size, 'sha256': hashlib.sha256((out / 'titles.jsonl.gz').read_bytes()).hexdigest()}
(out / 'fetch-titles-log.json').write_text(json.dumps(log, indent=1))
print(json.dumps(log))
