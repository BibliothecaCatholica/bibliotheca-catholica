import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import saints_emblems as E

class SaintsEmblems(unittest.TestCase):
    def test_check_passes(self):
        self.assertEqual(E.check(),[])
    def test_enough_entries(self):
        D=json.load(open(ROOT/'data/saints-emblems.json'))
        self.assertGreaterEqual(len([k for k in D if not k.startswith('_')]),10)
    def test_checker_catches_bad_text(self):
        D=json.load(open(ROOT/'data/saints-emblems.json'));k=next(iter(D))
        D[k]=dict(D[k],text=D[k]['text']+' extra')
        self.assertTrue(E.check(D))
    def test_unknown_saint_fails(self):
        D=json.load(open(ROOT/'data/saints-emblems.json'));D['not-a-saint']=next(iter(D.values()))
        self.assertTrue(any('not a saint' in b for b in E.check(D)))
if __name__=='__main__':unittest.main()
