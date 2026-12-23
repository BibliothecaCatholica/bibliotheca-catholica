#!/usr/bin/env python3
"""Emblems in art for saint pages (data/saints-emblems.json). Data only until the page design is chosen.

Entry: {"saint": {"work","edition","block","text","printing","by"}}
  work      sacred-legendary-art (Anna Jameson); the work must own the edition
  edition   the first hosted edition of that work (the one the reader opens first)
  text      one passage inside one block of the hosted TXT, copied exactly (a hard line wrap counts as one space),
            100 to 700 characters, no page marks like {123}, no footnote marks like [12] or (7); it must say what the
            saint holds or what accompanies the saint in art. No dashes of our own: choose passages without them
            where you can (a dash inside the quoted text stays as printed)
  printing  the named printing, as the hosted edition credits it (Jameson, Sacred and Legendary Art, Project Gutenberg #69581)
  by        the author of the entry, as printed (Anna Jameson)
`check` fails unless the text sits verbatim in that block of the first hosted edition of the work, and the saint is in the guide.
"""
import json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import saints_words as W
import saints_lives as L
ROOT=W.ROOT
WORK='sacred-legendary-art';EDITION='pg-69581'
def guide_ids():
    return {s['id'] for s in json.load(open(ROOT/'data/saints.json'))['saints']}
def check(D=None,saints=None):
    D=D if D is not None else json.load(open(ROOT/'data/saints-emblems.json'));bad=[]
    saints=saints if saints is not None else guide_ids()
    for sid,x in D.items():
        if sid.startswith('_'):continue
        if sid not in saints:bad.append(sid+': not a saint in the guide');continue
        try:B,w,e=W.blocks(x['edition'])
        except SystemExit as err:bad.append('%s: %s'%(sid,err));continue
        first=next((ed['id'] for ed in w['editions'] if ed.get('text')),None)
        if w['id']!=x['work']:bad.append(sid+': work does not own edition')
        if first!=x['edition']:bad.append('%s: reader opens %s of %s'%(sid,first,w['id']))
        n=x['block'];t=x['text']
        if not isinstance(n,int) or not(0<=n<len(B)) or t not in ' '.join(B[n].split()):bad.append('%s: text not verbatim in block %s'%(sid,n))
        if t!=' '.join(t.split()):bad.append(sid+': unnormalized whitespace')
        if not 100<=len(t)<=700:bad.append('%s: length %d outside 100 to 700'%(sid,len(t)))
        if re.search(r'\{\d+\}|\[\d+\]|\(\d+\)',t):bad.append(sid+': page or footnote mark inside the text')
        for k in('printing','by'):
            if not x.get(k):bad.append('%s: missing %s'%(sid,k))
    return bad
if __name__=='__main__':
    bad=check();print('\n'.join(bad) or 'ok');sys.exit(1 if bad else 0)
