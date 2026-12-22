#!/usr/bin/env python3
"""Check and look up "In their own words" lines (data/saints-words.json).

    python3 tools/saints_words.py find <edition-id> <regex> [--max 12]   # list matching blocks
    python3 tools/saints_words.py block <edition-id> <n>                  # show one block and its neighbours
    python3 tools/saints_words.py check                                   # verify every entry (exit 1 on failure)

A block is a paragraph of the hosted TXT, split exactly as scripts/library.js splitText() splits it (blank-line
separated, trimmed), numbered from 0. That number is the reader's reading-p-N anchor. An entry is
{"work","edition","block","quote","by"}: the quote must appear, character for character, inside that block, where a hard line wrap in the TXT counts as one space
(the wrap is not wording; whitespace runs are collapsed on both sides).
"""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def blocks(edition):
    lib=json.load(open(ROOT/'data/library.json'))
    for w in lib['works']:
        for e in w['editions']:
            if e['id']==edition and e.get('text'):
                raw=(ROOT/e['text']).read_text(encoding='utf-8')
                return [p.strip() for p in re.split(r'\n\s*\n',raw.replace('\r',''))if p.strip()],w,e
    raise SystemExit('no hosted edition '+edition)
def check(D=None,saints=None):
    D=D if D is not None else json.load(open(ROOT/'data/saints-words.json'))
    bad=[]
    for sid,x in D.items():
        if sid.startswith('_'):continue
        if saints is not None and sid not in saints:bad.append(sid+': not a saint in the guide');continue
        try:B,w,e=blocks(x['edition'])
        except SystemExit as err:bad.append('%s: %s'%(sid,err));continue
        if w['id']!=x['work']:bad.append(sid+': work does not own edition')
        first=next((ed['id'] for ed in w['editions'] if ed.get('text')),None)
        if first!=x['edition']:bad.append('%s: reader opens %s, entry uses %s'%(sid,first,x['edition']))
        n=x['block']
        if not(0<=n<len(B)) or x['quote'] not in ' '.join(B[n].split()):bad.append('%s: quote not found verbatim in block %s of %s'%(sid,n,x['edition']))
        q=x['quote']
        if q!=' '.join(q.split()):bad.append(sid+': quote has unnormalized whitespace')
        if len(q)>320 or len(q)<30:bad.append(sid+': quote length %d outside 30 to 320'%len(q))
        if '\u2014' in q or '\u2013' in q:pass  # dashes inside quoted texts stay as given
        if not x.get('by'):bad.append(sid+': missing "by" (who speaks, and why it is the saint)')
    return bad
if __name__=='__main__':
    a=sys.argv[1:]
    if not a:raise SystemExit(__doc__)
    if a[0]=='find':
        B,w,e=blocks(a[1]);rx=re.compile(a[2],re.I);m=int(a[a.index('--max')+1]) if '--max' in a else 12;c=0
        for i,p in enumerate(B):
            if rx.search(p):
                print('[%d] %s\n'%(i,p[:400].replace('\n',' ')));c+=1
                if c>=m:break
    elif a[0]=='block':
        B,w,e=blocks(a[1]);n=int(a[2])
        for i in range(max(0,n-1),min(len(B),n+2)):print('[%d] %s\n'%(i,B[i][:900]))
    elif a[0]=='check':
        bad=check();print('\n'.join(bad) or 'ok');sys.exit(1 if bad else 0)
