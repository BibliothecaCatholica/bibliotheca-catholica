import re,sys,json,csv,os,glob,collections
ed=sys.argv[1]; src=sys.argv[2] if len(sys.argv)>2 else f'/tmp/rd/t/{ed}.txt'
RD=f'/tmp/rdg/{ed}'
STRAY="|\\\\~{}<>=+#¢©®°•§¬¦¤»«^"
BAD=re.compile("["+STRAY+"]")
norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
MARG=[]
def tess(leaf_file):
    out=[];rows=[];lines=[]
    for l in open(leaf_file,errors='replace').read().split('\n')[1:]:
        p=l.split('\t')
        if len(p)<12: continue
        try: lv=int(p[0]);x=int(p[6]);w=int(p[8])
        except: continue
        if lv==4: lines.append((x,x+w))
        if lv==5 and p[11].strip(): rows.append((p[11].strip(),x,x+w))
    if lines:
        mw=max(b-a for a,b in lines); body=[(a,b) for a,b in lines if b-a>=0.6*mw]
        import statistics
        bl=statistics.median(a for a,b in body); br=statistics.median(b for a,b in body); tol=0.04*(br-bl)
    for t,a,b in rows:
        c=(a+b)/2
        out.append(t); MARG.append(bool(lines) and (c<bl-tol or c>br+tol))
    return out
def uo(f):
    t=open(f,errors='replace').read().translate(str.maketrans({'⁰':' 0','¹':' 1','²':' 2','³':' 3','⁴':' 4','⁵':' 5','⁶':' 6','⁷':' 7','⁸':' 8','⁹':' 9'}))
    t=re.sub(r'(\d) (?=\d\b)',r'\1',t) if False else t
    t=re.sub(r"<BLOCK>[a-z_]*\[[^\]]*\]<FORK>|title<LEVEL\d>\[[^\]]*\]|<[^>]{1,20}>|\$\s*\^\{([^}]*)\}\s*\$",lambda m:(' '+m.group(1)+' ') if m.lastindex else ' ',t)
    return t.split()
def load(kind):
    toks=[];leaves=[]
    fs=sorted(glob.glob(f'{RD}/{kind}/*'))
    pref=None
    for f in fs:
        if kind=='img':
            sfx=f.split('-s1.')[1]
            if pref is None: pref=sfx
            if sfx!=pref: continue
        lf=int(os.path.basename(f)[:4]); w=tess(f) if kind=='img' else uo(f)
        toks+=w; leaves+=[lf]*len(w)
    idx=collections.defaultdict(list)
    n=[norm(x) for x in toks]
    for i in range(len(n)-1):
        if n[i] and n[i+1]: idx[(n[i],n[i+1])].append(i)
    return toks,leaves,n,idx
E_T=load('img'); E_U=load('uocr') if os.path.isdir(f'{RD}/uocr') and os.listdir(f'{RD}/uocr') else None
def find(eng,L,Rt,maxgap=5):
    toks,leaves,n,idx=eng
    if len(L)<2 or len(Rt)<1: return None
    cands=idx.get((L[-2],L[-1]),[])
    hits=[]
    for i in cands:
        s=i+2
        for g in range(0,maxgap+1):
            j=s+g
            if j+len(Rt)<=len(n) and n[j:j+min(2,len(Rt))]==Rt[:2]:
                hits.append((s,j)); break
    if len(hits)!=1: return None
    s,j=hits[0]; return ' '.join(toks[s:j]),(leaves[s] if s<len(leaves) else None),(any(MARG[s:j]) if eng is E_T else None)
text=open(src).read()
i0=text.find('*** START'); i0=text.find('\n',i0)+1; i1=text.rfind('*** END')
body=text[i0:i1]
tok=[(m.group(0),m.start()) for m in re.finditer(r"\S+",body)]
N=[norm(BAD.sub('',t)) for t,_ in tok]
freq=json.load(open('/tmp/rd/freq.json'))
res=[]
k=0
while k<len(tok):
    t,pos=tok[k]
    if not BAD.search(t): k+=1; continue
    # extend run of consecutive bad tokens
    e=k
    while e+1<len(tok) and BAD.search(tok[e+1][0]): e+=1
    L=[x for x in N[max(0,k-4):k] if x][-2:]; Rt=[x for x in N[e+1:e+5] if x][:2]
    seg=' '.join(x for x,_ in tok[k:e+1])
    a=find(E_T,L,Rt); b=find(E_U,L,Rt) if E_U else None
    res.append(dict(pos=i0+pos,end=i0+tok[e][1]+len(tok[e][0]),seg=seg,left=' '.join(x for x,_ in tok[max(0,k-4):k]),right=' '.join(x for x,_ in tok[e+1:e+5]),tess=a[0] if a else None,leaf=(a[1] if a else (b[1] if b else None)),uocr=b[0] if b else None,margin=(a[2] if a else None)))
    k=e+1
json.dump(res,open(f'/tmp/rd/out/{ed}.places.json','w'))
c=collections.Counter()
for r in res:
    c['all']+=1
    if r['tess'] is not None: c['tess-found']+=1
    if r['uocr'] is not None: c['uocr-found']+=1
    if r['tess'] is not None and r['uocr'] is not None and norm(r['tess'])==norm(r['uocr']): c['agree']+=1
print(ed,dict(c))
import random; random.seed(1)
for r in random.sample(res,min(25,len(res))): print(' ',r['leaf'],'|',r['left'][-25:],'[',r['seg'][:40],']',r['right'][:20],'| T:',str(r['tess'])[:40],'| U:',str(r['uocr'])[:40])
