import glob,os,statistics,collections,re,sys,csv,difflib,json
ed=sys.argv[1]; src=sys.argv[2]; dst=sys.argv[3]
norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
BAD=re.compile(r"[|\\~{}<>=+#¢©®°•§¬¦¤»«^*]")
body=[];bleaf=[];marg=collections.defaultdict(set);nm=0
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
    if not lines: continue
    mw=max(b-a for a,b in lines); bd=[(a,b) for a,b in lines if b-a>=0.6*mw]
    bl=statistics.median(a for a,b in bd); br=statistics.median(b for a,b in bd); W=br-bl; tol=0.04*W
    mblocks=set()
    for t,a,b,blk in rows:
        c=(a+b)/2
        if (c<bl-tol or c>br+tol) and blocks[blk][1]-blocks[blk][0]<0.35*W: mblocks.add(blk)
    for t,a,b,blk in rows:
        c=(a+b)/2
        if blk in mblocks or c<bl-tol or c>br+tol:
            if norm(t): marg[lf].add(norm(t)); nm+=1
        else: body.append(t); bleaf.append(lf)
bn=[norm(x) for x in body]
tri=collections.defaultdict(list)
for i in range(1,len(bn)-1):
    if bn[i-1] and bn[i] and bn[i+1]: tri[(bn[i-1],bn[i],bn[i+1])].append(i)
text=open(src).read(); i0=text.find('*** START'); i0=text.find('\n',i0)+1; i1=text.rfind('*** END')
toks=[(m.group(0),m.start(),m.end()) for m in re.finditer(r"\S+",text[i0:i1])]
hn=[norm(BAD.sub('',t[0])) for t in toks]
dels=[]; i=2
while i<len(toks)-1:
    done=False
    if hn[i-2] and hn[i-1]:
        for k in (1,2,3,4):
            if i+k>=len(toks): break
            key=(hn[i-2],hn[i-1],hn[i+k])
            if not hn[i+k] or key not in tri: continue
            # make sure the plain reading (no deletion) is not itself in the body
            if hn[i] and (hn[i-2],hn[i-1],hn[i]) in tri: break
            lf=bleaf[tri[key][0]]; mw=set().union(*(marg.get(l,set()) for l in (lf-1,lf,lf+1)))
            X=toks[i:i+k]; ok=True
            for t,_,_ in X:
                n=norm(t)
                if BAD.search(t): continue
                if not re.search(r"[A-Za-z0-9]",t): ok=False;break
                if n in mw or any(len(n)>=3 and difflib.SequenceMatcher(None,n,m).ratio()>=0.75 for m in mw): continue
                ok=False;break
            if ok and mw:
                dels.append((toks[i][1],toks[i+k-1][2],lf,' '.join(t for t,_,_ in X),toks[i-1][0],toks[i+k][0])); i+=k; done=True; break
    if not done: i+=1
out=text; rows=[]
for a,b,lf,x,l,r in sorted(dels,reverse=True):
    A=i0+a;B=i0+b
    if out[B:B+1]==' ': B+=1
    out=out[:A]+out[B:]; rows.append([lf,x,'','margin-note-removed',l+' | '+r])
open(dst,'w').write(out)
w=csv.writer(open(dst.replace('.txt','.margin-ledger.csv'),'w',newline='')); w.writerows(reversed(rows))
print(ed,'margin words in readings',nm,'removed runs',len(dels),'words',sum(len(d[3].split()) for d in dels))
import random; random.seed(2)
for d in random.sample(dels,min(20,len(dels))): print('  ',d[2],'|',d[4],'[',d[3],']',d[5])
