import json,sys,csv,re
ed=sys.argv[1]
D=json.load(open(f'/tmp/rd/out/{ed}.decided.json')); t=open(f'/tmp/rd/t/{ed}.txt').read()
AUTO={'replace','delete','punct','margin-debris','notecall','notenum','strip-mark'}
rows=[]
for d in sorted(D,key=lambda d:-d['pos']):
    if d['act'] not in AUTO: continue
    old=t[d['pos']:d['end']]; new=d['new']
    assert re.sub(r'\s+',' ',old)==d['seg'],(old,d['seg'])
    a,b=d['pos'],d['end']
    if new=='':
        # remove one neighbouring space too
        if a>0 and t[a-1]==' ': a-=1
        elif b<len(t) and t[b]==' ': b+=1
    elif d['act']=='notecall' and new.startswith('[') and a>0 and t[a-1]==' ': a-=1
    t=t[:a]+new+t[b:]
    rows.append([d['leaf'],d['seg'],new,d['act'],(d['left'][-30:]+' | '+d['right'][:30])])
open(f'/tmp/rd/out/{ed}.fixed.txt','w').write(t)
w=csv.writer(open(f'/tmp/rd/out/{ed}.ledger.csv','w',newline='')); w.writerow(['leaf','old','new','kind','context']); w.writerows(reversed(rows))
print(ed,len(rows))
