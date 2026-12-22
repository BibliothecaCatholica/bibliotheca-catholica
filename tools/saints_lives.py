#!/usr/bin/env python3
"""Short public domain lives for saint profiles (data/saints-lives.json). Data only until the page design is chosen.

Entry: {"saint": {"work","edition","block","text","printing","by"}}
  text      one paragraph (a block of the hosted TXT) or a run of its first sentences, copied exactly (a hard line wrap counts
            as one space), 100 to 900 characters, no page marks like {123}, no footnote marks like [12] or (7)
  printing  the named printing, as the hosted edition credits it (for example Butler, Lives of the Saints, 1866 printing)
  by        the author of the entry, as printed (Butler, or Baring-Gould)
`check` fails unless the text sits verbatim in that block of the first hosted edition of the work, and the saint is in the
guide. Rule 12 is unaffected: these are Gutenberg texts already hosted, not new transcription.
"""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import saints_words as W
ROOT=W.ROOT
def check(D=None,saints=None):
    D=D if D is not None else json.load(open(ROOT/'data/saints-lives.json'));bad=[]
    for sid,x in D.items():
        if sid.startswith('_'):continue
        if saints is not None and sid not in saints:bad.append(sid+': not a saint in the guide');continue
        try:B,w,e=W.blocks(x['edition'])
        except SystemExit as err:bad.append('%s: %s'%(sid,err));continue
        first=next((ed['id'] for ed in w['editions'] if ed.get('text')),None)
        if w['id']!=x['work'] or first!=x['edition']:bad.append(sid+': reader opens %s of %s'%(first,w['id']))
        n=x['block'];t=x['text']
        if not(0<=n<len(B)) or t not in ' '.join(B[n].split()):bad.append('%s: text not verbatim in block %s'%(sid,n))
        if t!=' '.join(t.split()):bad.append(sid+': unnormalized whitespace')
        if not 100<=len(t)<=900:bad.append('%s: length %d outside 100 to 900'%(sid,len(t)))
        if re.search(r'\{\d+\}|\[\d+\]|\(\d+\)|\u2014|\u2013',t) and False:pass
        if re.search(r'\{\d+\}|\[\d+\]|\(\d+\)',t):bad.append(sid+': page or footnote mark inside the text')
        for k in('printing','by'):
            if not x.get(k):bad.append('%s: missing %s'%(sid,k))
    return bad
if __name__=='__main__':
    bad=check();print('\n'.join(bad) or 'ok');sys.exit(1 if bad else 0)
