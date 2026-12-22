#!/usr/bin/env python3
"""Fold a Wikidata snapshot of the guide saints into data/saints-wikidata.json (CC0 facts, each with its Wikidata URL).

    python3 tools/import_saints_wikidata.py /tmp/wd/sparql.json /tmp/wd/sparql2.json

Inputs are two SPARQL JSON result files from query.wikidata.org (the queries are in docs/SAINTS.md, "Fuller facts"). Kept:
religious order (P611), burial place (P119), father (P22), mother (P25), siblings (P3373), spouse (P26), children (P40),
relatives (P1038), occupations (P106), places of work (P937) and residence (P551), cause of death (P509), places of birth (P19) and death (P20), teachers (P1066, "student of"),
pupils (P802, "student"). Wikidata's own patron-of back-links are NOT kept: they name chapels and parishes, so patronage stays with
the calendar. Unlabelled values (bare Q ids) are dropped. Run only on a fresh snapshot; Wikidata rate-limits to one query a minute.
"""
import json,re,sys,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P1={'P611':'order','P119':'burial','P22':'father','P25':'mother','P3373':'siblings','P26':'spouse','P40':'children','P1038':'relatives','P106':'occupations','P937':'work_places','P551':'residences','P509':'cause_of_death','P19':'birth_place','P20':'death_place'}
P2={'student':'teachers','studentof':'pupils'}  # P1066 "student of" names a teacher; P802 "student" names a pupil (queried as kinds student and studentof)
CAP={'order':4,'burial':3,'father':1,'mother':1,'siblings':6,'spouse':2,'children':4,'relatives':5,'occupations':6,'work_places':5,'residences':5,'cause_of_death':2,'birth_place':1,'death_place':1,'teachers':3,'pupils':4}
SKIP={'occupations':{'human','person'}}
def main(a,b):
    S=json.loads((ROOT/'data/saints.json').read_text())['saints'];q2s={s['qid']:s for s in S}
    out={s['id']:{} for s in S}
    def add(sid,k,v):
        if not v or re.fullmatch(r'Q\d+',v) or v in SKIP.get(k,()):return
        L=out[sid].setdefault(k,[])
        if v not in L and len(L)<CAP[k]:L.append(v)
    for r in json.loads(Path(a).read_text())['results']['bindings']:
        pid=r['p']['value'].rsplit('/',1)[1]
        if pid not in P1:continue
        s=q2s[r['s']['value'].rsplit('/',1)[1]];add(s['id'],P1[pid],r.get('oLabel',{}).get('value',''))
    for r in json.loads(Path(b).read_text())['results']['bindings']:
        k=r['kind']['value']
        if k in P2:
            s=q2s[r['s']['value'].rsplit('/',1)[1]];add(s['id'],P2[k],r.get('xLabel',{}).get('value',''))
    for k,v in out.items():
        for L in v.values():L.sort()
    doc={'note':'Facts from Wikidata (CC0), one snapshot. Source of every value: the saint\'s Wikidata page. Built by tools/import_saints_wikidata.py.','retrieved':datetime.date(2026,12,22).isoformat(),
         'source':{s['id']:s['wikidata'] for s in S},'saints':{k:v for k,v in out.items() if v}}
    (ROOT/'data/saints-wikidata.json').write_text(json.dumps(doc,ensure_ascii=False,indent=0,sort_keys=True)+'\n')
    import collections
    c=collections.Counter(k for v in out.values() for k in v)
    print(len(doc['saints']),'saints with any fact');[print('%3d %s'%(n,k)) for k,n in c.most_common()]
if __name__=='__main__':main(*sys.argv[1:3])
