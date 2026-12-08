#!/usr/bin/env python3
"""Download the Catholic Encyclopedia (1913), volumes 1 to 15, from English Wikisource through the MediaWiki API.

Owner approval: December 7, 2026 (first reference download, this source only). Fetches the Page: namespace wikitext of
each scanned page with its revision id and proofread quality; never the HTML. Serial, 50 titles a request, one second
between requests, maxlag=5, a generic client name. Writes pages.jsonl.gz and fetch-log.json into OUT. Stops before
going past MAX_BYTES of wikitext.
usage: python3 fetch_ce1913.py OUT"""
import gzip, hashlib, json, sys, time, urllib.parse, urllib.request
from pathlib import Path

API = 'https://en.wikisource.org/w/api.php'
UA = 'BibliothecaCatholica-reference/0.1 (+https://bibliothecacatholica.com)'
VOLUMES = range(1, 16)  # 16 is the index volume, 17 the 1922 supplement: not part of this approval
MAX_BYTES = 400 * 1024 * 1024


def call(params):
    params = {**params, 'format': 'json', 'formatversion': '2', 'maxlag': '5'}
    url = API + '?' + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r:
                d = json.loads(r.read())
            if d.get('error', {}).get('code') == 'maxlag':
                time.sleep(10); continue
            assert 'error' not in d, d['error']
            time.sleep(1)
            return d
        except (OSError, ValueError) as e:
            print('retry', attempt, e, flush=True); time.sleep(15 * (attempt + 1))
    raise SystemExit('API kept failing; stopped')


def titles(prefix):
    out, cont = [], {}
    while True:
        d = call({'action': 'query', 'list': 'allpages', 'apnamespace': '104', 'apprefix': prefix, 'aplimit': '500', **cont})
        out += [p['title'] for p in d['query']['allpages']]
        if 'continue' not in d:
            return out
        cont = d['continue']


def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    started = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    all_titles = []
    for v in VOLUMES:
        t = titles(f'Catholic Encyclopedia, volume {v}.djvu/')
        print('volume', v, len(t), 'pages', flush=True)
        all_titles += t
    n = size = 0
    quality = {}
    with gzip.open(out / 'pages.jsonl.gz', 'wt', encoding='utf-8') as f:
        for i in range(0, len(all_titles), 50):
            d = call({'action': 'query', 'prop': 'revisions|proofread', 'rvprop': 'content|ids', 'rvslots': 'main',
                      'titles': '|'.join(all_titles[i:i + 50])})
            for p in d['query']['pages']:
                if 'revisions' not in p:
                    continue
                text = p['revisions'][0]['slots']['main']['content']
                q = (p.get('proofread') or {}).get('quality')
                quality[q] = quality.get(q, 0) + 1
                f.write(json.dumps({'title': p['title'], 'revid': p['revisions'][0]['revid'], 'quality': q, 'text': text},
                                   ensure_ascii=False) + '\n')
                n += 1; size += len(text.encode('utf-8'))
            if size > MAX_BYTES:
                raise SystemExit(f'stopped: over {MAX_BYTES} bytes after {n} pages')
            if i % 1000 == 0:
                print(i, n, size, flush=True)
    sha = hashlib.sha256((out / 'pages.jsonl.gz').read_bytes()).hexdigest()
    log = {'source': 'ce1913-wikisource', 'what': 'Catholic Encyclopedia (1913), volumes 1-15, Page: namespace wikitext, English Wikisource',
           'api': API, 'client': UA, 'started': started, 'finished': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
           'titles': len(all_titles), 'pages': n, 'wikitextBytes': size, 'file': 'pages.jsonl.gz',
           'fileBytes': (out / 'pages.jsonl.gz').stat().st_size, 'sha256': sha,
           'quality': {str(k): v for k, v in sorted(quality.items(), key=lambda x: str(x[0]))},
           'approval': 'owner, 2026-12-07, first reference download (this source only)'}
    (out / 'fetch-log.json').write_text(json.dumps(log, indent=1))
    print(json.dumps(log), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
