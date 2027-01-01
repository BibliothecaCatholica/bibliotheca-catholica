import json,re,sys,subprocess,collections,csv,os
R='/home/user/bibliotheca-catholica'
def show(p): return subprocess.run(['git','-C',R,'show','origin/main:'+p],capture_output=True,text=True).stdout
lib=json.loads(show('data/library.json')); W=lib if isinstance(lib,list) else lib.get('works',lib)
eds=[]
for w in W:
    for e in w.get('editions',[]):
        if e.get('text') and not e.get('retired') and e.get('language','English')=='English': eds.append((w,e))
os.makedirs('/tmp/rd/t',exist_ok=True)
texts={}
for w,e in eds:
    p='/tmp/rd/t/'+e['id']+'.txt'
    if not os.path.exists(p): open(p,'w').write(show(e['text']))
    texts[e['id']]=open(p).read()
wre=re.compile(r"[A-Za-z]+")
freq=collections.Counter()
for t in texts.values(): freq.update(x.lower() for x in wre.findall(t))
vocab={w for w,c in freq.items() if c>=40}
solid={w for w,c in freq.items() if c>=8}
STRAY=re.compile(r"[\^|\\~{}<>=+#¢©®°•§¬¦¤»«]")
DIGIN=re.compile(r"[A-Za-z]\d[A-Za-z]|[a-z]{2}\d+\b(?![\]\)])")
STAMP=re.compile(r"Digitized by|Google|Internet Archive|UNIVERSITY OF [A-Z]+\s+LIBRARY|PUBLIC LIBRARY|Microsoft",re.I)
out=[]
for w,e in eds:
    t=texts[e['id']]; i=t.find('*** START'); j=t.rfind('*** END')
    body=t[t.find('\n',i)+1 if i>=0 else 0: j if j>0 else len(t)]
    blocks=[b.strip() for b in re.split(r'\n\s*\n',body) if b.strip()]
    words=len(body.split()) or 1
    m=collections.Counter()
    notes=[b for b in blocks if b.startswith('[Note')]
    prose=[b for b in blocks if not b.startswith('[Note')]
    for b in prose:
        m['stray']+=len(STRAY.findall(b)) if e['id'].startswith('ia-') else b.count('^'); m['digit']+=len(DIGIN.findall(b)); m['stamp']+=len(STAMP.findall(b))
        m['hyph']+=len(re.findall(r"[a-z]- [a-z]",b)); m['qspace']+=len(re.findall(r'" [A-Za-z][^"]{0,200}? "',b))
        toks=b.split()
        for a,c in zip(toks,toks[1:]):
            if a.isalpha() and c.strip('.,;:!?').isalpha() and a.islower():
                al=a.lower(); cl=c.strip('.,;:!?').lower()
                if (al+cl) in vocab and (al not in solid or cl not in solid) and len(al)>1 and len(cl)>1: m['split']+=1
                elif len(al)>=2 and cl.startswith(al) and len(cl)>len(al)+1 and al not in vocab and cl in solid: m['doubled']+=1
        letters=[ch for ch in b if ch.isalpha()]
        caps=len(letters)>=4 and sum(ch.isupper() for ch in letters)/len(letters)>0.9
        if caps:
            m['capsblocks']+=1
            if len(b)>220: m['capswall']+=1; m['capswallchars']+=len(b)
        elif len(b)<45 and not re.search(r'[.!?:;"”\')\]]$',b): m['fragment']+=1
        if len(b)>7000: m['giant']+=1
        if re.search(r'\.{4,}|\. \. \. \.\s*\d+$|\s\d{1,3}$',b) and len(b)<120: m['contentsline']+=1
    for k in range(len(blocks)-1):
        a,c=blocks[k],blocks[k+1]
        if a.startswith('[Note') or len(a)<60: continue
        nxt=c
        if c.startswith('[Note'):
            kk=k+1
            while kk<len(blocks) and blocks[kk].startswith('[Note'): kk+=1
            if kk>=len(blocks): continue
            nxt=blocks[kk]
            if not re.search(r'[.!?:;"”’\')\]—-]$',a) and nxt[:1].islower(): m['notesplit']+=1
        elif not re.search(r'[.!?:;"”’\')\]—-]$',a) and nxt[:1].islower(): m['falsebreak']+=1
    # repeated heading
    for a,c in zip(prose,prose[1:]):
        if a==c and len(a)<120: m['dupheading']+=1
    # front matter: blocks before first block > 400 chars
    fm=0
    for b in prose:
        if len(b)>400: break
        fm+=1
    m['frontblocks']=fm
    m['notes']=len(notes)
    per=lambda k:m[k]/words*10000
    score=(per('stray')*1+per('digit')*0.5+per('stamp')*5+per('split')*1+per('doubled')*1+per('hyph')*1+per('falsebreak')*2+per('notesplit')*2+per('fragment')*0.5+per('capswallchars')/100+per('dupheading')*2+per('qspace')*0.2+per('giant')*3)+min(fm,150)/15
    out.append(dict(edition=e['id'],work=w['id'],title=w.get('title',''),words=words,score=round(score,1),**{k:m[k] for k in ['stray','digit','stamp','split','doubled','hyph','qspace','falsebreak','notesplit','fragment','capsblocks','capswall','giant','dupheading','contentsline','frontblocks','notes']}))
out.sort(key=lambda r:-r['score'])
wr=csv.DictWriter(open('/tmp/rd/readability.csv','w',newline=''),fieldnames=list(out[0]));wr.writeheader();wr.writerows(out)
print(len(out))
tot=collections.Counter()
for r in out:
    for k,v in r.items():
        if isinstance(v,int) and k!='words': tot[k]+=v
print(dict(tot))

import statistics
print('median',statistics.median(r['score'] for r in out),'over25',sum(r['score']>=25 for r in out),'over10',sum(r['score']>=10 for r in out))
for r in out[:20]: print(r['score'],'|',r['title'][:45],'|',r['edition'],r['words'],{k:r[k] for k in ['stray','stamp','split','doubled','hyph','falsebreak','fragment','capswall','frontblocks'] if r[k]})
# safe-rule counts
lone=0;inword=0;hy=0
for id,t in texts.items():
    if not id.startswith('ia-'): continue
    lone+=len(re.findall(r'(?<![A-Za-z0-9])\^+(?![A-Za-z0-9])',t)); inword+=len(re.findall(r'[A-Za-z]\^+[A-Za-z]',t))
    for m in re.finditer(r'([A-Za-z]+)- ([a-z]+)',t):
        if (m.group(1)+m.group(2)).lower() in vocab: hy+=1
print('lone carets',lone,'carets inside words',inword,'hyphen-space joins with known word',hy)

