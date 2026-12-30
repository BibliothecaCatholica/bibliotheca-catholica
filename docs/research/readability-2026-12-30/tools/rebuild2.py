import re,glob,os,sys,json,statistics,collections,difflib
ed=sys.argv[1]; first=int(sys.argv[2]); last=int(sys.argv[3]); FRONT=int(sys.argv[4]) if len(sys.argv)>4 else 10**6; KEEP={int(x) for x in sys.argv[5].split(',')} if len(sys.argv)>5 else set()
freq=json.load(open('/tmp/rd/freq.json'))
norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
# Tesseract body / margin per leaf
tb={};tm={}
files=sorted(glob.glob(f'/tmp/rdg/{ed}/img/*.tsv')); sfx=files[0].split('-s1.')[1]
for f in files:
    if not f.endswith(sfx): continue
    lf=int(os.path.basename(f)[:4]); lines=[];rows=[];blocks=collections.defaultdict(lambda:[10**9,0])
    for l in open(f,errors='replace').read().split('\n')[1:]:
        p=l.split('\t')
        if len(p)<12: continue
        try: lv=int(p[0]);x=int(p[6]);w=int(p[8])
        except: continue
        if lv==4: lines.append((x,x+w))
        if lv==5 and p[11].strip():
            rows.append((p[11].strip(),x,x+w,p[2])); b=blocks[p[2]]; b[0]=min(b[0],x); b[1]=max(b[1],x+w)
    tb[lf]=[];tm[lf]=set()
    if not lines: continue
    mw=max(b-a for a,b in lines); bd=[(a,b) for a,b in lines if b-a>=0.6*mw]
    bl=statistics.median(a for a,b in bd); br=statistics.median(b for a,b in bd); W=br-bl; tol=0.03*W
    mb=set()
    for t,a,b,blk in rows:
        c=(a+b)/2
        if (c<bl-tol or c>br+tol) and blocks[blk][1]-blocks[blk][0]<0.35*W: mb.add(blk)
    for t,a,b,blk in rows:
        c=(a+b)/2
        if blk in mb or c<bl-tol or c>br+tol:
            if norm(t): tm[lf].add(norm(t))
        elif norm(t): tb[lf].append(norm(t))
P=re.compile(r"<BLOCK>([a-z_]+)(?:<LEVEL\d>)?\[(\d+), (\d+), (\d+), (\d+)\]<FORK>")
pages=[]
for f in sorted(glob.glob(f'/tmp/rdg/{ed}/uocr/*.txt')):
    lf=int(os.path.basename(f)[:4])
    if lf<first or lf>last: continue
    t=open(f,errors='replace').read().replace('<PAGE>','').replace('<MERGE>',' ')
    parts=P.split(t); bl=[]
    for i in range(1,len(parts),6):
        bl.append(dict(t=parts[i],x0=int(parts[i+1]),y0=int(parts[i+2]),x1=int(parts[i+3]),y1=int(parts[i+4]),txt=parts[i+5].strip()))
    pages.append((lf,bl))
wid=[b['x1']-b['x0'] for lf,bl in pages for b in bl if b['t']=='text']
W=statistics.quantiles(wid,n=10)[4]
def flow(s):
    s=re.sub(r"(\w)-\n(\w)",lambda m:m.group(1)+'\u00ad'+m.group(2),s); s=re.sub(r"\s*\n\s*"," ",s)
    def j(m):
        a,b=m.group(1),m.group(2); return a+b if freq.get((a+b).lower(),0)>=3 or freq.get((a+'-'+b).lower(),0)==0 else a+'-'+b
    return re.sub(r"([A-Za-z]+)\u00ad([A-Za-z]+)",j,s)
