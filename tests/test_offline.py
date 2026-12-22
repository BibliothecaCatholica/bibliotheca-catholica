"""Save a book for offline (scripts/offline.js, sw.js): the saved cache is its own, is never trimmed or deleted, and never holds audio, EPUB, or PDF."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class OfflineBooks(unittest.TestCase):
    def test_saved_cache_is_separate_and_untouched_by_the_ordinary_cache(self):
        sw = (ROOT / 'sw.js').read_text()
        self.assertIn("SAVED='bc-saved-v1'", sw)
        self.assertNotIn("indexOf('bc-saved-", sw)
        self.assertNotIn('caches.delete(SAVED', sw)
        # the trim works on CACHE only, and a saved file is refreshed whenever the network answers
        self.assertIn("caches.open(CACHE).then(function(c){return c.put(req,copy).then(function(){return trim(c)})", sw)
        self.assertIn('refreshSaved(req,res.clone())', sw)
        # the cleanup of old caches only touches the ordinary prefix
        self.assertIn("k.indexOf('bc-offline-')===0&&k!==CACHE", sw)

    def test_saved_copy_leaves_out_audio_epub_pdf(self):
        js = (ROOT / 'scripts/offline.js').read_text()
        self.assertNotRegex(js, r'downloads/|\.epub|\.pdf|data/audio|\.mp3')
        self.assertIn('Audio, EPUB, and PDF', js)

    def test_script_is_loaded_and_wired(self):
        tpl = (ROOT / 'tools/templates/index.html').read_text()
        self.assertIn('scripts/offline.js', tpl)
        self.assertIn('BCOffline.row()', (ROOT / 'app.js').read_text())
        self.assertIn('data-off-sum', (ROOT / 'scripts/reader.js').read_text())
        self.assertIn("'Read offline'", (ROOT / 'scripts/library.js').read_text())

    def test_unsupported_and_full_storage_are_said_plainly(self):
        js = (ROOT / 'scripts/offline.js').read_text()
        self.assertIn('not available in this one', js)
        self.assertIn('not enough storage on this device', js)


if __name__ == '__main__':
    unittest.main()
