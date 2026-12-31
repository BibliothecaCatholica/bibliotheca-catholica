"""Bible index for the verse lookup in Search (December 30, 2026): every Douay-Rheims book we host, its chapter pages,
and the names readers type for it. Writes data/bible-index.json. Run after tools/build_text_pages.py."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
# work id -> names (lower case, no periods; a leading number is written as a digit). A name may belong to two books.
NAMES={
'book-of-genesis-douay-rheims':['genesis','gen','gn'],'book-of-exodus-douay-rheims':['exodus','exod','ex'],
'book-of-leviticus-douay-rheims':['leviticus','lev','lv'],'book-of-numbers-douay-rheims':['numbers','num','nm'],
'book-of-deuteronomy-douay-rheims':['deuteronomy','deut','dt'],'book-of-josue-douay-rheims':['josue','joshua','josh'],
'book-of-judges-douay-rheims':['judges','judg','jgs'],'book-of-ruth-douay-rheims':['ruth'],
'first-book-of-kings-douay-rheims':['1 kings','1 samuel','1 sam','1 kgs'],'second-book-of-kings-douay-rheims':['2 kings','2 samuel','2 sam','2 kgs'],
'third-book-of-kings-douay-rheims':['3 kings','1 kings','1 kgs'],'fourth-book-of-kings-douay-rheims':['4 kings','2 kings','2 kgs'],
'first-book-of-paralipomenon-douay-rheims':['1 paralipomenon','1 chronicles','1 chron','1 par'],'second-book-of-paralipomenon-douay-rheims':['2 paralipomenon','2 chronicles','2 chron','2 par'],
'first-book-of-esdras-douay-rheims':['1 esdras','ezra','esdras'],'second-book-of-esdras-douay-rheims':['2 esdras','nehemias','nehemiah','neh'],
'book-of-tobias-douay-rheims':['tobias','tobit','tob'],'book-of-judith-douay-rheims':['judith','jdt'],'book-of-esther-douay-rheims':['esther','est'],
'book-of-job-douay-rheims':['job'],'book-of-psalms-douay-rheims':['psalms','psalm','ps','psa'],'book-of-proverbs-douay-rheims':['proverbs','prov','prv'],
'ecclesiastes-douay-rheims':['ecclesiastes','eccles','eccl','qoheleth'],'canticle-of-canticles-douay-rheims':['canticle of canticles','canticles','song of songs','song of solomon','song','cant'],
'book-of-wisdom-douay-rheims':['wisdom','wis'],'ecclesiasticus-douay-rheims':['ecclesiasticus','sirach','sir','ecclus'],
'prophecy-of-isaias-douay-rheims':['isaias','isaiah','isa','is'],'prophecy-of-jeremias-douay-rheims':['jeremias','jeremiah','jer'],
'lamentations-of-jeremias-douay-rheims':['lamentations','lam'],'prophecy-of-baruch-douay-rheims':['baruch','bar'],
'prophecy-of-ezechiel-douay-rheims':['ezechiel','ezekiel','ezek','ez'],'prophecy-of-daniel-douay-rheims':['daniel','dan'],
'prophecy-of-osee-douay-rheims':['osee','hosea','hos'],'prophecy-of-joel-douay-rheims':['joel'],'prophecy-of-amos-douay-rheims':['amos'],
'prophecy-of-abdias-douay-rheims':['abdias','obadiah','obad'],'prophecy-of-jonas-douay-rheims':['jonas','jonah'],
'prophecy-of-micheas-douay-rheims':['micheas','micah','mic'],'prophecy-of-nahum-douay-rheims':['nahum','nah'],
'prophecy-of-habacuc-douay-rheims':['habacuc','habakkuk','hab'],'prophecy-of-sophonias-douay-rheims':['sophonias','zephaniah','zeph'],
'prophecy-of-aggeus-douay-rheims':['aggeus','haggai','hag'],'prophecy-of-zacharias-douay-rheims':['zacharias','zechariah','zech'],
'prophecy-of-malachias-douay-rheims':['malachias','malachi','mal'],
'first-book-of-machabees-douay-rheims':['1 machabees','1 maccabees','1 macc','1 mac'],'second-book-of-machabees-douay-rheims':['2 machabees','2 maccabees','2 macc','2 mac'],
'gospel-of-matthew-douay-rheims':['matthew','matt','mt'],'gospel-of-mark-douay-rheims':['mark','mk'],'gospel-of-luke-douay-rheims':['luke','lk'],
'gospel-of-john-douay-rheims':['john','jn'],'acts-douay-rheims':['acts','acts of the apostles'],'romans-douay-rheims':['romans','rom'],
'corinthians-1-douay-rheims':['1 corinthians','1 cor'],'corinthians-2-douay-rheims':['2 corinthians','2 cor'],'galatians-douay-rheims':['galatians','gal'],
'ephesians-douay-rheims':['ephesians','eph'],'philippians-douay-rheims':['philippians','phil'],'colossians-douay-rheims':['colossians','col'],
'thessalonians-1-douay-rheims':['1 thessalonians','1 thess','1 thes'],'thessalonians-2-douay-rheims':['2 thessalonians','2 thess','2 thes'],
'timothy-1-douay-rheims':['1 timothy','1 tim'],'timothy-2-douay-rheims':['2 timothy','2 tim'],'titus-douay-rheims':['titus','tit'],
'philemon-douay-rheims':['philemon','phlm','philem'],'hebrews-douay-rheims':['hebrews','heb'],'james-douay-rheims':['james','jas'],
'peter-1-douay-rheims':['1 peter','1 pet'],'peter-2-douay-rheims':['2 peter','2 pet'],'john-1-douay-rheims':['1 john','1 jn'],
'john-2-douay-rheims':['2 john','2 jn'],'john-3-douay-rheims':['3 john','3 jn'],'jude-douay-rheims':['jude'],
'apocalypse-douay-rheims':['apocalypse','revelation','revelations','rev','apoc'],
}
def main():
    lib=json.loads((ROOT/'data/library.json').read_text())
    tp=json.loads((ROOT/'data/text-pages.json').read_text())
    tp=tp.get('works',tp) if isinstance(tp,dict) else tp
    books=[]
    for w in lib['works']:
        if not w['id'].endswith('-douay-rheims'):continue
        assert w['id'] in NAMES,'no names for '+w['id']
        T=tp[w['id']]
        assert T['kind']=='ch',w['id']
        title=w['title'].replace(' (Douay-Rheims)','')
        chapters=[[int(x['num']),x['slug']] for x in T['items']]
        books.append({'id':w['id'],'t':title,'n':NAMES[w['id']],'c':chapters})
    missing=set(NAMES)-{b['id'] for b in books};assert not missing,missing
    assert len(books)==73,len(books)
    (ROOT/'data/bible-index.json').write_text(json.dumps(books,ensure_ascii=False,separators=(',',':'))+'\n')
    print('Bible index: %d books, %d chapters'%(len(books),sum(len(b['c']) for b in books)))
if __name__=='__main__':main()
