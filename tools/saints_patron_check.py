#!/usr/bin/env python3
"""Keep a painted saint's patronage chips only where a named source backs them.

The facts-only calendar lists patronage in a style that is not ours ("against ...", long odd lists). For each saint with
painted art this script reads that list and keeps an item only when (a) it is already a Vatican-backed lead in
data/saints-patron-lead.json, or (b) the saint's 1907 to 1913 Catholic Encyclopedia article uses the item's key word in a
sentence that also says "patron". Everything else is dropped. Result: data/saints-patron-lead.json, each saint
marked "only": true with its sources. Needs network (newadvent.org). Run: python3 tools/saints_patron_check.py [--write]
"""
import json,re,sys,html,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools'))
import saints_profile as sp
STOP={'against','the','of','and','people','with','for','in','a','an','city','diocese','archdiocese'}
def key(item):
    w=[x for x in re.findall(r"[a-z]+",item.lower()) if x not in STOP and len(x)>2]
    return [x[:-1] if x.endswith('s') and len(x)>4 else x for x in w]
def ce_sentences(url):
    t=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('latin1')
    t=html.unescape(re.sub(r'<[^>]+>',' ',t));t=re.sub(r'\s+',' ',t)
    # what follows "patron of" / "patron saint of" / "patroness of", up to 160 characters; the item's key words must all fall inside it
    return [m.group(1) for m in re.finditer(r'\bpatron(?:ess|s)?(?:\s+saints?)?\s+(?:of|for)\b([^.;]{0,160})',t,re.I)]
def main():
    write='--write' in sys.argv
    guide=json.loads((ROOT/'data/saints.json').read_text())['saints']
    doc=json.loads((ROOT/'data/saints-days.json').read_text())
    art=json.loads((ROOT/'data/saints-art.json').read_text())
    lead=json.loads((ROOT/'data/saints-patron-lead.json').read_text())
    # calendar lists with no lead applied
    saved=sp.ROOT
    rows={}
    for sid in art:
        if sid.startswith('_'):continue
        s=next((x for x in guide if x['id']==sid),None)
        if not s:continue
        E=sp.entries(doc,guide,s)
        cal=[]
        for md,e in E:
            for x in sp.patron_list(sp.parse(e.get('f')).get('Patronage')):
                if x not in cal:cal.append(x)
        keep=[];src=[]
        row=lead.get(sid,{})
        vat=str(row.get('src','')).startswith('vat:')
        if vat and row.get('only'):rows[sid]=(row['lead'],row['src'],cal,[]);continue
        for x in row.get('lead',[]):
            if vat and x not in keep:keep.append(x)
        url=(s.get('catholic_encyclopedia') or {}).get('url')
        sents=ce_sentences(url) if url else []
        drop=[]
        for x in cal:
            k=key(x)
            if x in keep:continue
            if k and any(all(w in s2.lower() for w in k) for s2 in sents):keep.append(x)
            else:drop.append(x)
        srcs=([row['src']] if vat else [])+(['ce:'+url] if url and any(x not in row.get('lead',[]) for x in keep) else [])
        rows[sid]=(keep,';'.join(srcs),cal,drop)
    for sid,(keep,src,cal,drop) in rows.items():
        print(sid,'KEEP',keep,'DROP',drop)
        if write:
            lead[sid]={'lead':keep,'only':True,'src':src}
    if write:
        (ROOT/'data/saints-patron-lead.json').write_text(json.dumps(lead,indent=1,ensure_ascii=False)+'\n')
main()
