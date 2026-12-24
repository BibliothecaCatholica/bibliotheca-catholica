"""Build the CC0 open-data release in site/data/open/ (JSON + CSV + README + manifest)."""
import json,csv,os,re,subprocess,datetime,urllib.parse,hashlib
from pathlib import Path
S=str(Path(__file__).resolve().parents[1]/'data')+'/';O=S+'open/';os.makedirs(O,exist_ok=True)
def loadjs(p,var):
    s=open(p,encoding='utf-8').read();i=s.index('=')+1;return json.loads(s[i:].strip().rstrip(';'))
hub=json.load(open(S+'catholic-hub.json'))
guide=loadjs(S+'guide.js','GUIDE_DATA');doc=loadjs(S+'doctors.js','DOCTORS_DATA');rare=loadjs(S+'rare.js','RARE_DATA');proj=loadjs(S+'projects.js','PROJECTS_DATA')
SITE='https://bibliothecacatholica.com/'
ERAL={e['id']:e['label'] for e in hub['eras']}
MAN=[]
def write(name,rows,cols,desc,fields):
    json.dump(dict(name=name,description=desc,license='CC0-1.0',generated=str(datetime.date.today()),count=len(rows),fields=fields,records=rows),open(O+name+'.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    with open(O+name+'.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(cols)
        for r in rows: w.writerow(['; '.join(map(str,r[c])) if isinstance(r.get(c),list) else ('' if r.get(c) is None else r.get(c)) for c in cols])
    MAN.append(dict(name=name,description=desc,count=len(rows),json='data/open/'+name+'.json',csv='data/open/'+name+'.csv',fields=fields))
# 1. Authors (no Wikipedia text: that is CC BY-SA and excluded)
rows=[]
for a in hub['authors']:
    L=a['links'];g=lambda k:next((l['url'] for l in L if k in l['url']),None)
    rows.append(dict(id=a['id'],name=a['name'],born=a['born'],died=a['died'],dates_display=a.get('dshow'),era=a['era'],era_label=ERAL[a['era']],century=a['century'],tags=a['tags'],doctor=a['doctor'],summary=a['desc'],
      wikidata_qid=a.get('qid'),wikidata_work_qid=a.get('qidWork'),wikipedia_url=g('wikipedia.org'),
      catholic_encyclopedia_url=next((l['url'] for l in L if '/cathen/' in l['url']),None),gutenberg_url=g('gutenberg.org'),ccel_url=g('ccel.org'),page_url=SITE+'#/author/'+a['id']))
F3={'id':'stable slug','name':'display name','born':'birth year (number; approximate for early figures)','died':'death year','dates_display':'precise display form where sources differ','era':'era id','era_label':'era name','century':'floruit century','tags':'roles (doctor, saint, pope, …)','doctor':'Doctor of the Church','summary':'our one-line summary (CC0)','wikidata_qid':'Wikidata item for the person, verified via the enwiki sitelink','wikidata_work_qid':'for anonymous authors: Wikidata item of the work','wikipedia_url':'English Wikipedia article','catholic_encyclopedia_url':'New Advent Catholic Encyclopedia article','gutenberg_url':'Project Gutenberg author page','ccel_url':'CCEL author page','page_url':'author page on Bibliotheca Catholica'}
write('authors',rows,list(F3),'Curated Catholic authors (476) in 12 eras, with Wikidata QIDs and cross-links.',F3)
# 4. Editions
rows=[]
for w in guide['editions']:
    for i,p in enumerate(w['picks']):
        rows.append(dict(work_id=w['id'],work=w['t'],author=w['a'],author_id=w.get('aid') or None,category=w['cat'],rank=i+1,label=p.get('lbl'),edition=p.get('tr'),publisher=p.get('pub'),isbn13=p.get('isbn') or None,note=p.get('note'),page_url=SITE+'#/editions/'+w['id']))
F4={'work_id':'work slug','work':'work title','author':'author','author_id':'authors.json id','category':'category','rank':'order of recommendation','label':'why this pick','edition':'translation / edition','publisher':'publisher','isbn13':'ISBN-13 verified against Open Library','note':'our note','page_url':'guide page'}
write('editions',rows,list(F4),'“Which edition?” guide: recommended translations and editions of Catholic classics, with verified ISBNs.',F4)
# 5. Doctors free texts
rows=[]
for did,d in doc['doctors'].items():
    for w in d['works']:
        if not w['links']: rows.append(dict(doctor_id=did,doctor=d['name'],work=w['t'],url=None,source=None,translator=None,edition_year=None,rights=None,flag=None,gap=w.get('gap')))
        for l in w['links']: rows.append(dict(doctor_id=did,doctor=d['name'],work=w['t'],url=l['u'],source=l['s'],translator=l['tr'],edition_year=l['y'],rights=l['pds'],flag=l['fl'],gap=w.get('gap')))
F5={'doctor_id':'authors.json id','doctor':'name','work':'work','url':'free full-text link (outbound)','source':'host site','translator':'translator of the linked edition','edition_year':'year of the linked edition','rights':'rights status of the linked edition (US PD = before 1931)','flag':'access caveat','gap':'note when no free PD English text was found'}
write('doctors-free-texts',rows,list(F5),'Key works of the 38 Doctors of the Church with free full-text links and per-edition rights status.',F5)
# 6. Rare
rows=[dict(id=r['id'],theme=r['th'],title_english=r['t'],title_original=r['o'],author=r['a'],date=r['d'],language=r['lang'],genre=r['g'],why_notable=r['w'],catholic_status=r['cs'],public_domain_status=r['pds'],ai_assisted_translation=r['ai'],links=[l[0]+': '+l[1] for l in r['links']],page_url=SITE+'#/rare/'+urllib.parse.quote(r['id'])) for r in rare['items']]
F6={'id':'Internet Archive identifier','theme':'theme','title_english':'English gloss','title_original':'original title','author':'author (archive metadata)','date':'edition date','language':'language','genre':'genre / subject','why_notable':'note','catholic_status':'Catholic, or flagged','public_domain_status':'US PD or NOT PD','ai_assisted_translation':'self-described AI translation','links':'labelled links (files are linked only for PD items)','page_url':'entry on Bibliotheca Catholica'}
write('rare-works',rows,list(F6),'Rare & Obscure: 122 forgotten Catholic works in digital archives, grouped by theme.',F6)
# 7. Projects
rows=[dict(name=p['n'],category=p['cat'],url=p['u'],github=p['gh'] or None,license=p['lic'],languages=p['lang'],description=p['d'],texts=p['tx'],ai=p['ai'],ai_detail=p['ais'],note=p['note'] or None,x_handles=p['h']) for p in proj['items']]
F7={'name':'project','category':'category','url':'homepage','github':'repository','license':'license as stated','languages':'languages','description':'summary','texts':'texts covered','ai':'human / ai / unclear','ai_detail':'stated AI use','note':'neutral note','x_handles':'X accounts'}
write('projects',rows,list(F7),'Projects & Translations: 73 Catholic digital projects with AI-assisted work labelled (flagged entries excluded).',F7)
json.dump(dict(title='Bibliotheca Catholica open data',license='CC0-1.0',generated=str(datetime.date.today()),homepage=SITE+'#/data',datasets=MAN),open(O+'manifest.json','w'),indent=1)
print([(m['name'],m['count']) for m in MAN])
open(S+'open.js','w').write('window.OPEN_MANIFEST='+json.dumps(dict(generated=str(datetime.date.today()),datasets=[{k:m[k] for k in ('name','description','count','json','csv','fields')} for m in MAN]),ensure_ascii=False,separators=(',',':'))+';\n')
