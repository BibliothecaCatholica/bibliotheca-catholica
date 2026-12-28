"""A zero-result search shows one calm sentence and three short buttons, no outside-tool promotion; touch screens lose the "( / )" hint."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / 'app.js').read_text(encoding='utf-8')


class SearchNothingFound(unittest.TestCase):
    def test_zero_state_has_three_buttons_and_no_promo(self):
        self.assertIn('class="page-head sr-none has-art plain-band"', JS)
        self.assertIn('Inside the texts</a><a class="btn ghost" href="#/authors">Browse authors', JS)
        self.assertIn("render(h+(R.length||citation?(SC.contextualCtas&&SC.contextualCtas.search_helper||''):'')", JS)

    def test_keyboard_hint_removed_on_touch(self):
        self.assertIn("matchMedia('(hover:none),(pointer:coarse)')", JS)

    def test_search_event_untouched(self):
        self.assertIn("track('search',{search_term:cleanTerm(q),search_scope:SCOPE_LABEL[searchScope]||'Everything',results_count:n})", JS)


if __name__ == '__main__':
    unittest.main()
