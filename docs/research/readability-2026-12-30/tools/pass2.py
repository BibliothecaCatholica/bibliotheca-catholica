import re,sys,json,csv
ed=sys.argv[1]; freq=json.load(open('/tmp/rd/freq.json'))
src=f'/tmp/rd/out/{ed}.fixed.txt'; t=open(src).read()
i0=t.find('*** START'); i0=t.find('\n',i0)+1; i1=t.rfind('*** END')
head,body,tail=t[:i0],t[i0:i1],t[i1:]
rows=[]
low=body.lower()
def join(m):
    a,sep,c=m.group(1),m.group(2),m.group(3); j=(a+c).lower(); al,cl=a.lower(),c.lower()
    if freq.get(j,0)<40: return m.group(0)
    if sep==' ':
        if freq.get(al,0)>=8 and freq.get(cl,0)>=8: return m.group(0)
    else:
        if freq.get(cl,0)>=200: return m.group(0)
        if freq.get(al,0)>=8 and freq.get(cl,0)>=8 and (al+'-'+cl) in low: return m.group(0)
    rows.append(['',m.group(0),a+c,'split-word-joined','']); return a+c
body=re.sub(r"\b([A-Za-z]{2,})(- | )([a-z]{2,})\b",join,body)
paras=body.split('\n\n'); nq=0
for pi,p in enumerate(paras):
    if '"' not in p or (' " ' not in p and not p.startswith('" ') and not p.endswith(' "')): continue
    q=[m.start() for m in re.finditer('"',p)]
    if len(q)%2: continue
    ok=True; edits=[]
    for k,pos in enumerate(q):
        before=p[pos-1] if pos>0 else ' '; after=p[pos+1] if pos+1<len(p) else ' '
        if k%2==0:   # opening: must not be glued to a preceding word
            if before.isalnum(): ok=False;break
            if after==' ': edits.append((pos+1,pos+2))
        else:        # closing: must not be glued to a following word
            if after.isalnum(): ok=False;break
            if before==' ': edits.append((pos-1,pos))
    if not ok or not edits: continue
    for a,b in sorted(edits,reverse=True): p=p[:a]+p[b:]
    paras[pi]=p; nq+=len(edits)
if nq: rows.append(['','" word "','"word"','space-inside-quotation-marks-removed',f'{nq} places'])
body='\n\n'.join(paras)
open(f'/tmp/rd/out/{ed}.pass2.txt','w').write(head+body+tail)
w=csv.writer(open(f'/tmp/rd/out/{ed}.ledger2.csv','w',newline='')); w.writerows(rows)
print(ed,'joins',len(rows)-(1 if nq else 0),'quote spaces',nq,'left',len(re.findall(r'" [A-Za-z][^"\n]{0,200}? "',body)))
