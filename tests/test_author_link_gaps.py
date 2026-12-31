"""A hosted book whose author line names a Catholic Authors writer must carry that writer's authorId, or the author page cannot
list it (Sertillanges and Walter Hilton, December 31, 2026). tools/build_library.py fails the build on the gap."""
import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import build_library as BL
HUB=json.loads((ROOT/'data/catholic-hub.json').read_text())['authors']
LIB=json.loads((ROOT/'data/library.json').read_text())['works']
class AuthorLinkGaps(unittest.TestCase):
    def test_every_named_author_is_linked(self):
        self.assertEqual(BL.author_link_gaps(LIB,HUB),[])
    def test_the_gap_is_found(self):
        w=[{'id':'x','author':'A.-D. Sertillanges'},{'id':'y','author':'Hermas (translated by Charles Taylor)'},{'id':'z','author':'Walter Hilton'}]
        self.assertEqual([g[0] for g in BL.author_link_gaps(w,HUB)],['x','y','z'])
    def test_anthologies_and_linked_works_pass(self):
        w=[{'id':'a','author':'Clement of Rome, Ignatius of Antioch, Polycarp, and others'},{'id':'b','author':'Walter Hilton','authorId':'walter-hilton'}]
        self.assertEqual(BL.author_link_gaps(w,HUB),[])
if __name__=='__main__':unittest.main()
