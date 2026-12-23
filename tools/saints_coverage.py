#!/usr/bin/env python3
"""Coverage table: what each saint page has and lacks. Writes CSV and a totals file.
Usage: python3 tools/saints_coverage.py [outdir]"""
import json,sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load():
    t=(ROOT/'data/saints.js').read_text();return json.loads(t[len('window.SAINTS_DATA='):].rstrip(';\n'))['saints']
def names(s):return {s['name'].lower(),s['id'].replace('-',' ')}
def main(out):
    S=load();cards=json.load(open(ROOT/'data/prayer-cards.json'))
    cards=cards.get('cards',cards.get('saints',[]))
    cardids={c.get('saintId') or c.get('id') for c in cards}
    pr=json.load(open(ROOT/'data/saint-prayers.json'))['prayers']
    prsaints={(p.get('saint') or '').lower() for p in pr}
    rows=[];cols=['id','name','tier','life','words','patronage','feast','emblem','books_by','books_about','related','painting','start_here','doctor','prayer_page','card','calendar_dates']
    for s in S:
        p=s.get('pf') or {};r={'id':s['id'],'name':s['name'],'tier':s.get('tier')}
        r['life']='verbatim' if s.get('life') else 'sourced' if s.get('bio') else ''
        r['words']='y' if s.get('words') else ''
        r['patronage']='y' if p.get('patron') else ''
        r['feast']='y' if (p.get('days') or ((s.get('feasts') or {}).get('vatican_news'))) else ''
        r['emblem']='y' if s.get('emblem') else ''
        r['books_by']=len(s.get('reading_room_works') or [])
        r['books_about']=len(s.get('lives_about') or [])+len(s.get('works_about') or [])
        r['related']=len(s.get('related') or [])
        r['painting']='y' if s.get('art') else ''
        r['start_here']='y' if s.get('start') else ''
        r['doctor']='y' if s.get('doctor') is not None else ''
        r['prayer_page']='y' if s['name'].lower() in prsaints else ''
        r['card']='y' if s['id'] in cardids else ''
        r['calendar_dates']='y' if p.get('born') and p.get('died') else ''
        rows.append(r)
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    import csv
    with open(out/'coverage.csv','w',newline='') as f:
        w=csv.DictWriter(f,cols);w.writeheader();w.writerows(rows)
    tot={c:sum(1 for r in rows if r[c] not in('',0)) for c in cols[3:]}
    tot['saints']=len(rows)
    (out/'totals.json').write_text(json.dumps(tot,indent=1))
    print(json.dumps(tot))
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else '/mnt/project-files/saints/coverage')
