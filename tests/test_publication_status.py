"""tools/publication/publication_status.py: every hosted edition gets a row, and the reference edition passes every item."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools' / 'publication'))
import publication_status as P  # noqa: E402


class PublicationStatus(unittest.TestCase):
    def test_every_hosted_edition_and_the_reference(self):
        data = P.rows()
        hosted = [e['id'] for w in P.load('data/library.json')['works'] for e in w['editions'] if e.get('text') and not e.get('retired')]
        self.assertEqual(sorted(r[0] for r in data), sorted(hosted))
        orthodoxy = next(r for r in data if r[0] == 'pg-130-r2')
        self.assertEqual([k for k, (_, ok) in orthodoxy[2].items() if not ok], [])  # Orthodoxy is the standard

    def test_read_gate(self):
        self.assertEqual(P.read_gate('pg-1', {}), ('n/a', True))
        self.assertEqual(P.read_gate('ia-x', {}), ('not recorded', False))
        self.assertFalse(P.read_gate('ia-x', {'readRate': 0.9949})[1])
        self.assertTrue(P.read_gate('ia-x', {'readRate': 0.995})[1])


if __name__ == '__main__':
    unittest.main()
