"""data/bible-index.json is current: tools/build_bible_index.py writes it from the hosted Douay-Rheims books (December 30, 2026)."""
import json,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class BibleIndex(unittest.TestCase):
    def test_index_is_current(self):
        now=(ROOT/'data/bible-index.json').read_text()
        subprocess.run([sys.executable,str(ROOT/'tools/build_bible_index.py')],check=True,capture_output=True)
        self.assertEqual(now,(ROOT/'data/bible-index.json').read_text(),'run tools/build_bible_index.py')
    def test_verse_ids_on_verse_pages(self):
        h=(ROOT/'work/prophecy-of-daniel-douay-rheims/ch/13-chapter-13/index.html').read_text()
        self.assertIn('<span class="vn" id="v1">1</span>',h);self.assertEqual(h.count('id="v1"'),1)
if __name__=='__main__':unittest.main()
