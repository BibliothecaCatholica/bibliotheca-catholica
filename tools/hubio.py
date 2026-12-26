"""Load/save the hub snapshot. data/catholic-hub.json is the source of truth; save() also writes the two browser files:

  data/data.js            window.HUB_DATA     core, loaded on every page: eras, resources, and slim authors (no detail
                                              fields), plus detailV (a content token)
  data/authors-detail.js  window.HUB_DETAIL   {by:{id:{detail fields}}}: loaded on demand by the author page and timeline

The `isidore` folder list stays in the JSON as a maintenance source (tools/build_isidore_names.py) but is no longer shipped
(the Isidore Index was removed in December 2026). merged() rebuilds the snapshot from the two files plus that list
(tests/test_catalog.py checks it equals the JSON)."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# author fields only the author page (and the timeline's source collections) read
DETAIL=('extract','links','intro','books','media','qidWork','isidoreFolder')
def load():return json.loads((ROOT/'data/catholic-hub.json').read_text())
def dumps(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'))
def split(h):
    core={k:v for k,v in h.items() if k not in('authors','isidore')};authors=[];by={}
    for a in h['authors']:
        c={};d={}
        for k,v in a.items():(d if k in DETAIL else c)[k]=v
        cr=a.get('imgCredit')
        if cr is not None:  # list thumbnails need only img + pd; the full credit (and non-pd img) waits for the author page
            d['imgCredit']=cr;c.pop('imgCredit',None)
            if cr.get('pd'):c['imgCredit']={'pd':True}
            else:
                if 'img' in c:d['img']=c.pop('img')
        if d:by[a['id']]=d
        authors.append(c)
    det=dumps({'by':by})
    tok=lambda s:hashlib.sha1(s.encode()).hexdigest()[:10]
    core['authors']=authors;core['detailV']=tok(det)
    return core,det
def save(h):
    (ROOT/'data/catholic-hub.json').write_text(dumps(h)+'\n')
    core,det=split(h)
    (ROOT/'data/data.js').write_text('window.HUB_DATA='+dumps(core)+';\n')
    (ROOT/'data/authors-detail.js').write_text('window.HUB_DETAIL='+det+';\n')
def _js(p):s=(ROOT/p).read_text();return json.loads(s[s.index('=')+1:].strip().rstrip(';'))
def merged():
    """The full snapshot rebuilt from the two browser files, keys in the JSON's order."""
    core=_js('data/data.js');det=_js('data/authors-detail.js')['by']
    src=load();out={}
    for k in src:
        if k=='authors':
            L=[]
            for a,o in zip(core['authors'],src['authors']):
                m=dict(a);m.update(det.get(a['id'],{}));L.append({k2:m[k2] for k2 in o if k2 in m} if set(m)==set(o) else m)
            out[k]=L
        elif k=='isidore':out[k]=src[k]
        else:out[k]=core.get(k)
    return out
if __name__=='__main__':save(load());print('wrote data/data.js, data/authors-detail.js')
