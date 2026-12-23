"""No self-hosted portrait may be a blank (solid black) file: a missing likeness must fall back to the initial, never a black arch."""
import json, unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class PortraitsNotBlank(unittest.TestCase):
    def test_every_hosted_portrait_has_content(self):
        bad = []
        for f in sorted((ROOT / 'assets/portraits').glob('*.webp')):
            lo, hi = Image.open(f).convert('L').getextrema()
            if hi < 25 or hi - lo < 8:
                bad.append(f.name)
        self.assertEqual(bad, [], 'blank portraits (remove them and their manifest entry so the initial shows)')

    def test_manifest_matches_files(self):
        m = json.loads((ROOT / 'data/portraits.json').read_text())
        have = {p.stem for p in (ROOT / 'assets/portraits').glob('*.webp')}
        self.assertEqual(have, set(m['portraits']))
        self.assertEqual(m['count'], len(m['portraits']))


if __name__ == '__main__':
    unittest.main()
