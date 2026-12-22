import subprocess, sys, tempfile, unittest, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BODY = ' '.join('word%d' % i for i in range(200))


def run(ours, ia):
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d) / 'a.txt', pathlib.Path(d) / 'b.html'
        a.write_text('*** START OF THE TRANSCRIPTION ***\n' + ours, encoding='utf-8')
        b.write_text('<pre>' + ia + '</pre>', encoding='utf-8')
        return subprocess.run([sys.executable, str(ROOT / 'tools/page_turn_check.py'), str(a), str(b), '--min', '20'],
                              capture_output=True, text=True).stdout


class PageTurnCheck(unittest.TestCase):
    def test_clean_text_reports_nothing(self):
        out = run(BODY, BODY)
        self.assertIn('0 places', out)
        self.assertIn('0 stretches', out)

    def test_a_dropped_stretch_is_reported(self):
        words = BODY.split()
        ours = ' '.join(words[:80] + words[120:])
        out = run(ours, BODY)
        self.assertIn('1 places where ours skips', out)

    def test_swapped_blocks_are_reported(self):
        words = BODY.split()
        ours = ' '.join(words[100:160] + words[:100] + words[160:])
        out = run(ours, BODY)
        self.assertIn('OUT-OF-ORDER', out)


if __name__ == '__main__':
    unittest.main()
