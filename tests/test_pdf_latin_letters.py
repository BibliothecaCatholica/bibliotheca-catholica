"""A Latin edition's PDF is set with lang="la", and EB Garamond then swaps u for v (its Latin 'locl' feature): the English
"About this edition" page read "pvblic domain" and the printed web address was wrong. The PDF styles must turn that off."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import build_pdf


def test_pdf_styles_turn_off_the_latin_letter_swap():
    rule = next(r for r in build_pdf.CSS.split('\n') if r.startswith('html{'))
    assert 'font-feature-settings:"locl" 0' in rule
    assert 'font-language-override:normal' in rule
    assert 'font-feature-settings' not in build_pdf.CSS.replace(rule, '')  # nothing below may switch it back on
