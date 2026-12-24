import os,re,sys,json
ia,first,last,outp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
B=os.path.expanduser('~/bibliotheca/cache/uocr/'+ia)
BL=re.compile(r'<BLOCK>(\w+)(?:<LEVEL\d>)?\[(\d+), (\d+), (\d+), (\d+)\]<FORK>',re.S)
MARK=re.compile(r'^\s*(?:[*†‡§¶‖]|\d{1,3}\s)')
def blocks(leaf):
    s=open(f'{B}/{leaf+1:04d}-s1.txt',encoding='utf8').read().replace('<PAGE>','')
    ms=list(BL.finditer(s)); out=[]
    for i,m in enumerate(ms):
        t=s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip()
        out.append((m.group(1),tuple(int(m.group(k)) for k in (2,3,4,5)),t))
    return out
missing_fallback=[]
paras=[]   # each: [kind,text]  kind: p (body) h (heading) n (note) v (verse)
pending=[]
END=re.compile(r'[.!?:;"”’\')\]]\s*[\d*†‡§]{0,2}$')
def flush_notes():
    global pending
    for n in pending: paras.append(['n',n])
    pending=[]
for leaf in sorted(int(f[:4])-1 for f in os.listdir(B) if f.endswith('-s1.txt') and first<=int(f[:4])-1<=last+10):
    try: bl=blocks(leaf)
    except FileNotFoundError:
        print('no OCR-2 page; archive text used for leaf',leaf)
        dj=open(os.path.expanduser('~/bibliotheca/cache/'+ia+'_djvu.xml'),encoding='utf8').read().split('<OBJECT ')[1:]
        w=' '.join(re.findall(r'>([^<>]+)</WORD>',dj[leaf])); w=re.sub(r'\s+',' ',w)
        w=re.sub(r'^(?:\d+\s+THE DARK NIGHT\s*\[BOOK [IVX]+\.?|CHAP\S*\s*[IVXL]+\.?\]?\s*OF THE SOUL\.?\s*\d+)\s*','',w)
        w=re.sub(r'(\w)- (\w)',lambda m:m.group(1)+m.group(2),w)
        parts=re.split(r'(?<=[.;:!?\'"”’)])\s+(?=\d{1,2}\.\s+[A-Z])',w)
        bl=[('text',(40,100+i,840,500+i),p) for i,p in enumerate(parts)]
        missing_fallback.append(leaf)
    in_notes=False; versebuf=[]
    def endverse():
        global versebuf
        if versebuf: paras.append(['v','\n'.join(versebuf)]); versebuf=[]
    for typ,(x0,y0,x1,y1),t in bl:
        if re.search(r'Digitized by the Internet Archive|Digitized by Google|Original from|archive\.org/details|Lyrasis|Sloan Foundation',t): continue
        if t.lstrip().startswith('<table'):
            rows=re.findall(r'<tr>(.*?)</tr>',t,flags=re.S)
            t='\n'.join(' ... '.join(re.sub(r'<[^>]+>','',c).replace('&#x27;',"'").replace('&amp;','&').strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,flags=re.S) if re.sub(r'<[^>]+>','',c).strip()) for r in rows)
            endverse(); paras.append(['p',t]); continue
        rawlines=[l.strip() for l in t.replace('<MERGE>','').split('\n') if l.strip()]
        if typ=='text' and len(rawlines)>=3 and max(len(l) for l in rawlines)<72 and not (y0>700 and MARK.match(t)):
            endverse(); paras.append(['v','\n'.join(rawlines)]); continue
        t=re.sub(r'\s*\n\s*',' ',t).replace('<MERGE>','').strip(); t=re.sub(r'\$\s*\^\{\s*([^}]*?)\s*\}\s*\$',r'\1',t); t=re.sub(r'\$\\underline\{\\text\{([^}]*)\}\}\$',r'\1',t)
        if re.search(r'Digitized by the Internet Archive|Digitized by Google|Original from|archive\.org/details|Lyrasis|Sloan Foundation',t): continue
        if typ in('header','footer','page_number','image') or not t: continue
        if typ=='title': endverse(); paras.append(['h',re.sub(r'^[\s_–—\-.]+|[\s_]+$','',t)]); continue
        if typ=='page_footnote': endverse(); paras.append(['n',t]); continue
        # text block
        if in_notes or (y0>700 and MARK.match(t) and (y1-y0)<60) or (re.match(r'^\s*[*†‡§¶‖]',t) and len(t)<450 and (y0>400 or len(t)<200)): endverse(); in_notes=True; paras.append(['n',t]); continue
        if (y1-y0)<=28 and (x1-x0)<560 and len(t)<70:   # a verse line
            versebuf.append(t); continue
        endverse()
        # continue a paragraph that broke at the page foot
        if paras and paras[-1][0]=='p' and not END.search(paras[-1][1]) and not pending_before_block(paras) if False else False: pass
        paras.append(['p',t])
    endverse()
# join paragraphs split by a page foot: previous body paragraph with no sentence end, next body paragraph starts lowercase
out=[]; 
i=0
items=paras
# place notes after the paragraph that finishes: move 'n' items past a following continuation paragraph
res=[]
for kind,t in items:
    if kind=='p' and res:
        # find last non-note
        j=len(res)-1
        while j>=0 and res[j][0]=='n': j-=1
        if j>=0 and res[j][0]=='p' and (not END.search(res[j][1]) or (res[j][1][-1:] in ';,”"—' and t[:1].islower())) and not re.search(r'[\d.]$',res[j][1]) and len(res[j][1])>60 and not re.match(r'\d{1,2}\.\s',t) and not t.isupper():
            a=res[j][1]
            res[j][1]=(a[:-1]+t) if a.endswith('-') and t[:1].islower() else a+' '+t
            # notes between stay after merged paragraph
            continue
    res.append([kind,t])
# move notes that sit before an unfinished paragraph? keep: notes follow merged paragraph (they were appended after)
# reorder: a note recorded before the continuation was merged now precedes? ensure notes come after the paragraph they cite
fin=[];held=[]
for kind,t in res:
    if kind=='n': held.append(t); continue
    fin.append((kind,t))
    if kind=='p' and END.search(t) or kind!='p':
        for n in held: fin.append(('n',n))
        held=[]
for n in held: fin.append(('n',n))
txt='\n\n'.join(('[Note: '+t+']') if k=='n' else t for k,t in fin)+'\n'
txt=re.sub(r'\$\s*\^\{\s*([^}]*?)\s*\}\s*\$',r'\1',txt); txt=re.sub(r'\$\\underline\{\\text\{([^}]*)\}\}\$',r'\1',txt)
open(outp,'w',encoding='utf8').write(txt)
import collections; print(collections.Counter(k for k,_ in fin),len(txt.split()))
