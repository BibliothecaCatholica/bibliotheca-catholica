import importlib.util
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from rights_rule import nonrenewal_problems, pd_by_date  # noqa: E402
spec = importlib.util.spec_from_file_location('build_text_archive', ROOT / 'tools/build_text_archive.py')
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)


class TextArchiveTests(unittest.TestCase):
    def test_export_preserves_every_verified_text_and_its_provenance(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = archive.export(directory)
            c = __import__('hosted_counts').count()
            self.assertEqual(c['hosted'] + c['retired'], len(manifest['documents']))  # retired files are still served
            for entry in manifest['documents']:
                raw = (Path(directory) / entry['file']).read_bytes()
                self.assertEqual(entry['sha256'], hashlib.sha256(raw).hexdigest())
                self.assertEqual(entry['bytes'], len(raw))
                original = ROOT / 'data/texts' / Path(entry['file']).name
                self.assertEqual(original.read_bytes(), raw)
                record = json.loads((Path(directory) / entry['provenance']).read_text())
                if record.get('kind') == 'ocr-transcription':  # the Summa Supplement, transcribed from public-domain scans
                    self.assertTrue(record['rights'].startswith('Public domain in the USA.'))
                    if record.get('rightsBasis', 'pd-date') == 'pd-date':
                        self.assertTrue(all(pd_by_date(min(v['year'], record.get('firstPublicationYear', v['year']))) for v in record['volumes']))  # the rule runs on first publication, not on a later printing (the 1933 printing of the 1926 Queen of Seven Swords)
                    else:
                        self.assertEqual(nonrenewal_problems(record.get('nonRenewal')), [])
                    self.assertEqual(record['sha256'], entry['sha256'])
                elif record.get('kind') == 'open-access-book':  # a modern open-access book under its own license (CC BY)
                    self.assertTrue(record['rights'].startswith('Open license: CC BY'))
                    self.assertEqual(record['sha256'], entry['sha256'])
                    self.assertTrue(record['licenseUrl'].startswith('https://creativecommons.org/licenses/'))
                elif record.get('kind') == 'public-domain-text':  # On Christian Doctrine from CCEL NPNF1-02
                    self.assertTrue(record['rights'].startswith(('Public domain in the USA.', 'Open license', 'Permission granted')))
                    self.assertEqual(record['sha256'], entry['sha256'])
                    if record['rights'].startswith('Public domain in the USA.') and record.get('rightsBasis', 'pd-date') == 'pd-date':
                        # the dated scan's year, or the year printed in the text under an owner-approved scan exception
                        self.assertTrue(pd_by_date(record['iaWitness']['year'] if 'iaWitness' in record else record['scanException']['yearInText']))
                elif record.get('kind') == 'collation':  # Jerome, Isaiah prologue: Corpus Corporum / Migne PL 24
                    self.assertTrue(record['rights'].startswith('Public domain in the USA.'))
                    self.assertEqual(record['sha256'], entry['sha256'])
                    self.assertEqual(record['year'], 1845)
                    self.assertTrue(pd_by_date(record['year']))
                    self.assertEqual(record['collation']['agreement'], 1.0)
                elif record.get('kind') == 'machine-translation':  # a translation of ours (rule 13): CC BY 4.0, the license named in the record
                    self.assertTrue(record['rights'].startswith('Open license: CC BY 4.0'))
                    self.assertEqual(record['licenseUrl'], 'https://creativecommons.org/licenses/by/4.0/legalcode')
                    self.assertEqual(record['sha256'], entry['sha256'])
                    self.assertIsNone(record['translation']['humanReview'])
                else:
                    self.assertEqual(['Public domain in the USA.'], record['metadata']['Copyright'])
            exported = {e['editionId'] for e in manifest['documents']}
            self.assertTrue({'pg-50040', 'pg-18269', 'pg-5657'}.isdisjoint(exported))
            self.assertFalse((Path(directory) / 'CNAME').exists())
            readme = (Path(directory) / 'README.md').read_text()
            self.assertIn('by Cloudflare Pages', readme)
            self.assertNotIn('GitHub Pages', readme)

    def test_export_writes_no_cname_and_removes_a_stale_one(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / 'CNAME').write_text('texts.bibliothecacatholica.com\n')
            archive.export(Path(directory))
            self.assertFalse((Path(directory) / 'CNAME').exists())

    def test_texts_site_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            archive.export(Path(directory))
            h = (Path(directory) / '_headers').read_text()
        self.assertIn('Strict-Transport-Security: max-age=300\n', h)  # short start; no includeSubDomains or preload
        self.assertIn("Content-Security-Policy: default-src 'self';", h)
        self.assertIn("object-src 'none'", h)
        self.assertNotIn('Access-Control-Allow-Origin', h)  # Cloudflare Pages' default (*) stays: the reader fetches cross-origin
        main = (ROOT / '_headers').read_text()
        for line in ('X-Content-Type-Options: nosniff', 'Referrer-Policy: strict-origin-when-cross-origin'):
            self.assertIn(line, main)
            self.assertIn(line, h)
        self.assertNotIn('bluetooth=()', main)  # Chrome warns on the unrecognized feature (QA, 2026-11-30)
        self.assertNotIn('bluetooth=()', h)  # same for the texts host (QA, 2026-12-01)
        perm = [l.strip() for l in h.splitlines() if l.strip().startswith('Permissions-Policy:')]
        self.assertEqual(perm, [l.strip() for l in main.splitlines() if l.strip().startswith('Permissions-Policy:')][:1])

    def test_export_cannot_overwrite_the_main_website(self):
        with self.assertRaises(ValueError):
            archive.export(ROOT)
