import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import translate_batches as tb

ORIG = 'Title\n\n*** START OF THE HOSTED TEXT ***\n\nPrimus liber de Deo.\n\nSecundus liber de homine, anno 1920.\n\nTertius liber.\n\n*** END OF THE HOSTED TEXT ***\n'


class Batches(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        (self.d / 'o.txt').write_text(ORIG)
        (self.d / 'h.txt').write_text('HEADER')

    def test_split_and_assemble(self):
        n, k = tb.split(self.d / 'o.txt', self.d / 'w', words=10)
        self.assertEqual(n, 3)
        self.assertEqual(k, 2)
        for i, texts in ((1, ['The first book on God.', 'The second book on man, in 1920.']), (2, ['The third book.'])):
            batch = json.loads((self.d / 'w' / ('batch-%03d.json' % i)).read_text())
            out = {'translations': [{'i': b['i'], 'text': t} for b, t in zip(batch['blocks'], texts)]}
            (self.d / 'w' / ('out-%03d.json' % i)).write_text(json.dumps(out))
        rep = tb.assemble(self.d / 'w', self.d / 'h.txt', self.d / 'out.txt')
        text = (self.d / 'out.txt').read_text()
        self.assertEqual(rep['blocks'], 3)
        self.assertTrue(text.startswith('HEADER\n\n' + tb.MARKS[0] + '\n\nThe first'))
        self.assertTrue(text.rstrip().endswith(tb.MARKS[1]))

    def test_refuses_missing_block(self):
        tb.split(self.d / 'o.txt', self.d / 'w', words=100)
        (self.d / 'w' / 'out-001.json').write_text(json.dumps({'translations': [{'i': 0, 'text': 'x'}]}))
        with self.assertRaises(SystemExit):
            tb.assemble(self.d / 'w', self.d / 'h.txt', self.d / 'out.txt')


if __name__ == '__main__':
    unittest.main()
