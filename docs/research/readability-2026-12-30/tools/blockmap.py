# usage: blockmap.py OLD.txt NEW.txt OUT.csv  -- maps each paragraph of the old body (0-based after the START line) to the new one
import sys,re,csv,difflib
def paras(p):
    t=open(p,encoding='utf8').read()
    b=t.split('*** START OF THE TRANSCRIPTION ***',1)[1].split('*** END',1)[0]
    return [x.strip() for x in re.split(r'\n\s*\n',b) if x.strip()]
def toks(P):
    W=[];I=[]
    for i,p in enumerate(P):
        for w in re.findall(r'[^\W\d_]{2,}',p.lower()): W.append(w);I.append(i)
    return W,I
O=paras(sys.argv[1]);N=paras(sys.argv[2]);ow,oi=toks(O);nw,ni=toks(N)
sm=difflib.SequenceMatcher(None,ow,nw,autojunk=False)
m={};cnt={}
for a,b,n in sm.get_matching_blocks():
    for k in range(n):
        m.setdefault(oi[a+k],ni[b+k]); cnt[oi[a+k]]=cnt.get(oi[a+k],0)+1
tot={}
for i in oi: tot[i]=tot.get(i,0)+1
w=csv.writer(open(sys.argv[3],'w',newline='',encoding='utf8'));w.writerow(['old_block','new_block','share_of_words_found','old_start','new_start'])
gone=0
for i,p in enumerate(O):
    if i in m and cnt[i]/max(1,tot.get(i,1))>=0.3: w.writerow([i,m[i],round(cnt[i]/tot[i],2),p[:50],N[m[i]][:50]])
    else: w.writerow([i,'',round(cnt.get(i,0)/max(1,tot.get(i,1)),2),p[:50],'']);gone+=1
print(len(O),'old',len(N),'new',gone,'old blocks with no home')
