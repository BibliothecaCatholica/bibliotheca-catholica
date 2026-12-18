import re,sys,json,collections
from pathlib import Path
R=Path(__file__).resolve().parents[3]
lib=json.loads((R/'data/library.json').read_text())
retired=set()
def walk(o):
    if isinstance(o,dict):
        if o.get('text') and o.get('retired'): retired.add(Path(o['text']).name)
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
walk(lib)
pats={
 'lone-number':(re.compile(r'^\s*[\[\(]?(\d{1,4}|[ivxlc]{1,6})[\]\)]?\s*$'),'blank-bounded line that is only a number (page number or running head?)'),
 'hyphen-break':(re.compile(r'[a-z]-$'),'line ends in hyphen before lowercase continuation'),
 'symbol':(re.compile(r'[\\|¢®©°¦]'),'symbol inside text (note mark or OCR noise)'),
 'digit-glued':(re.compile(r'\b\d[a-z]{3,}\b'),'digit fused to word'),
}
MAX=25
rows=[];summary=[]
for f in sorted((R/'data/texts').glob('*.txt')):
    if f.name in retired: continue
    L=f.read_text(errors='replace').split('\n')
    found=collections.defaultdict(list)
    for i,l in enumerate(L):
        s=l.strip()
        if pats['lone-number'][0].match(l) and 0<i<len(L)-1 and not L[i-1].strip() and not L[i+1].strip():
            found['lone-number'].append(i)
        elif pats['hyphen-break'][0].search(l) and i+1<len(L) and re.match(r'[a-z]',L[i+1].strip() or ' ') and not f.name.startswith('pg-'):
            found['hyphen-break'].append(i)
        if pats['symbol'][0].search(l): found['symbol'].append(i)
        if pats['digit-glued'][0].search(l): found['digit-glued'].append(i)
    cnt=collections.Counter(l.strip() for l in L if 3<len(l.strip())<60)
    heads=[(k,v) for k,v in cnt.items() if v>=15 and re.search(r'[A-Za-z]{4}',k)]
    if not found and not heads: continue
    summary.append((f.name,{k:len(v) for k,v in found.items()},heads[:3]))
    rows.append(f'\n## {f.name}\n')
    for k,v in found.items():
        rows.append(f'- {k} ({len(v)} lines): {pats[k][1]}')
        for i in v[:6]:
            ctx=' / '.join(x.strip()[:60] for x in L[max(0,i-1):i+2] if x.strip())
            rows.append(f'  - line {i+1}: {ctx[:170]}')
    for k,v in heads: rows.append(f'- repeated line x{v} (running head or heading?): "{k}"')
open(Path(__file__).with_name('candidates.md'),'w').write('\n'.join(rows))
print(len(summary),'editions with candidates')
for s in summary[:5]:print(s)