log=[];out=[]
for lf,bl in pages:
    ymin=min([b['y0'] for b in bl if b['t']=='text' and b['x1']-b['x0']>0.8*W] or [0])
    keep=[]
    for b in bl:
        if b['t'] in ('header','page_number','footer','image','image_caption') or not b['txt']: continue
        w=b['x1']-b['x0']
        if b['t']=='title' and b['y1']<=ymin+5 and re.search(r"\d+$|^\d+",b['txt']): log.append([lf,b['txt'],'','running-head-dropped']); continue
        if b['t'] in ('text','aside_text') and w<0.4*W and len(b['txt'].split())<=12 and b['t']!='title':
            log.append([lf,b['txt'].replace('\n',' / '),'','margin-note-block-left-out']); tm[lf]|={norm(x) for x in b['txt'].split() if norm(x)}; continue
        keep.append(b)
    # token-level margin removal against Tesseract body
    toks=[];owner=[]
    for bi,b in enumerate(keep):
        b['txt']=flow(b['txt']) if b['t']!='title' else re.sub(r"\s*\n\s*"," ",b['txt'])
        for w in b['txt'].split(): toks.append(w); owner.append(bi)
    if tb.get(lf) and tm.get(lf):
        a=[norm(x) for x in toks]; sm=difflib.SequenceMatcher(None,a,tb[lf],autojunk=False)
        kill=set()
        for tag,i1,i2,j1,j2 in sm.get_opcodes():
            if tag in('delete','replace'):
                run=[k for k in range(i1,i2) if a[k]]
                if not run or len(run)>6: continue
                if tag=='replace' and (j2-j1)>=len(run): continue
                hit=[k for k in run if a[k] in tm[lf] or any(len(a[k])>=4 and difflib.SequenceMatcher(None,a[k],m).ratio()>=0.75 for m in tm[lf])]
                if hit and (tag=='delete' or len(hit)==len(run)):
                    strong=any(len(a[k])>=5 for k in hit) or len(hit)>=3
                    if strong or (lf>=FRONT and lf not in KEEP): kill|=set(range(i1,i2)); log.append([lf,' '.join(toks[i1:i2]),'','margin-note-words-left-out'])
                    else: log.append([lf,' '.join(toks[max(0,i1-3):i1])+' [ '+' '.join(toks[i1:i2])+' ] '+' '.join(toks[i2:i2+3]),'','REVIEW-possible-margin-words'])
        nt=collections.defaultdict(list)
        for k,w in enumerate(toks):
            if k not in kill: nt[owner[k]].append(w)
        for bi,b in enumerate(keep): b['txt']=' '.join(nt[bi])
    for b in keep:
        if b['txt']: out.append((lf,b['t'],b['txt']))
paras=[];seen={}
for lf,typ,s in out:
    if typ=='title':
        k=re.sub(r'\W','',s.lower())
        if k in seen and lf-seen[k]<=40 and not k.startswith('chapter'): seen[k]=lf; continue
        seen[k]=lf; paras.append([lf,'title',s]); continue
    if paras and paras[-1][1]=='text':
        prev=paras[-1][2]; m=re.search(r"([A-Za-z]+)-$",prev)
        if m and s[:1].islower():
            b=re.match(r"[A-Za-z]+",s); b=b.group(0) if b else ''
            paras[-1][2]=(prev[:-1] if freq.get((m.group(1)+b).lower(),0)>=3 else prev)+s; continue
        if not re.search(r"[.!?:][\"”’')\]]*$",prev) and (s[:1].islower() or paras[-1][0]!=lf):
            paras[-1][2]=prev+' '+s; continue
    paras.append([lf,'text',s])
json.dump(paras,open(f'/tmp/rd/out/{ed}.rebuild.json','w')); json.dump(log,open(f'/tmp/rd/out/{ed}.rebuild-log.json','w'))
open(f'/tmp/rd/out/{ed}.rebuild.txt','w').write('\n\n'.join(p[2] for p in paras)+'\n')
c=collections.Counter(l[3] for l in log)
print(ed,'paras',len(paras),'words',sum(len(p[2].split()) for p in paras),dict(c))
