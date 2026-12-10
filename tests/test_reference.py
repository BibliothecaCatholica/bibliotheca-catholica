"""Reference files (data/reference/; docs/REFERENCE-FILES.md): register, schema, and a clean full check of exactly the
committed files (the full check runs on Paladin against the downloaded source: tools/reference/check_reference.py)."""
import json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools/reference'))
import check_reference as C  # noqa: E402


class TestReference(unittest.TestCase):
    def test_register_schema_and_full_check_record(self):
        self.assertTrue(C.ci())

    def test_only_approved_sources(self):
        reg = C.register()
        self.assertEqual(sorted(reg), ['ce1913-wikisource'])  # each further source needs the owner's own approval

    def test_never_sources_absent(self):
        for f in C.FILES + ['sources.json']:
            self.assertIsNone(C.NEVER.search((C.REF / f).read_text(encoding='utf-8')), f)

    def test_outside_open_data(self):
        self.assertFalse((ROOT / 'data/open/reference').exists())
        open_text = ' '.join(p.read_text(encoding='utf-8', errors='ignore') for p in (ROOT / 'data/open').glob('*.json'))
        self.assertNotIn('data/reference', open_text)

    def test_every_string_cites_a_page_and_revision(self):
        for sid, page, revid, s, _ in C.strings(C.persons(), C.latin()):
            self.assertTrue(re.match(r'^(Page:Catholic Encyclopedia, volume ([1-9]|1[0-5])\.djvu/\d+$|Catholic Encyclopedia \(1913\)/.)', page), page)
            self.assertIsInstance(revid, int)
            self.assertTrue(s.strip())


if __name__ == '__main__':
    unittest.main()
