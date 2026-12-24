#!/usr/bin/env python3
"""Lives in our own words for saint pages (data/saints-bio.json), every sentence tied to a source.

Entry: {"saint-id": {"sentences":[{"t":"One plain sentence.","src":["ce","wd","hosted:<edition>:<block>"]}], "verified":"unchecked|checked", "by":"..."}}
  sentences  4 to 7, each 40 to 280 characters, 120 to 950 characters in all, no dashes (our copy), Oxford comma, plain words
  src        one or more of: ce (the saint's Catholic Encyclopedia entry on New Advent, 1913, public domain, the URL in
             data/saints.json catholic_encyclopedia.url); wd (the Wikidata snapshot data/saints-wikidata.json); cal (the
             saints calendar facts); hosted:<edition>:<block> (a block of a hosted text we carry, which must exist); vat:<https://www.vatican.va/content/...html> (a Holy See page that states the claim).
             A sentence may state only what its sources state; where sources disagree, say so or leave it out.
  verified   "checked" only after a separate reader has compared every sentence with its sources; the page shows a life
             only when it is "checked".
"""
import json,re,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import saints_words as W
ROOT=W.ROOT
def check(D=None,saints=None):
    D=D if D is not None else json.load(open(ROOT/'data/saints-bio.json'));bad=[]
    G={s['id']:s for s in json.load(open(ROOT/'data/saints.json'))['saints']}
    saints=saints if saints is not None else set(G)
    WD=json.load(open(ROOT/'data/saints-wikidata.json'))['saints']
    for sid,x in D.items():
        if sid.startswith('_'):continue
        if sid not in saints:bad.append(sid+': not a saint in the guide');continue
        S=x.get('sentences') or []
        if not 4<=len(S)<=7:bad.append('%s: %d sentences, need 4 to 7'%(sid,len(S)))
        tot=0
        for i,s in enumerate(S):
            t=s.get('t','');tot+=len(t)
            if not 40<=len(t)<=280:bad.append('%s[%d]: sentence length %d'%(sid,i,len(t)))
            if re.search('[\u2013\u2014]',t) or ' - ' in t:bad.append('%s[%d]: dash in our copy'%(sid,i))
            if t!=' '.join(t.split()) or not t.endswith(('.','?','!')):bad.append('%s[%d]: whitespace or end mark'%(sid,i))
            src=s.get('src') or []
            if not src:bad.append('%s[%d]: no source'%(sid,i))
            for r in src:
                if r=='ce':
                    if not (G[sid].get('catholic_encyclopedia') or {}).get('url'):bad.append('%s[%d]: no Catholic Encyclopedia entry'%(sid,i))
                elif r=='wd':
                    if sid not in WD:bad.append('%s[%d]: no Wikidata record'%(sid,i))
                elif r=='cal':pass
                elif r.startswith('vat:'):
                    if not re.match(r'^vat:https://www\.vatican\.va/content/[\w./%-]+\.html$',r):bad.append('%s[%d]: vat source must be a www.vatican.va content page URL: %s'%(sid,i,r))
                elif r.startswith('hosted:'):
                    try:_,ed,n=r.split(':');B,w,e=W.blocks(ed)
                    except (ValueError,SystemExit):bad.append('%s[%d]: bad hosted source %s'%(sid,i,r));continue
                    if not 0<=int(n)<len(B):bad.append('%s[%d]: no block %s'%(sid,i,r))
                else:bad.append('%s[%d]: unknown source %s'%(sid,i,r))
        if not 120<=tot<=950:bad.append('%s: total %d characters'%(sid,tot))
        if x.get('verified') not in('unchecked','checked'):bad.append(sid+': verified must be unchecked or checked')
        if not x.get('by'):bad.append(sid+': by is missing')
    return bad
if __name__=='__main__':
    bad=check();print('\n'.join(bad) or 'ok');sys.exit(1 if bad else 0)
