import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import build_library as BL  # noqa: E402


class ScanHosts(unittest.TestCase):
    def test_archive_ids_use_archive_org(self):
        self.assertEqual(BL.scan_url('lebienheureuxray00corm'), 'https://archive.org/details/lebienheureuxray00corm')

    def test_mdz_ids_use_only_the_munich_digitisation_site(self):
        self.assertEqual(BL.scan_url('mdz-bsb11207929'), 'https://www.digitale-sammlungen.de/en/view/bsb11207929')
        self.assertNotEqual(BL.scan_url('mdz-bsb11207929'), 'https://archive.org/details/mdz-bsb11207929')

    def test_hab_ids_use_the_wolfenbuettel_digital_library(self):
        self.assertEqual(BL.scan_url('hab-413-theol-2f'), 'https://diglib.hab.de/drucke/413-theol-2f/start.htm')

    def test_only_three_hosts_are_accepted_for_transcriptions(self):
        self.assertEqual(sorted(BL.SCAN_HOSTS), ['https://archive.org/details/', 'https://diglib.hab.de/drucke/', 'https://www.digitale-sammlungen.de/en/view/bsb'])
        for bad in ('https://example.com/view/bsb1', 'https://www.digitale-sammlungen.de/en/view/other', 'http://archive.org/details/x'):
            self.assertFalse(bad.startswith(BL.SCAN_HOSTS), bad)


if __name__ == '__main__':
    unittest.main()
