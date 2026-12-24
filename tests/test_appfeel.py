"""Phone-app feel (scripts/appfeel.js, styles/appfeel.css): never on a first visit, dismissed for good, opening screen only in the home-screen app."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AppFeel(unittest.TestCase):
    def test_wired(self):
        tpl = (ROOT / 'tools/templates/index.html').read_text()
        self.assertIn('scripts/appfeel.js', tpl)
        self.assertIn('styles/appfeel.css', tpl)
        self.assertIn("continueRow('home')", (ROOT / 'app.js').read_text())
        self.assertTrue((ROOT / 'assets/app/splash-james-1000.webp').exists())

    def test_invitation_is_quiet(self):
        js = (ROOT / 'scripts/appfeel.js').read_text()
        self.assertIn('days>=2', js)                      # not on a first visit
        self.assertIn("set(DISMISS", js)                  # stays dismissed
        self.assertIn('Add to Home Screen', js)           # iPhone steps
        self.assertNotIn('BCAnalytics', js)               # no new analytics
        self.assertIn('if(!standalone())return', js)      # opening screen only in the installed app


if __name__ == '__main__':
    unittest.main()
