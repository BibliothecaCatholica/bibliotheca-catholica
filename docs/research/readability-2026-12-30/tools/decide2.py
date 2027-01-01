import json,re,sys,difflib,collections,csv
ed=sys.argv[1]
freq=json.load(open('/tmp/rd/freq.json'))
P=json.load(open(f'/tmp/rd/out/{ed}.places.json'))
text=open(f'/tmp/rd/t/{ed}.txt').read()
NOTES=text.count('[Note')
norm=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
S=r"|\\~{}<>=+#¢©®°•§¬¦¤»«^"
BADC=re.compile("["+S+"*]")
STR=re.compile("["+S+"'\"*’‘”“]+$")
clean=lambda s:s is not None and not BADC.search(s)
def words_ok(s):
    w=re.findall(r"[A-Za-z]+",s); return all(freq.get(x.lower(),0)>=3 or len(x)==1 for x in w)
NEG={'not','no','nor','never','none','neither','cannot'}
def sensitive(seg,new,r):
    if re.search(r"\d",new) or re.search(r"\d",seg): return True
    if any(w.lower() in NEG for w in re.findall(r"[A-Za-z]+",new)): return True
    w=re.findall(r"[A-Za-z]+",new)
    if w and w[0][0].isupper() and not re.search(r"[.!?:]['\"”’]?$|^$",r['left'].strip()[-2:]) : return True
    if re.search(r"\b(?:[ivxlc]+\.|chap|cap|ver|Ps|Matt|Luke|John|Cor|Rom|Gen|Isa|Heb)\.?\s*$",r['left'],re.I): return True
    return False
def in_note(pos):
    a=text.rfind('\n\n',0,pos); return text[a+2:a+7]=='[Note'
out=collections.Counter(); D=[]
for r in P:
    seg=r['seg']; T=r['tess']; U=r['uocr']; act=None
    letters=re.sub(r"[^A-Za-z]","",seg)
    # real section marks
    if re.fullmatch(r"§+",seg) and re.match(r"\s*(\d+|[ivxlcIVXLC]+)\b[.,— ]",r['right']+' '): act=('keep',seg)
    # footnote calls: word + stray tail, second engine reads word + number
    m=re.fullmatch(r"(.*?[A-Za-z][A-Za-z'’\-]*[.,;:!?\"”’')]*)"+"(["+S+"*'\"]+)",seg)
    if not act and U is not None:
        if m and not in_note(r['pos']):
            base=m.group(1); mu=re.fullmatch(r"(.+?)\s*(\d{1,3})",U.strip())
            if mu and norm(mu.group(1))==norm(base) and (T is None or norm(re.sub(r"\d+$","",T)).startswith(norm(base)[:4])):
                act=('notecall',f"{mu.group(1) if clean(mu.group(1)) else base}[{mu.group(2)}]") if NOTES>=5 else ('strip-mark',mu.group(1) if clean(mu.group(1)) else base)
        elif not letters and re.fullmatch(r"\d{1,3}",U.strip() or 'x') and not re.search(r"\d",seg):
            act=(('notenum',U.strip()) if in_note(r['pos']) else ('notecall',f"[{U.strip()}]")) if NOTES>=5 else ('delete','')
    if not act and T is not None and U is not None and norm(T)==norm(U) and clean(T) and clean(U):
        if norm(T)=='':
            if len(letters)<=1:
                p=U.strip() or T.strip()
                act=('delete','') if not p else (('punct',p) if p in ('“','”','"','‘','’') and len(seg)<=4 else None)
        elif words_ok(T) and len(T.split())<=3:
            sim=difflib.SequenceMatcher(None,norm(seg),norm(T)).ratio()
            new=U if re.sub(r'\W','',U)==re.sub(r'\W','',T) else T
            if r.get('margin'): act=('margin-debris','') if len(letters)<=2 else None
            elif '- ' in T or '- ' in U: act=None
            elif len(letters)<=1 and len(T.split())<=2: act=('review',new) if T==U else None
            elif sim>=0.6: act=('review',new) if sensitive(seg,new,r) else ('replace',new)
    D.append(dict(r,act=act[0] if act else 'open',new=act[1] if act else None)); out[act[0] if act else 'open']+=1
# note-call order check per leaf
byleaf=collections.defaultdict(list)
for d in D:
    if d['act']=='notecall' and d['leaf'] is not None: byleaf[d['leaf']].append(d)
bad=0
for lf,xs in byleaf.items():
    nums=[int(re.search(r"\[(\d+)\]$",x['new']).group(1)) for x in xs]
    if nums!=sorted(nums) or len(set(nums))!=len(nums):
        bad+=len(xs)
        for x in xs: x['act']='review'; x['why']='note numbers out of order on leaf'
out['notecall']-=bad; out['review']+=bad
json.dump(D,open(f'/tmp/rd/out/{ed}.decided.json','w'))
print(ed,'notes',NOTES,dict(out))
if len(sys.argv)>2:
    import random; random.seed(3)
    for k in sys.argv[2].split(','):
        xs=[d for d in D if d['act']==k]
        for d in random.sample(xs,min(10,len(xs))): print(' ',k,d['leaf'],'|',d['left'][-22:],'[',d['seg'][:30],'] ->',repr(d['new']),'|',d['right'][:18],'| T:',str(d['tess'])[:20],'U:',str(d['uocr'])[:20])
