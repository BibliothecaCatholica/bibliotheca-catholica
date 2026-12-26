#!/usr/bin/env python3
"""Profile additions for a saint, built from data already in the repository (docs/SAINTS.md, "Profile additions").

  facts(doc, saint)  patronage and a short facts line from data/saints-days.json (the approved facts-only calendar)
  words(saint_id)    the "In their own words" line from data/saints-words.json, checked by tools/saints_words.py

Both are facts or short quotations only: no biography and no text from CatholicSaints.Info is added. Where the
calendar's sources disagree about a saint (different days, or different birth or death details), `disagree` says so
in the calendar's own neutral wording.
"""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
KEYS=('Born','Died','Beatified','Canonized','Patronage','Also called')
RX=re.compile(r'(?:^|(?<=[.)\s]))(%s): '%'|'.join(KEYS))
MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December']
def fmt_day(md):return str(int(md[3:]))+' '+MONTHS[int(md[:2])-1]
def oxford(xs):
    xs=list(xs);return xs[0] if len(xs)==1 else ' and '.join(xs) if len(xs)==2 else ', '.join(xs[:-1])+', and '+xs[-1]
def parse(f):
    """Split one facts string into its labelled parts. Text before the first label is a short description."""
    out={};ms=list(RX.finditer(f or ''))
    if not ms:return {'desc':(f or '').strip()}
    pre=f[:ms[0].start()].strip()
    if pre:out['desc']=pre
    for i,m in enumerate(ms):
        end=ms[i+1].start() if i+1<len(ms) else len(f)
        out[m.group(1)]=f[m.end():end].strip().rstrip('.').strip()
    return out
def patron_list(v):
    v=re.sub(r'\s*\([^)]*\)','',re.split(r'(?<!St)(?<!Mt)\. (?=[A-Z])',v or '')[0].rstrip('.'))
    items=[x.strip() for x in re.split(r',\s*(?:and\s+)?|\s+and\s+(?=[a-z])',v) if x.strip()]
    items=[y.strip() for x in items for y in x.split(';') if y.strip()]
    items=[x for x in items if not re.match(r'^\d+\s',x) and x.lower() not in('writings','others')]
    # The source lists places as "Saint-Jérôme, Québec, city of": fold the trailing kind and the bare country back in.
    out=[]
    for x in items:
        if re.match(r'^(city|town|diocese|archdiocese|country|region|island) of$',x,re.I) and len(out)>=2:
            b=out.pop();a=out.pop();out.append(x+' '+a+', '+b);continue
        if out and re.match(r'^[A-Z][\w\u00C0-\u017F]+$',x) and re.match(r'^(arch)?diocese of |^(city|town) of ',out[-1]) and ',' not in out[-1]:
            out[-1]+=', '+x;continue
        out.append(x)
    # "against hail" and "against hailstorms" say the same thing: keep the longer.
    low=[x.lower() for x in out]
    out=[x for i,x in enumerate(out) if not any(j!=i and low[j].startswith(low[i]) and low[i].startswith('against ') and low[j]!=low[i] for j in range(len(out)))]
    seen=set();res=[]
    for x in out:
        if x.lower() not in seen:seen.add(x.lower());res.append(x)
    return res
def short(v,n=90):
    """One clause of a fact: first sentence only, no parenthetical modern names, no trailing "as <birth name>"."""
    v=re.split(r'(?<!St)(?<!Mt)(?<!Bl)\. (?=[A-Z])',(v or '').strip())[0].rstrip('.')
    v=re.sub(r'\s*\([^)]*\)','',v);v=re.sub(r'\s+as\s+[A-Z][^,]*$','',v).strip()
    return v if len(v)<=n else v[:n].rsplit(',',1)[0].rstrip(',; ')
def entries(doc,guide,s):
    """The calendar entries for one guide saint, merged the way the day pages merge them (by guide id or, on the saint's own
    day, by name), so "St. Monica" reaches Monica of Hippo. Returns [(MM-DD, {'f': facts, 'o': [other days]})]."""
    import saints_calendar as SC
    out=[]
    for md in SC.guide_days(doc,s):
        for x in SC.merged_day(md,doc,guide,lambda y:None):
            if x.get('g')==s['id'] and x.get('facts'):out.append((md,{'f':x['facts'],'o':sorted(x.get('cal_o',()))}))
    return out
