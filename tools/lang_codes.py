"""BCP-47 codes for the language of a hosted edition (data/library.json `language`; English when absent).

One map for the static pages, the EPUB and PDF builds, and the study search index. The reader (scripts/library.js,
`langCode()`) keeps the same map; tests/test_edition_lang.py checks they agree. A language not listed here gets no code,
so no lang attribute is written for it rather than a wrong one.
"""
LANG_CODES = {'English': 'en', 'Latin': 'la', 'Spanish': 'es', 'French': 'fr', 'Italian': 'it', 'German': 'de', 'Portuguese': 'pt'}


def lang_code(edition):
    """The BCP-47 code of an edition's text: 'en' for English or when no language is recorded, None for an unmapped language."""
    return LANG_CODES.get((edition or {}).get('language') or 'English')


def lang_attr(edition):
    """` lang="xx"` for a hosted text whose language is not English (the page itself is lang="en"), else ''."""
    c = lang_code(edition)
    return ' lang="%s"' % c if c and c != 'en' else ''