def facts(doc,guide,sid):
    """{'patron': [..], 'born': .., 'died': .., 'canonized': .., 'beatified': .., 'days': [MM-DD], 'disagree': text}, or None."""
    s=next(x for x in guide if x['id']==sid)
    E=entries(doc,guide,s) if doc else []
    if not E:return None
    P=[parse(e.get('f')) for md,e in E]
    r={}
    for k,name in(('Born','born'),('Died','died'),('Canonized','canonized'),('Beatified','beatified')):
        v=next((p[k] for p in P if p.get(k)),None)
        if v and k=='Born' and re.match(r'c\.?\s*1(?!\d)',v):v=None  # "c.1": a placeholder year, not a source's claim
        if v:r[name]=re.sub(r'^noon\s+','',short(v))  # a time of day is not shown unless a source we cite states it
    pat=[]
    for p in P:
        for x in patron_list(p.get('Patronage')):
            if x not in pat:pat.append(x)
    lead_row=(json.loads((ROOT/'data/saints-patron-lead.json').read_text()) if (ROOT/'data/saints-patron-lead.json').exists() else {}).get(sid,{})
    lead=lead_row.get('lead',[])
    if lead_row.get('only'):pat=list(lead)  # the calendar list is replaced by what the cited source states
    elif lead:
        low={x.lower():x for x in pat}
        pat=lead+[x for x in pat if x.lower() not in {y.lower() for y in lead}]
    if 'Women\'s Army Corps' in pat:pat=[x for x in pat if x!='WACs']  # same body, two names in the source
    if pat:r['patron']=pat[:8]
    days=sorted({md for md,e in E}|{o for md,e in E for o in e.get('o',[])})
    r['days']=days
    why=[]
    if len(days)>1:why.append('Sources keep this saint on different days: '+oxford(fmt_day(d) for d in days[:4])+'.')
    for k,label in(('Born','birth'),('Died','death')):
        vals={p[k] for p in P if p.get(k)}
        if len(vals)>1:why.append('Sources differ on the details of the '+label+'.');break
    for k,label in(('born','birth'),('died','death')):
        # the guide's own life years come from Wikidata; say so when the calendar gives a different year
        g=(s.get(k) or {}).get('year');m=re.search(r'(?<!\d)(\d{3,4})(?!\d)',r.get(k,''))
        if g and m and ('c.' not in r.get(k,'')[:m.start()+1] or abs(int(m.group(1))-g)>5) and int(m.group(1))!=g and 'differ on the details of the '+label not in ' '.join(why):
            why.append('The year of the '+label+' differs between sources: %s in this calendar, %d in Wikidata.'%(m.group(1),g))
    if why:r['disagree']=' '.join(why)
    return r if len(r)>1 else None
def words(sid):
    p=ROOT/'data/saints-words.json'
    return (json.loads(p.read_text()) if p.exists() else {}).get(sid)
def reader_href(w):
    return '#/read/%s/%s/%d/%d'%(w['work'],w['edition'],w['block']//35,w['block'])
def static_href(w):
    return '/work/%s/'%w['work']
if __name__=='__main__':
    doc=json.loads((ROOT/'data/saints-days.json').read_text())
    G=json.loads((ROOT/'data/saints.json').read_text())['saints']
    for sid in('augustine-of-hippo','basil-the-great','kateri-tekakwitha','peter-of-alexandria','monica'):
        print(sid,json.dumps(facts(doc,G,sid),ensure_ascii=False))

REL_LABEL={'father':'Father','mother':'Mother','siblings':'Sibling','spouse':'Spouse','children':'Child','relatives':'Relative','teachers':'Teacher','pupils':'Pupil'}
def related(sid,guide,wd,curated=None):
    """[{'id','label','source'}]: guide saints named in this saint's Wikidata family, teachers, and pupils (exact guide names only,
    so a Latin alias never links the wrong saint), then hand-sourced relations. Every entry carries its source."""
    exact={}
    for g in guide:exact.setdefault(g['name'],g['id'])
    out=[];seen={sid}
    for k,label in REL_LABEL.items():
        for n in (wd.get(sid) or {}).get(k,[]):
            g=exact.get(n)
            if g and g not in seen:seen.add(g);out.append({'id':g,'label':label,'source':'wikidata'})
    # the inverse: a guide saint whose own Wikidata record names this one
    inv={'father':'Child','mother':'Child','children':'Parent','teachers':'Pupil','pupils':'Teacher','siblings':'Sibling','spouse':'Spouse'}
    me=next(x['name'] for x in guide if x['id']==sid)
    for g in guide:
        if g['id'] in seen:continue
        for k,label in inv.items():
            if me in (wd.get(g['id']) or {}).get(k,[]):seen.add(g['id']);out.append({'id':g['id'],'label':label,'source':'wikidata'});break
    for x in (curated or {}).get(sid,[]):
        if x['with'] not in seen:seen.add(x['with']);out.append({'id':x['with'],'label':x['label'],'source':'hosted'})
    return out
def check_related(curated,guide):
    import saints_words as W
    ids={g['id'] for g in guide};bad=[]
    for sid,L in curated.items():
        if sid.startswith('_'):continue
        for x in L:
            if sid not in ids or x['with'] not in ids:bad.append('%s/%s: not in the guide'%(sid,x['with']));continue
            B,w,e=W.blocks(x['edition'])
            if x['contains'] not in ' '.join(B[x['block']].split()):bad.append('%s/%s: "%s" not in block %d'%(sid,x['with'],x['contains'],x['block']))
    return bad
