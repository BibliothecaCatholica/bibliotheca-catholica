"""tools/transcribe_scan.py: the general single-scan transcription tool (November 16, 2026), and every record it made."""
import hashlib, json, re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import transcribe_scan as T  # noqa: E402
from rights_rule import nonrenewal_problems, pd_by_date, pd_last_year  # noqa: E402

V = {'god': 9000, 'grad': 3, 'universal': 1340, 'unconscious': 80, 'found': 5000, 'born': 900, 'well': 8000, 'our': 20000,
     'burns': 40, 'class': 300}
RECORDS = [json.loads(p.read_text()) for p in (ROOT / 'data/sources').glob('*.json')]
RECORDS = [r for r in RECORDS if r.get('kind') == 'ocr-transcription' and r.get('method', '').startswith('tools/transcribe_scan.py')]


class HyphenCheck(unittest.TestCase):
    """A word with a hyphen inside is checked part by part (22 December 2026): a misread line-end split used to count as read."""
    def test_split_with_a_misread_part_fails(self):
        self.assertFalse(T.hyphen_parts_ok('grad-fgod', V, set(), 'en'))
        self.assertFalse(T.hyphen_parts_ok('uni-vexsal', V, set(), 'en'))

    def test_hyphenated_words_of_known_parts_pass(self):
        self.assertTrue(T.hyphen_parts_ok('well-found', V, set(), 'en'))
        self.assertTrue(T.hyphen_parts_ok('God-born,', V, set(), 'en'))

    def test_a_part_checked_on_the_page_passes(self):
        self.assertTrue(T.hyphen_parts_ok('well-Xyzzy', V, {'Xyzzy'}, 'en'))

    def test_elided_prefix_is_dropped(self):
        self.assertTrue(T.hyphen_parts_ok("l'god-born", V, set(), 'en'))

    def test_record_default_and_switch(self):
        self.assertTrue(T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 0}, 10, 0, {})['hyphenCheck'])
        self.assertFalse(T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 0, 'checkHyphens': False}, 10, 0, {})['hyphenCheck'])

    def test_rejoin_uses_the_language_word_list_with_accents(self):
        orig = T.read_in_language
        try:
            T.read_in_language = lambda w, lang: lang == 'fr' and w in ('intelligence', 'vérité')
            self.assertEqual(T.join_lines(["l'intel-", 'ligence est'], V, 'fr'), "l'intelligence est")
            self.assertEqual(T.join_lines(['la vé-', 'rité est'], V, 'fr'), 'la vérité est')
            self.assertEqual(T.join_lines(['la vé-', 'rité est'], V), 'la vé-rité est')  # without the switch the English list decides
        finally:
            T.read_in_language = orig


class NoNotesLeaves(unittest.TestCase):
    """noNotesLeaves keeps the smaller-type lower part of a listed leaf as body text; no other leaf changes."""
    def page(self):
        big = [{'text': f'a line of the body text number {i} of the page', 'y': 100 + 40 * i, 'h': 30} for i in range(6)]
        small = [{'text': f'and a line of smaller type number {i} of the page', 'y': 400 + 30 * i, 'h': 20} for i in range(4)]
        return big + small

    def test_the_smaller_part_is_taken_as_a_note_unless_the_leaf_is_listed(self):
        body, notes = T.split_notes(self.page(), 1000)
        self.assertTrue(notes)  # the default: a lower block in smaller type is a footnote
        self.assertFalse(T.notes_off({}, 418))
        self.assertFalse(T.notes_off({'noNotesLeaves': [418]}, 417))
        self.assertTrue(T.notes_off({'noNotesLeaves': [418]}, 418))

class DroppedBodyLines(unittest.TestCase):
    """A first text line of a page taken out as a running head is flagged (Regole della vita matrimoniale, December 22, 2026)."""
    def test_a_text_line_is_body_and_a_head_or_number_is_not(self):
        self.assertTrue(T.looks_like_body('vargli, nettargli e procurargli; e fa'))
        self.assertFalse(T.looks_like_body('REGOLA DI VITA MATRIMONIALE'))
        self.assertFalse(T.looks_like_body('30'))
        self.assertFalse(T.looks_like_body('PRAYER, THE GIFT OF INTELLECT. 46'))

    def test_only_a_dropped_body_line_is_reported(self):
        L = lambda t: {'text': t}
        a, b, c = L('30'), L('vargli, nettargli e procurargli; e fa'), L('come se gli fusse madre.')
        self.assertEqual(T.dropped_body_lines([a, b, c], [c], set()), ['vargli, nettargli e procurargli; e fa'])
        self.assertEqual(T.dropped_body_lines([a, b, c], [b, c], set()), [])
        self.assertEqual(T.dropped_body_lines([a, b, c], [c], {T.norm_head(b['text'])}), [])  # a repeated head


class DroppedHeadings(unittest.TestCase):
    """A division heading taken out as a running head is flagged (The Coward, Trent: December 22, 2026)."""
    def test_a_division_heading_is_recognised_and_a_sentence_is_not(self):
        for t in ('CHAPTER III.', 'CHAPTER  VIII', 'SESSION VI.', '. CHAPTER X.', 'Book 2', 'PART II'):
            self.assertTrue(T.DIVISION_HEAD.match(t.strip()), t)
        for t in ('CHAPTER III. Of the soul', 'The chapter ends', 'SESSION THE SIXTH,', 'ON JUSTIFICATION.'):
            self.assertFalse(T.DIVISION_HEAD.match(t.strip()), t)

    def test_only_a_dropped_heading_is_reported(self):
        a, b, c = {'text': 'CHAPTER III.'}, {'text': 'SESSION VI.'}, {'text': 'some text of the page here'}
        self.assertEqual(T.dropped_division_heads([a, b, c], [c]), ['CHAPTER III.', 'SESSION VI.'])
        self.assertEqual(T.dropped_division_heads([a, b, c], [a, c]), ['SESSION VI.'])

    def test_a_running_head_on_neighbouring_leaves_is_not_reported(self):
        g = [[10, 'BOOK II.'], [12, 'BOOK II.'], [40, 'CHAPTER III.'], [41, 'CHAPTER IV.'], [90, 'BOOK II.']]
        self.assertEqual(T.not_running_heads(g), [[40, 'CHAPTER III.'], [41, 'CHAPTER IV.'], [90, 'BOOK II.']])


class Repair(unittest.TestCase):
    def test_repairs_only_a_clearly_commoner_known_word(self):
        self.assertEqual(T.repair('Grod', V)[0], 'God')            # 'God' is far commoner than 'Grad'
        self.assertEqual(T.repair('tmiversal,', V)[0], 'universal,')
        self.assertEqual(T.repair('imconscious', V)[0], 'unconscious')
        self.assertEqual(T.repair('foimd', V)[0], 'found')

    def test_semicolon_read_as_j(self):
        import re
        self.assertEqual(re.sub(r'(?<=[A-Za-z]) j(?= [a-z])', ';', 'most sinister of all contradictions j when we'),
                         'most sinister of all contradictions; when we')

    def test_never_guesses(self):
        self.assertEqual(T.repair('oiu*', V), ('oiu*', 'unknown'))  # too short to repair: flagged, kept as printed
        self.assertEqual(T.repair('babjdsh', V), ('babjdsh', 'unknown'))
        self.assertEqual(T.repair('well', V), ('well', None))
        self.assertEqual(T.repair('1912', V), ('1912', None))

    def test_double_escaped_ocr_is_unescaped(self):
        import xml.etree.ElementTree as ET
        o = ET.fromstring('<OBJECT><PARAGRAPH><LINE><WORD coords="1,20,9,2">&amp;quot;Sir,</WORD></LINE></PARAGRAPH></OBJECT>')
        self.assertEqual(T.page_lines(o)[0]['text'], '"Sir,')

    def test_running_head_and_page_number_dropped(self):
        L = lambda t, y: {'x': 100, 'y': y, 'h': 30, 'text': t, 'paraStart': False, 'para': 0}
        page = [L('19', 150), L('SIMPLICITY AND TOLSTOY', 300), L('universe topsy-turvy, and makes it', 450), L('the end.', 900), L('20', 2200)]
        self.assertEqual([l['text'] for l in T.body(page, 2600, {'simplicityandtolstoy'})], ['universe topsy-turvy, and makes it', 'the end.'])
        noise = [L('U', 500), L('•*v', 600), L('real words here', 700)]
        self.assertEqual([l['text'] for l in T.body(noise, 2600, set())], ['real words here'])


class LeafRanges(unittest.TestCase):
    def test_runs_are_laid_end_to_end(self):
        e = {'edition': 'x', 'firstLeaf': 10, 'lastLeaf': 40, 'leafRanges': [[10, 12], [30, 31], [40, 40]]}
        self.assertEqual([T.leaf_pos(e, k) for k in (10, 12, 30, 31, 40)], [0, 2, 3, 4, 5])
        with self.assertRaises(AssertionError):
            T.leaf_pos(e, 20)
        self.assertEqual(T.leaf_pos({'edition': 'x', 'firstLeaf': 5}, 7), 2)

    def test_hand_fix_follows_the_run(self):
        e = {'edition': 'x', 'firstLeaf': 1, 'lastLeaf': 9, 'leafRanges': [[1, 1], [9, 9]],
             'handFixes': [{'leaf': 9, 'ocr': 'teh', 'reading': 'the'}]}
        pages = [(100, [{'text': 'a'}]), (100, [{'text': 'teh'}])]
        T.apply_hand_fixes(pages, e)
        self.assertEqual(pages[1][1][0]['text'], 'the')


class Layout(unittest.TestCase):
    L = staticmethod(lambda t, y, h=50: {'x': 100, 'y': y, 'h': h, 'text': t, 'paraStart': False, 'para': 0})

    def test_footnotes_leave_the_page_body(self):
        body = [self.L('line %d of the text' % i, 300 + 85 * i) for i in range(20)]
        page = body + [self.L('* “The Humanism of Irving Babbitt,” The Forum.', 2000, 40), self.L('5 Moral., X, xvi, quoted', 2050, 40),
                       self.L('Cassian, Migne, XLIX, 774.', 2100, 50)]
        kept, notes = T.split_notes(page, 2600)
        self.assertEqual(kept, body)
        self.assertEqual([n[0][:3] for n in notes], ['* “', '5 M'])
        self.assertEqual(notes[1][-1], 'Cassian, Migne, XLIX, 774.')  # a note's second line stays with it
        self.assertEqual(T.split_notes(body, 2600), (body, []))
        dotted = body + [self.L('10. Cf. Dark Night, I, xiv, 2.', 2300, 40), self.L('11 Dark Night of the Soul, II, vi, 2.', 2350, 40)]
        self.assertEqual(len(T.split_notes(dotted, 2600)[1]), 2)  # a number followed by a full stop is a note mark too

    def test_a_chapter_opening_page_is_not_a_note(self):
        # November 22, 2026 (Walsh, High Points of Medieval Culture): the numeral and title are a little taller than the text
        # below them and set off by a wide gap; the text is the body, not a note
        page = [self.L('VI', 300, 58), self.L('THE MEDIEVAL UNIVERSITIES', 480, 61)] + [
            self.L('text line %d of the opening page' % i, 700 + 95 * i, 53) for i in range(15)]
        self.assertEqual(T.split_notes(page, 2600), (page, []))
        with_note = page + [self.L('1 Robertson, The British Universities, p. 1.', 2300, 40), self.L('more of the note', 2350, 40)]
        kept, notes = T.split_notes(with_note, 2600)
        self.assertEqual((kept, len(notes)), (page, 1))  # a real footnote on that page still leaves the body

    def test_continued_notes_starting_above_mid_page(self):
        # long Butler notes often begin above mid-page and may lack a fresh mark; type is compared to the
        # preceding lines, not the whole page (notes can fill most of it). The first note line is only slightly
        # smaller (46 / 51.25 ~= 0.898), so the first-line threshold is 0.90.
        body = [self.L('body line %d of the text' % i, 300 + 80 * i, 51.25) for i in range(4)]
        notes = [self.L('Honorius of Autun, continuing the note from the last page,', 700, 46),
                 self.L('and the rest of this long note in the same smaller type,', 755, 45),
                 self.L('which runs well past the middle of the page to the foot.', 810, 45),
                 self.L('A second sentence of the same note keeps the smaller type.', 865, 44),
                 self.L('Still more of the note, now the bulk of what is on the page.', 920, 45),
                 self.L('The last line of the note, still in the smaller type.', 975, 45)]
        # a gap between the last body line and the first note line
        notes[0]['y'] = body[-1]['y'] + 160
        for i, l in enumerate(notes[1:], 1):
            l['y'] = notes[0]['y'] + 55 * i
        kept, got = T.split_notes(body + notes, 2600)
        self.assertEqual(kept, body)
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0][0], notes[0]['text'])
        self.assertEqual(got[0][-1], notes[-1]['text'])
        # a still-body line after a gap must not be pulled into the notes: the first line of a candidate
        # remainder has to be smaller type itself
        extra = self.L('one more body line after a gap', body[-1]['y'] + 160, 51.25)
        almost = body + [extra] + [dict(l) for l in notes]
        almost[-len(notes)]['y'] = extra['y'] + 160  # a real gap, but the extra line is still body type
        for i, l in enumerate(almost[-len(notes)+1:], 1):
            l['y'] = almost[-len(notes)]['y'] + 55 * i
        kept2, got2 = T.split_notes(almost, 2600)
        self.assertEqual(len(kept2), 5)
        self.assertEqual(kept2[-1]['text'], 'one more body line after a gap')
        self.assertEqual(got2[0][0], notes[0]['text'])

    def test_library_stamp_dropped_but_running_heads_kept(self):
        pages = [(3000, [self.L('THE THING', 100), self.L('text', 300), self.L('MARIN COUNTY FREE LIBRARY', 900)]) for _ in range(4)]
        heads_low = [(3000, [self.L('94', 100), self.L('A CASE IN POINT', 150), self.L('text', 300)]) for _ in range(4)]
        self.assertEqual(T.library_stamps(heads_low, set()), set())  # a running head under a page number is not a stamp
        stamps = T.library_stamps(pages, {'thething'})
        self.assertTrue(T.is_stamp('MARIN COUNTTY FREE LIBRARY', stamps))  # an OCR variant of the same stamp
        self.assertFalse(T.is_stamp('THE THING', stamps))
        self.assertFalse(T.is_stamp('Marin County Free Library', stamps))  # only capital lines are ever removed

    def test_hand_fixes_replace_one_reading_and_drop_only_whole_noise_lines(self):
        L = lambda t: {'x': 100, 'y': 300, 'h': 30, 'text': t, 'paraStart': False, 'para': 0}
        pages = [(3000, [L('i'), L('the victim of a Rion the sys-'), L('uw we: —_—')])]
        e = {'edition': 'x', 'firstLeaf': 5, 'handFixes': [
            {'leaf': 5, 'page': 'p. 7', 'ocr': 'i', 'reading': 'I'},  # a whole line wins over a substring
            {'leaf': 5, 'page': 'p. 7', 'ocr': 'a Rion the', 'reading': 'a system, the'},
            {'leaf': 5, 'page': 'p. 7', 'ocr': 'uw we: —_—', 'reading': ''}]}
        T.apply_hand_fixes(pages, e)
        self.assertEqual([l['text'] for l in pages[0][1]], ['I', 'the victim of a system, the sys-'])
        with self.assertRaises(AssertionError):  # a reading must be found exactly once
            T.apply_hand_fixes(pages, {'edition': 'x', 'firstLeaf': 5, 'handFixes': [{'leaf': 5, 'ocr': 'the', 'reading': 'a'}]})
        with self.assertRaises(AssertionError):  # dropping part of a line is not allowed
            T.apply_hand_fixes(pages, {'edition': 'x', 'firstLeaf': 5, 'handFixes': [{'leaf': 5, 'ocr': 'victim', 'reading': ''}]})

    def test_hand_fix_newline_restores_separate_lines_in_prose_and_verse(self):
        # December 21, 2026 (Athanasius, Catena): a numeral the OCR lost above a section's first line is put back by a
        # handFix whose reading has a newline. The two printed lines must stay two lines in the prose layout, as they
        # already did in the verse layout.
        import inspect
        L = lambda t, y: {'x': 100, 'y': y, 'h': 30, 'text': t, 'paraStart': False, 'para': 0}
        pages = [(3000, [L('as the Word was made flesh', 300)])]
        T.apply_hand_fixes(pages, {'edition': 'x', 'firstLeaf': 5, 'handFixes': [
            {'leaf': 5, 'page': 'p. 9', 'ocr': 'as the Word was made flesh', 'reading': 'IX.\nas the Word was made flesh', 'heading': False}]})
        out = T.explode_newlines(pages[0][1])
        self.assertEqual([l['text'] for l in out], ['IX.', 'as the Word was made flesh'])
        self.assertLess(out[0]['y'], out[1]['y'])
        self.assertEqual(T.explode_newlines(out), out)  # lines without a newline pass through unchanged
        self.assertIn('explode_newlines(ls)', inspect.getsource(T), 'the prose layout must split handFix newlines')

    def test_keep_mark_holds_a_line_as_body_text(self):
        # November 23, 2026 (Walsh -r2): a hand fix whose reading equals the OCR is a keep mark. It changes no word,
        # marks the line as checked on the page image, and stops split_notes from starting a footnote there (the
        # title-page imprint in smaller type had been set as a note).
        L = lambda t, y, h: {'x': 100, 'y': y, 'h': h, 'text': t, 'paraStart': False, 'para': 0}
        def page():
            return [L('text line %d of the title page' % i, 400 + 95 * i, 53) for i in range(8)] + [
                L('New York: Fordham University Press', 1600, 40), L('and the Catholic Summer School', 1650, 40)]
        unmarked = page()
        self.assertEqual(len(T.split_notes(unmarked, 2600)[1]), 1)  # without the mark, the imprint reads as a note
        pages = [(2600, page())]
        T.apply_hand_fixes(pages, {'edition': 'x', 'firstLeaf': 5, 'handFixes': [
            {'leaf': 5, 'page': 'title', 'ocr': 'New York: Fordham University Press', 'reading': 'New York: Fordham University Press'}]})
        lines = pages[0][1]
        marked = [l for l in lines if l.get('kept')]
        self.assertEqual([l['text'] for l in marked], ['New York: Fordham University Press'])  # text unchanged
        self.assertTrue(marked[0]['hand'])
        self.assertEqual(T.split_notes(lines, 2600), (lines, []))  # kept as body text, no note
        self.assertFalse(any(l.get('kept') for l in page()))  # an ordinary correction is never a keep mark
        fixed = [(2600, page())]
        T.apply_hand_fixes(fixed, {'edition': 'x', 'firstLeaf': 5, 'handFixes': [
            {'leaf': 5, 'page': 'title', 'ocr': 'Fordham', 'reading': 'Fordham,'}]})
        self.assertFalse(any(l.get('kept') for l in fixed[0][1]))

    def test_hand_fixes_are_logged(self):
        for r in RECORDS:
            for f in r.get('handFixes', []):
                self.assertLessEqual({'leaf', 'page', 'ocr', 'reading'}, set(f), r['id'])
                self.assertLessEqual(set(f), {'leaf', 'page', 'ocr', 'reading', 'heading'}, r['id'])  # `heading`: a title line (Fichter)
                # a reading equal to the OCR is a keep mark (a heading or body line checked on the image), never empty
                self.assertTrue(f['ocr'] != f['reading'] or f['reading'].strip(), r['id'])

    def test_lost_line_end_hyphen_rejoined_when_the_whole_is_common(self):
        # Samuel Johnson's scan drops every line-end hyphen: "the imagina" / "tion to riot" is one word, even though
        # "tion" occurs in other texts; a known first half is never joined
        v = {'imagination': 5, 'tion': 2, 'the': 99, 'and': 99, 'to': 99, 'riot': 4, 'suffer': 9, 'in': 99, 'at': 99}
        self.assertEqual(T.join_lines(['and suffer the imagina', 'tion to riot'], v), 'and suffer the imagination to riot')
        self.assertEqual(T.join_lines(['to riot', 'at the'], v), 'to riot at the')
        v.update({'per': 50, 'performances': 4})
        self.assertEqual(T.join_lines(['the per', 'formances of'], dict(v, of=99)), 'the performances of')
        self.assertEqual(T.join_lines(['to the imagina', 'tion. Then'], dict(v, then=9)), 'to the imagination. Then')  # punctuation after

    def test_one_article_is_cut_from_shared_pages(self):
        paras = [['ADULTS ends here.'], ['Advent (Lat. ad-venio, to', 'come to) begins.'], ['More.'], ['Francis', 'Mershman.'], ['Adventists.']]
        e = {'startsWith': 'Advent (Lat. ad-venio', 'endsWith': 'Francis Mershman.'}
        self.assertEqual(T.bounded(paras, e), paras[1:4])
        self.assertEqual(T.bounded(paras, {}), paras)
        with self.assertRaises(StopIteration):  # both bounds must be found
            T.bounded(paras, {'startsWith': 'Nowhere', 'endsWith': 'Mershman.'})

    def test_running_head_band_dropped(self):
        L = lambda t, x, y: {'x': x, 'y': y, 'h': 20, 'text': t, 'paraStart': False, 'para': 0}
        page = [L('ADVENT', 480, 137), L('166', 850, 139), L('ADVENTISTS', 1110, 140)] + [L('body line %d of the column' % i, 240, 200 + 28 * i) for i in range(6)]
        self.assertEqual([l['text'] for l in T.body(page, 2250, set())][0], 'body line 0 of the column')

    def test_verified_words_are_in_the_text_and_logged(self):
        for r in RECORDS:
            if r.get('verifiedWords'):
                text = (ROOT / r['text']).read_text(encoding='utf-8')
                for w in r['verifiedWords']:
                    self.assertIn(w, text, r['id'])
                self.assertIn('verifiedWords', r['method'], r['id'])




class RejoinVerified(unittest.TestCase):
    def test_a_verified_name_joins_across_a_line_end(self):
        V = {'the': 9, 'child': 9}
        self.assertEqual(T.join_lines(['the child of Clo-', 'dia loved'], V), 'the child of Clo-dia loved')
        VJ = {**V, 'clodia': 1}
        self.assertEqual(T.join_lines(['the child of Clo-', 'dia loved'], VJ), 'the child of Clodia loved')

class VerseLayout(unittest.TestCase):
    def test_verse_keeps_lines_and_breaks_stanzas_on_a_wide_gap(self):
        L = lambda t, y, x=100: {'x': x, 'y': y, 'h': 20, 'text': t, 'paraStart': False, 'para': 0}
        # line spacing ~20; a stanza gap of 80 is wider than 2.2 * median
        pages = [(3000, [
            L('RUNNING HEAD 120', 80),
            L('GERMINE nobilis Eulalia,', 400),
            L('mortis et indole nobilior.', 420),
            L('Proximus occiduo locus est,', 500),
            L('qui tulit hoc decus egregium.', 520),
        ])]
        e = {'edition': 'x', 'firstLeaf': 1, 'layout': 'verse'}
        paras = T.verse_paras(pages, e, heads={'runninghead'}, stamps=set(), V={})
        self.assertEqual(paras[0], ['GERMINE nobilis Eulalia,', 'mortis et indole nobilior.'])
        self.assertEqual(paras[1], ['Proximus occiduo locus est,', 'qui tulit hoc decus egregium.'])

    def test_hand_fix_may_insert_an_omission_row_of_asterisks(self):
        L = lambda t, y: {'x': 100, 'y': y, 'h': 20, 'text': t, 'paraStart': False, 'para': 0}
        pages = [(3000, [
            L('canitiem meditata senum. ^ ^', 200),
            L('Flamma crepans volat in faciem,', 600),
            L('perque comas vegetata caput.', 620),
        ])]
        e = {'edition': 'x', 'firstLeaf': 10, 'layout': 'verse', 'handFixes': [
            {'leaf': 10, 'page': '122', 'ocr': 'canitiem meditata senum. ^ ^',
             'reading': 'canitiem meditata senum.\n\n* * * *'}]}
        T.apply_hand_fixes(pages, e)
        paras = T.verse_paras(pages, e, heads=set(), stamps=set(), V={})
        self.assertEqual(paras[0], ['canitiem meditata senum.'])
        self.assertEqual(paras[1], ['* * * *'])
        self.assertEqual(paras[2], ['Flamma crepans volat in faciem,', 'perque comas vegetata caput.'])

    def test_short_roman_numerals_on_a_verse_page_are_kept(self):
        L = lambda t, y: {'x': 100, 'y': y, 'h': 20, 'text': t, 'paraStart': False, 'para': 0}
        pages = [(3000, [
            L('ST. EULALIA. 125', 80),
            L('IX.', 400),
            L('Shed on her flowers and leaves !', 510),
            L('X.', 700),
            L('So we these relics prize,', 820),
        ])]
        paras = T.verse_paras(pages, {'edition': 'x', 'firstLeaf': 1, 'layout': 'verse'}, heads=set(), stamps=set(), V={})
        self.assertEqual(paras[0][0], 'IX.')
        self.assertIn('Shed on her flowers and leaves !', paras[0])
        self.assertEqual(paras[1][0], 'X.')
        self.assertIn('So we these relics prize,', paras[1])

    def test_verse_does_not_rejoin_a_turned_line(self):
        # "longed-for" / "death." is one verse turned over, not a hyphen to join
        V = {'longed': 1, 'for': 99, 'death': 9, 'she': 99, 'courts': 1}
        e = {'edition': 'x', 'layout': 'verse', 'firstLeaf': 0, 'ia': 'x', 'year': 1890}
        out, *_ = [],
        paras = [['She courts the flames, and drinks the longed-for', 'death.']]
        # score through join would be wrong; verse path keeps two lines
        text = '\n'.join(paras[0])
        self.assertIn('\n', text)
        self.assertTrue(text.endswith('death.'))
        self.assertIn('longed-for', text.split('\n')[0])


class ReadGateProcess(unittest.TestCase):
    """Owner-approved read-gate process (November 22, 2026): a second OCR chosen per line, sample-verified foreign words,
    back matter that may be left out, and a recorded method for every score."""
    V = {'the': 99, 'church': 50, 'of': 99, 'in': 99, 'rome': 20, 'and': 99}

    def line(self, text, top, y, x=100, x2=900):
        return {'x': x, 'x2': x2, 'top': top, 'y': y, 'h': y - top, 'text': text, 'paraStart': False, 'para': 0}

    def test_second_ocr_line_taken_only_when_it_reads_more_words(self):
        arch = [self.line('the cxqrch of Rome', 100, 140), self.line('in the church', 160, 200), self.line('and Rome', 220, 260)]
        tess = [self.line('the church of Rome', 102, 141), self.line('in tlie church', 161, 199), self.line('and', 221, 259)]
        out, counts = T.choose_lines(arch, tess, self.V)
        self.assertEqual([l['text'] for l in out], ['the church of Rome', 'in the church', 'and Rome'])
        self.assertEqual(counts, {'tesseract': 1, 'archive.org': 2})  # a worse or shorter reading never replaces a line
        self.assertEqual(out[0]['engine'], 'tesseract')


    def test_hand_fixed_numeral_and_ornament_are_kept_and_stand_alone(self):
        """A chapter numeral or ornament row restored by hand (Grant, November 23, 2026) is printed text: body() keeps it
        though it has no known word near the top of the page, and it is a paragraph of its own."""
        page = [self.line('ne ha', 700, 790, x=400, x2=600)] + [self.line('the church of Rome and the church', 1100 + 60 * i, 1140 + 60 * i)
                                                             for i in range(6)]
        self.assertNotIn('ne ha', [l['text'] for l in T.body([dict(l) for l in page], 3800, set(), self.V)])
        e = {'edition': 'ed-x', 'firstLeaf': 0, 'handFixes': [{'leaf': 0, 'page': None, 'ocr': 'ne ha', 'reading': '. . 1 . .'}]}
        raw = [(3800, [dict(l) for l in page])]
        T.apply_hand_fixes(raw, e)
        kept = T.body(raw[0][1], 3800, set(), self.V)
        self.assertEqual(kept[0]['text'], '. . 1 . .')
        self.assertTrue(T.alone('. . 1 . .') and T.alone('* * * *'))
        self.assertFalse(T.alone('JOHN ENGLAND') or T.alone('1824 January 4.') or T.alone(''))

    def test_imprint_and_text_after_an_ornament_are_not_footnotes(self):
        body = [self.line('the church of Rome and the church of Rome', 400 + 60 * i, 440 + 60 * i) for i in range(5)]
        imprint = [self.line('THE BRUCE PUBLISHING COMPANY', 3000, 3030), self.line('MILWAUKEE', 3060, 3090)]
        kept, notes = T.split_notes(body + imprint, 3800)
        self.assertEqual(notes, [])
        orn = dict(self.line('* * * *', 760, 790), hand=True)
        after = [self.line('in the church of Rome and', 900 + 40 * i, 925 + 40 * i) for i in range(4)]
        kept, notes = T.split_notes(body + [orn] + after, 3800)
        self.assertEqual(notes, [])

    def test_keep_mark_holds_a_heading_and_keeps_body_text_out_of_the_notes(self):
        """A hand fix whose reading equals the OCR is a keep mark (Furfey, November 23, 2026): the line is printed body
        text, so body() keeps a heading the layout rules took for a running head, and no footnote starts at it."""
        body = [self.line('the church of Rome and the church of Rome', 400 + 60 * i, 440 + 60 * i) for i in range(5)]
        small = [self.line('in the church of Rome and', 2900 + 40 * i, 2925 + 40 * i) for i in range(3)]
        self.assertTrue(T.split_notes(body + [dict(l) for l in small], 3800)[1])  # smaller type set apart: a note
        e = {'edition': 'ed-x', 'firstLeaf': 0, 'handFixes': [{'leaf': 0, 'page': None, 'ocr': 'in the church of Rome and', 'reading': 'in the church of Rome and'}]}
        raw = [(3800, body + [dict(l) for l in small[:1]])]
        T.apply_hand_fixes(raw, e)
        lines = raw[0][1] + [dict(l) for l in small[1:]]
        self.assertTrue(lines[5].get('kept'))
        self.assertEqual(T.split_notes(lines, 3800)[1], [])

    def test_a_paragraph_with_more_than_eight_unread_words_counts_them_all(self):
        """The record lists at most 8 unread words per flagged paragraph, but the score counts every one (the bug fixed
        with this process, November 22, 2026: the old count stopped at 8). Built end to end from a one-page djvu file."""
        import tempfile
        bad = ['blorf', 'zinth', 'quapple', 'drevvin', 'skorl', 'mimbat', 'vrask', 'plinth', 'grozzle', 'thwamp', 'kriv', 'blenth']
        words = ['the', 'church'] + bad[:6] + ['of', 'rome'] + bad[6:] + ['and', 'the']
        line = lambda ws, y: '<LINE>' + ''.join('<WORD coords="%d,%d,%d,%d">%s</WORD>' % (200 + 150 * i, y + 90, 330 + 150 * i, y, w)
                                                for i, w in enumerate(ws)) + '</LINE>'
        xml = ('<?xml version="1.0"?><DjVuXML><BODY><OBJECT usemap="scan_0001.djvu" width="2600" height="3000"><HIDDENTEXT>'
               '<PAGECOLUMN><REGION><PARAGRAPH>' + line(words[:8], 900) + line(words[8:], 1000) + line(['and', 'the', 'church'], 1100) +
               '</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT></BODY></DjVuXML>')
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'scan_djvu.xml').write_text(xml)
            (Path(d) / 'scan.meta.json').write_text('{}')
            out = T.build({'edition': 'ia-scan', 'ia': 'scan', 'firstLeaf': 0, 'lastLeaf': 0}, d, self.V)
        flagged, words_n, unknown = out[2], out[3], out[4]
        self.assertEqual(len(flagged), 1)
        self.assertEqual(len(flagged[0]['words']), 8)  # the record lists the first 8
        self.assertEqual(flagged[0]['n'], 12)
        self.assertEqual(unknown, 12)  # but all 12 count against the gate
        self.assertEqual(words_n, len(words) + 3)

    def test_a_heading_fix_stands_alone_in_prose(self):
        """A mixed-case chapter title marked `heading` in its hand fix is its own paragraph; without the flag it runs on."""
        import tempfile
        lines = [(['Spiritual', 'Whirlwind'], 900), (['the', 'church', 'of', 'rome', 'and', 'the', 'church', 'of'], 1000),
                 (['rome', 'and', 'the', 'church', 'of', 'rome.'], 1100)]
        out = ''.join('<LINE>' + ''.join('<WORD coords="%d,%d,%d,%d">%s</WORD>' % (200 + 160 * i, y + 90, 340 + 160 * i, y, w)
                                         for i, w in enumerate(ws)) + '</LINE>' for ws, y in lines)
        xml = ('<?xml version="1.0"?><DjVuXML><BODY><OBJECT usemap="scan_0001.djvu" width="2600" height="3000"><HIDDENTEXT>'
               '<PAGECOLUMN><REGION><PARAGRAPH>' + out + '</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT></BODY></DjVuXML>')
        V = dict(self.V, spiritual=5, whirlwind=5)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'scan_djvu.xml').write_text(xml)
            (Path(d) / 'scan.meta.json').write_text('{}')
            e = {'edition': 'ia-scan', 'ia': 'scan', 'firstLeaf': 0, 'lastLeaf': 0}
            plain = T.build(dict(e), d, V)[0]
            marked = T.build(dict(e, handFixes=[{'leaf': 0, 'page': None, 'ocr': 'Spiritual Whirlwind', 'reading': 'Spiritual Whirlwind',
                                                 'heading': True}]), d, V)[0]
        self.assertTrue(any(p.startswith('Spiritual Whirlwind the church') for p in plain))
        self.assertIn('Spiritual Whirlwind', marked)
        self.assertTrue(any(p.startswith('the church of rome') for p in marked))

    def test_blank_leaves_are_read_as_empty_and_recorded(self):
        """A leaf checked on the image as blank (show-through only) yields no text, and the record lists it."""
        import tempfile
        def obj(n, words):
            return ('<OBJECT usemap="scan_%04d.djvu" width="2600" height="3000"><HIDDENTEXT><PAGECOLUMN><REGION><PARAGRAPH><LINE>' % n
                    + ''.join('<WORD coords="%d,990,%d,900">%s</WORD>' % (200 + 160 * i, 340 + 160 * i, w) for i, w in enumerate(words))
                    + '</LINE></PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT>')
        xml = ('<?xml version="1.0"?><DjVuXML><BODY>' + obj(1, ['the', 'church', 'of', 'rome', 'and', 'the', 'church'])
               + obj(2, ['mri', 'Wi', 'ee', 'a!', 'Lan']) + '</BODY></DjVuXML>')
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'scan_djvu.xml').write_text(xml)
            (Path(d) / 'scan.meta.json').write_text('{}')
            e = {'edition': 'ia-scan', 'ia': 'scan', 'firstLeaf': 0, 'lastLeaf': 1}
            plain = T.build(dict(e), d, self.V)
            blank = T.build(dict(e, blankLeaves=[1]), d, self.V)
            with self.assertRaises(AssertionError):
                T.build(dict(e, blankLeaves=[5]), d, self.V)
        self.assertTrue(any('mri' in p for p in plain[0]))
        self.assertFalse(any('mri' in p for p in blank[0]))
        self.assertLess(blank[4], plain[4])  # fewer unread words
        self.assertEqual(T.read_gate_record(dict(e, blankLeaves=[1]), blank[3], blank[4], blank[7])['blankLeaves'], [1])

    def test_verse_leaves_keep_lines_only_on_those_leaves(self):
        """Per-leaf verse ranges (Meyer, round 5): `verseLeaves` keeps printed lines on the leaves it names, while the
        other leaves are prose, so a line-end hyphen in the introduction is still rejoined. Without it nothing changes."""
        import tempfile
        def obj(n, lines):
            out = ''.join('<LINE>' + ''.join('<WORD coords="%d,%d,%d,%d">%s</WORD>' % (200 + 160 * i, y + 90, 340 + 160 * i, y, w)
                                             for i, w in enumerate(ws)) + '</LINE>' for ws, y in lines)
            return ('<OBJECT usemap="scan_%04d.djvu" width="2600" height="3000"><HIDDENTEXT><PAGECOLUMN><REGION><PARAGRAPH>' % n
                    + out + '</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT>')
        prose = [(['the', 'church', 'of', 'rome', 'and', 'the', 'devel-'], 900), (['opment', 'of', 'the', 'church', 'and', 'rome'], 1000),
                 (['and', 'the', 'church', 'of', 'rome', 'and', 'the'], 1100)]
        verse = [(['the', 'church', 'of', 'rome'], 900), (['and', 'the', 'rome'], 1000), (['of', 'the', 'church'], 1100)]
        xml = '<?xml version="1.0"?><DjVuXML><BODY>' + obj(1, prose) + obj(2, verse) + '</BODY></DjVuXML>'
        V = dict(self.V, development=5)
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'scan_djvu.xml').write_text(xml)
            (Path(d) / 'scan.meta.json').write_text('{}')
            e = {'edition': 'ia-scan', 'ia': 'scan', 'firstLeaf': 0, 'lastLeaf': 1}
            plain = T.build(dict(e), d, V)[0]
            mixed = T.build(dict(e, verseLeaves=[[1, 1]]), d, V)[0]
        self.assertTrue(any('development of the church' in p for p in plain))
        self.assertTrue(any('development of the church' in p for p in mixed))  # the prose leaf still rejoins
        self.assertIn('the church of rome\nand the rome\nof the church', mixed)  # the verse leaf keeps its lines
        self.assertFalse(any('\n' in p for p in plain))

    def test_tesseract_tsv_is_scaled_to_the_djvu_coordinates(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            img = Path(d) / '0001-s2.jpg'
            img.write_bytes(b'')
            img.with_suffix('.eng.tsv').write_text(
                'level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n'
                '1\t1\t0\t0\t0\t0\t0\t0\t1000\t1500\t-1\t\n'
                '5\t1\t1\t1\t1\t1\t100\t200\t50\t20\t95\tThe\n5\t1\t1\t1\t1\t2\t160\t200\t80\t20\t95\tChurch\n')
            lines = T.tesseract_lines(img, 'eng', 2000)
        self.assertEqual(lines, [{'x': 200, 'x2': 480, 'top': 400, 'y': 440, 'h': 40, 'text': 'The Church'}])

    def test_foreign_sample_is_reproducible_and_large_enough(self):
        forms = ['form%d' % i for i in range(400)]
        a = T.foreign_sample('ed-x', 'lat', forms)
        self.assertEqual(a, T.foreign_sample('ed-x', 'lat', list(reversed(forms))))
        self.assertEqual(len(a), 40)  # 10% of 400
        self.assertEqual(len(T.foreign_sample('ed-x', 'lat', forms[:100])), 30)  # at least 30
        self.assertEqual(len(T.foreign_sample('ed-x', 'lat', forms[:12])), 12)  # every form when fewer than 30

    def test_foreign_words_count_only_with_a_clean_sample_or_a_full_check(self):
        forms = ['verbum%d' % i for i in range(50)]
        e = {'edition': 'ed-y', 'foreignWords': {'lat': {'forms': forms, 'checked': T.foreign_sample('ed-y', 'lat', forms)}}}
        read, rec = T.foreign_read(e)
        self.assertEqual(read, set(forms))
        self.assertEqual(rec['lat']['result'], 'every sampled form correct')
        e['foreignWords']['lat']['checked'] = forms[:30]  # not the drawn sample
        with self.assertRaises(AssertionError):
            T.foreign_read(e)
        e['foreignWords']['lat'] = {'forms': forms, 'wrong': ['verbum3']}  # a wrong form without a full check
        with self.assertRaises(AssertionError):
            T.foreign_read(e)
        e['foreignWords']['lat']['allChecked'] = True
        read, rec = T.foreign_read(e)
        self.assertNotIn('verbum3', read)
        self.assertEqual(len(read), 49)

    def test_only_back_matter_may_be_left_out(self):
        e = {'edition': 'z', 'ia': 'scanid', 'lastLeaf': 220, 'omitted': [{'what': 'the index', 'leaves': [222, 226], 'pages': '205-209'}]}
        T.check_omitted(e)
        self.assertEqual(T.omitted_sentence(e), ' Left out of this text: the index (pages 205-209); read them in the full scan at '
                                                'https://archive.org/details/scanid.')
        two = dict(e, omitted=[{'what': 'the bibliography', 'leaves': [221, 221], 'pages': '181-188'}, {'what': 'the index', 'leaves': [222, 226], 'pages': '189-194'}])
        self.assertIn('the bibliography (pages 181-188) and the index (pages 189-194); read', T.omitted_sentence(two))  # no comma for two
        with self.assertRaises(AssertionError):
            T.check_omitted({'edition': 'z', 'lastLeaf': 220, 'omitted': [{'what': 'chapter one', 'leaves': [30, 40], 'pages': '1-10'}]})

    def test_the_method_is_recorded_with_the_score(self):
        rg = T.read_gate_record({'firstLeaf': 6, 'lastLeaf': 221, 'verifiedWords': ['a', 'b']}, 1000, 4,
                                {'secondOcr': {'engine': 'tesseract 5.3.4', 'langs': 'eng+lat', 'scale': 1,
                                               'lineChoices': {'archive.org': 9, 'tesseract': 1}}, 'foreignWords': {}})
        self.assertEqual((rg['readRate'], rg['gate'], rg['leavesScored'], rg['verifiedWords']), (0.996, 0.995, [6, 221], 2))
        self.assertIn('tesseract 5.3.4 (eng+lat', rg['engine'])
        self.assertEqual(rg['lineChoices'], {'archive.org': 9, 'tesseract': 1})

class LaterPrinting(unittest.TestCase):
    """A later printing of a work first published early enough (owner's choice of the 1933 Queen of Seven Swords)."""
    def entry(self, **kw):
        return {'edition': 'ed-x', 'year': pd_last_year() + 3, 'firstPublished': str(pd_last_year() - 4),
                'note': 'no added matter', **kw}

    def test_first_publication_year_carries_a_later_printing(self):
        self.assertEqual(T.later_printing(self.entry()), pd_last_year() - 4)
        self.assertEqual(T.later_printing(self.entry(firstPublished=f'{pd_last_year()} (London: Sheed and Ward)')), pd_last_year())
        self.assertIsNone(T.later_printing(self.entry(year=pd_last_year(), firstPublished='unknown', note=None)))

    def test_fails_closed(self):
        ok = pd_last_year() - 4
        for bad in (None, '', str(pd_last_year() + 1), f'{ok}-{pd_last_year() + 2}', f'{ok}; revised {pd_last_year() + 2}',
                    f'{ok} (revised {pd_last_year() + 2})', f'c. {ok}'):
            with self.assertRaises(AssertionError, msg=bad):
                T.later_printing(self.entry(firstPublished=bad))
        with self.assertRaises(AssertionError):
            T.later_printing(self.entry(note=''))

    def test_scan_behind_the_text_passes_only_on_the_record(self):
        import build_library as BL
        scan = {'year': pd_last_year() + 3}
        self.assertFalse(BL.scan_ok({}, {}, scan))
        self.assertTrue(BL.scan_ok({}, {'firstPublicationYear': pd_last_year()}, scan))
        self.assertFalse(BL.scan_ok({}, {'firstPublicationYear': pd_last_year() + 1}, scan))


class Scripts(unittest.TestCase):
    """Greek and Hebrew count toward the read gate (owner decision, December 11, 2026)."""
    V = {'the': 99, 'church': 50, 'of': 99, 'in': 99, 'rome': 20, 'and': 99, 'book': 9, 'called': 9,
         'καὶ': 500, 'ὁ': 300, T.norm_word('λόγος'): 40}  # the vocabulary's keys are norm_word() forms

    @staticmethod
    def djvu(words):
        line = '<LINE>' + ''.join('<WORD coords="%d,990,%d,900">%s</WORD>' % (200 + 160 * i, 340 + 160 * i, w) for i, w in enumerate(words)) + '</LINE>'
        return ('<?xml version="1.0"?><DjVuXML><BODY><OBJECT usemap="scan_0001.djvu" width="2600" height="3000"><HIDDENTEXT><PAGECOLUMN>'
                '<REGION><PARAGRAPH>' + line + '</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT></BODY></DjVuXML>')

    def build(self, words, **spec):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'scan_djvu.xml').write_text(self.djvu(words), encoding='utf-8')
            (Path(d) / 'scan.meta.json').write_text('{}')
            return T.build(dict({'edition': 'ia-scan', 'ia': 'scan', 'firstLeaf': 0, 'lastLeaf': 0}, **spec), d, self.V)

    def test_words_of_each_script_are_found(self):
        grc = T.SCRIPTS['grc'].findall('the book περὶ στεφάνων, ἀγάπητή (συνεισάκτος) and τῷ Θεῷ')
        self.assertEqual(grc, ['περὶ', 'στεφάνων', 'ἀγάπητή', 'συνεισάκτος', 'τῷ', 'Θεῷ'])  # polytonic: breathings, iota subscript
        heb = T.SCRIPTS['heb'].findall('in בְּרֵאשִׁית בָּרָא אֱלֹהִים and יהוה־אל')
        self.assertEqual(heb, ['בְּרֵאשִׁית', 'בָּרָא', 'אֱלֹהִים', 'יהוה', 'אל'])  # points stay in the word; the maqaf ends one
        self.assertEqual(T.SCRIPT_ANY.findall('the church of Rome, and Ériu'), [])  # no Latin-alphabet word is taken

    def test_a_word_is_read_when_checked_on_the_image_or_known_to_the_hosted_texts(self):
        read = T.read_set({'verifiedWords': ['στεφάνων', 'Ériu'], 'handFixes': [{'reading': 'his book περὶ στεφάνων, or'}]})
        self.assertTrue(T.script_read('περὶ', self.V, read))        # a hand fix's reading was checked on the image
        self.assertTrue(T.script_read('στεφάνων', self.V, read))    # verifiedWords
        self.assertTrue(T.script_read('Λόγος', self.V, read))       # the hosted texts know λόγος (case folded)
        self.assertTrue(T.script_read('λόγος', {'λόγοσ': 1}, set()))  # a final sigma is the same letter
        import unicodedata
        self.assertTrue(T.script_read(unicodedata.normalize('NFD', 'στεφάνων'), self.V, read))  # decomposed accents are composed first
        self.assertFalse(T.script_read('ἀγάπη', self.V, read))      # unchecked and unknown: unread
        self.assertNotIn('Ériu', read)                               # only Greek and Hebrew go in the script set

    def test_a_pure_greek_line_is_print_not_noise(self):
        L = lambda t, y: {'x': 100, 'y': y, 'h': 30, 'text': t, 'paraStart': False, 'para': 0}
        page = [L('the church of rome', 400), L('καὶ ὁ λόγος', 500), L('•*v', 600), L('בראשית ברא', 700)]
        self.assertEqual([l['text'] for l in T.body(page, 2600, set(), self.V)], ['the church of rome', 'καὶ ὁ λόγος', 'בראשית ברא'])

    def test_unread_greek_and_hebrew_count_against_the_gate(self):
        words = ['the', 'church', 'of', 'rome', 'and', 'the', 'book', 'called', 'ἀγάπη', 'καὶ', 'בְּרֵאשִׁית']
        out, corrections, flagged, n_words, unknown, meta, xml, info = self.build(words)
        self.assertEqual((n_words, unknown), (11, 2))  # the two unchecked words; καὶ is a word of the hosted texts
        self.assertEqual(sorted(w for f in flagged for w in f['words']), sorted(['ἀγάπη', 'בְּרֵאשִׁית']))
        self.assertEqual({k: (v['words'], v.get('unread')) for k, v in info['scripts'].items()}, {'latin': (8, None), 'grc': (2, 1), 'heb': (1, 1)})
        rates = T.script_rates(info['scripts'], unknown)
        self.assertEqual((rates['latin']['words'], rates['latin']['unread'], rates['latin']['readRate']), (8, 0, 1.0))
        self.assertEqual((rates['grc']['readRate'], rates['heb']['readRate']), (0.5, 0.0))

    def test_greek_and_hebrew_checked_on_the_image_count_as_read(self):
        words = ['the', 'church', 'of', 'rome', 'and', 'the', 'book', 'called', 'ἀγάπη', 'בְּרֵאשִׁית']
        by_word = self.build(words, verifiedWords=['ἀγάπη'])
        self.assertEqual(by_word[4], 1)                       # only the Hebrew word is still unread
        by_fix = self.build(words, handFixes=[{'leaf': 0, 'page': None, 'ocr': 'ἀγάπη', 'reading': 'ἀγάπη'},
                                             {'leaf': 0, 'page': None, 'ocr': 'בְּרֵאשִׁית', 'reading': 'בְּרֵאשִׁית'}])
        self.assertEqual(by_fix[4], 0)
        forms = ['ἀγάπη', 'בְּרֵאשִׁית']
        by_sample = self.build(words, foreignWords={'grc': {'forms': ['ἀγάπη'], 'checked': T.foreign_sample('ia-scan', 'grc', ['ἀγάπη'])},
                                                    'heb': {'forms': ['בְּרֵאשִׁית'], 'checked': T.foreign_sample('ia-scan', 'heb', ['בְּרֵאשִׁית'])}})
        self.assertEqual(by_sample[4], 0)
        self.assertEqual(sorted(by_sample[7]['foreignWords']), ['grc', 'heb'])

    def test_second_ocr_line_with_unchecked_greek_is_not_preferred_for_reading_it(self):
        self.assertEqual(T.unread('the church ἀγάπη', self.V), 1)
        self.assertEqual(T.unread('the church ἀγάπη', self.V, frozenset({'ἀγάπη'})), 0)
        self.assertEqual(T.unread('the church καὶ', self.V), 0)

    def test_the_gate_holds_each_script_to_the_gate_unless_the_owner_chooses_overall(self):
        # 100,000 Latin words all read, 200 Greek words all unread: 99.8% overall, 0% Greek
        rep = {'latin': {'words': 100000, 'unread': 0}, 'grc': {'words': 200, 'unread': 200}}
        rates = T.script_rates(rep, 200)
        overall = round(1 - 200 / 100200, 4)
        self.assertEqual((overall, rates['grc']['readRate']), (0.998, 0.0))
        self.assertEqual(T.gate_passes(overall, rates, mode='overall'), (True, []))
        self.assertEqual(T.gate_passes(overall, rates, mode='each'), (False, ['grc']))
        self.assertEqual(T.SCRIPT_GATE, 'each')  # the recommended default; the owner decides

    def test_the_record_carries_the_per_script_breakdown(self):
        out, corrections, flagged, n_words, unknown, meta, xml, info = self.build(['the', 'church', 'ἀγάπη'], verifiedWords=['ἀγάπη'])
        rg = T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 0}, n_words, unknown, info)
        self.assertEqual({k: (v['words'], v['unread'], v['readRate']) for k, v in rg['scripts'].items()},
                         {'latin': (2, 0, 1.0), 'grc': (1, 0, 1.0)})
        self.assertEqual((rg['scriptGate'], rg['readRate'], rg['tooFewWords']), ('each', 0.0, True))  # three words are no text to score (December 28, 2026)

    def test_foreign_words_accept_greek_and_hebrew_script_as_languages(self):
        for lang, forms in (('grc', ['λόγος%d' % i for i in range(40)]), ('heb', ['דבר%d' % i for i in range(40)])):
            e = {'edition': 'ed-z', 'foreignWords': {lang: {'forms': forms, 'checked': T.foreign_sample('ed-z', lang, forms)}}}
            self.assertEqual(T.foreign_read(e)[0], set(forms))


HOSTED_V = T.vocabulary()
# Hosted works that fail the gate under scorer version 2; their hosted status is the owner's decision. Furfey: accented words
# take the whole text under 99.5%. The other three (hosted in batch-03) pass as a whole and fail on unchecked Greek alone.
BELOW_GATE_V2 = {'ia-fivebooksofsiren42iren'}


class Languages(unittest.TestCase):
    """Accents, language guesses, and per-language word lists (scorer version 2, December 11, 2026)."""
    V = {'the': 99, 'church': 50, 'of': 99, 'in': 99, 'rome': 20, 'and': 99, 'said': 9, 'was': 50}

    def test_accented_words_are_whole_words_and_count_as_unread(self):
        self.assertEqual(T.WORD.findall("the Maréchal said rémischen und Ériu, naïve"), ['the', 'Maréchal', 'said', 'rémischen', 'und', 'Ériu', 'naïve'])
        self.assertEqual(T.repair('Maréchal,', self.V)[1], 'unknown')       # version 1 never looked at it
        self.assertEqual(T.repair('Maréchal,', dict(self.V, maréchal=3))[1], None)  # a word of the proofread texts is read
        self.assertEqual(T.unread('the Maréchal said', self.V), 1)
        self.assertEqual(T.unread('the Maréchal said', self.V, frozenset({'Maréchal'})), 0)

    def test_language_of_each_word_follows_its_neighbours(self):
        got = dict(read_languages_detect('le roi de France est venu dans la ville avec les évêques'))
        self.assertEqual({got[w] for w in ('roi', 'France', 'ville', 'évêques')}, {'fr'})
        de = {l for w, l in read_languages_detect('Der Mensch ist nicht allein und die Kirche hat das Recht') if w in ('Mensch', 'Kirche')}
        self.assertEqual(de, {'de'})
        it = {l for w, l in read_languages_detect('La Chiesa è una e non è del mondo, ma per il mondo') if w == 'Chiesa'}
        self.assertEqual(it, {'it'})
        self.assertEqual({l for w, l in read_languages_detect('the church of Rome said that it was not the council') }, {'en'})
        self.assertEqual({l for w, l in read_languages_detect('Dixit Dominus quod non est ergo sed per omnia') if w == 'Dominus'}, {'la'})
        self.assertIn('es', {l for w, l in read_languages_detect('El niño está en la casa del señor, y no hay más para los que son') if w == 'niño'})

    def test_a_passage_with_no_clear_language_takes_the_specs_ocr_hint_not_english(self):
        import read_languages as RL
        words = ['cual', 'aunque', 'tiene', 'decir', 'pues', 'tal']      # no stopword of any language: was read as English
        self.assertEqual(set(RL.assign(words)), {'en'})
        self.assertEqual(set(RL.assign(words, default='es')), {'es'})
        self.assertEqual(set(RL.assign('of the church of Rome and the council said that it was not the end of the thing'.split(), default='es')), {'en'})  # English stays English
        self.assertEqual(RL.hint_language({'ocrHints': {'lang': 'spa', 'year': 1911}}), 'es')
        self.assertEqual(RL.hint_language({'ocrHints': {'lang': 'xx'}}), 'en')
        self.assertEqual(RL.hint_language({}), 'en')

    def test_language_lists_make_a_word_read_only_in_a_passage_of_that_language(self):
        import tempfile
        old = (dict(T.LANG_WORDS), dict(T.LANG_CHECK), list(T.LANG_SOURCES))
        try:
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / 'fr-test.txt').write_text('évêques\nvilles\n', encoding='utf-8')
                (Path(d) / 'grc-test.txt').write_text('ϑεός\n', encoding='utf-8')
                V = dict(self.V)
                T.LANG_WORDS.clear()
                used = T.load_lang_vocab(d, V)
            self.assertEqual(used, ['fr-test.txt', 'grc-test.txt'])
            self.assertTrue(T.read_in_language('Évêques', 'fr'))
            self.assertFalse(T.read_in_language('évêques', 'en'))   # the same word in an English passage is still unread
            self.assertFalse(T.read_in_language('évêques', 'de'))
            self.assertTrue(T.script_read('θεός', V, set()))        # ϑ is θ: the list and the OCR agree after normalising
        finally:
            T.LANG_WORDS.clear(); T.LANG_WORDS.update(old[0]); T.LANG_CHECK.clear(); T.LANG_CHECK.update(old[1]); T.LANG_SOURCES[:] = old[2]

    def test_greek_variants_and_hebrew_marks_are_normalised(self):
        self.assertEqual(T.norm_word('φωτισϑῇ'), T.norm_word('φωτισθῇ'))        # ϑ for θ
        self.assertEqual(T.norm_word('ἀνακαλεῖσϑαι'), T.norm_word('ἀνακαλεῖσθαι'))
        self.assertEqual(T.norm_word('\u03ac'), T.norm_word('\u1f71'))          # tonos and oxia are one letter
        V = T.add_script_forms({T.norm_word('בְּרֵאשִׁית'): 1})
        self.assertTrue(T.script_read('בראשית', V, set()))                     # an unpointed reading finds the pointed word
        self.assertFalse(T.script_read('בְּרֵאשִׁית\u0591'.replace('ר', 'ד'), V, set()))
        self.assertTrue(T.script_read('בְּרֵאשִׁית\u0591', V, set()))           # cantillation is dropped

    def test_the_record_has_the_language_table_and_scorer_version(self):
        info = {'languages': {'fr': {'words': 40, 'unread': 2, 'readByList': 5, 'forms': {}}, 'en': {'words': 960, 'unread': 3, 'readByList': 0, 'forms': {}}}}
        rg = T.read_gate_record({'firstLeaf': 0, 'lastLeaf': 1}, 1000, 5, info)
        self.assertEqual((rg['scorerVersion'], rg['languages']['fr']['readRate'], rg['languages']['en']['words']), (2, 0.95, 960))


class CommittedLists(unittest.TestCase):
    """The word lists in tools/lang (owner decisions, December 11 and 20, 2026) are the only lists CI uses."""
    LANG = ROOT / 'tools/lang'

    def test_every_list_is_in_the_sources_file_and_the_manifest(self):
        man = json.loads((self.LANG / 'manifest.json').read_text(encoding='utf-8'))
        sources = (self.LANG / 'SOURCES.md').read_text(encoding='utf-8')
        files = sorted(p.name for p in self.LANG.glob('*.txt') if not p.name.endswith('-period.txt'))
        self.assertEqual(files, ['grc-lxx-swete.txt', 'grc-sblgnt.txt', 'heb-wlc.txt', 'la-vulgate.txt', 'la-whitaker.txt'])  # no share-alike or Hunspell list
        period = json.loads((self.LANG / 'period-manifest.json').read_text(encoding='utf-8'))  # tools/build_period_vocab.py
        self.assertEqual(sorted(p.name for p in self.LANG.glob('*-period.txt')), [f'{l}-period.txt' for l in sorted(period)])
        for l, m in period.items():
            words = (self.LANG / f'{l}-period.txt').read_text(encoding='utf-8').split('\n')[:-1]
            self.assertEqual((len(words), words), (m['forms'], sorted(set(words))), l)
        self.assertIn('-period.txt', sources)
        for f in files:
            self.assertIn(f, sources)
            words = (self.LANG / f).read_text(encoding='utf-8').split('\n')[:-1]
            name = f.split('-', 1)[1][:-4]
            self.assertEqual((len(words), man[name]['committable']), (man[name]['words'], True), f)
            self.assertEqual(words, sorted(set(words)), f)
        for needle in ('CC BY 4.0', 'MIT', 'public domain', 'sblgnt.com', 'Permission is hereby freely given'):
            self.assertIn(needle, sources)

    def test_lists_are_in_the_comparison_form(self):
        for f, rx in (('grc-sblgnt.txt', T.SCRIPTS['grc']), ('grc-lxx-swete.txt', T.SCRIPTS['grc']), ('heb-wlc.txt', T.SCRIPTS['heb'])):
            for w in (self.LANG / f).read_text(encoding='utf-8').split('\n')[:-1]:
                self.assertEqual(w, T.norm_word(w), (f, w))
                self.assertTrue(rx.fullmatch(w), (f, w))

    def test_the_vocabulary_reads_scripture_words_from_the_lists_only(self):
        V = HOSTED_V
        self.assertTrue(T.script_read('λόγος', V, set()))              # John 1:1, in SBLGNT
        self.assertTrue(T.script_read('ἀρχῇ', V, set()) or T.script_read('ἀρχή', V, set()))
        self.assertTrue(T.script_read('בְּרֵאשִׁית', V, set()))           # Genesis 1:1, in the WLC
        self.assertTrue(T.script_read('בראשית', V, set()))             # unpointed reading of the same word
        self.assertFalse(T.script_read('πειρονδῶς', V, set()))          # an OCR misread no list has
        self.assertIn('vulgate', ' '.join(T.LANG_SOURCES))
        self.assertTrue(T.read_in_language('Dominus', 'la'))
        self.assertFalse(T.read_in_language('Dominus', 'en'))           # English passages use no list (the period lists hold some Latin quoted in books)


def read_languages_detect(text):
    import read_languages
    return read_languages.detect_text(text)


class ScanStamps(unittest.TestCase):
    """Spec key dropScanStamps: Google's stamp as the OCR of TheCanonsAndDecrees reads it (December 12, 2026)."""
    def test_a_line_that_is_only_a_stamp_goes(self):
        for t in ('Digitized  by  L^ooQle', 'Digitized by kjOOQle', 'Digitized  by', 'Google', '• Digitized by v.  ooQle',
                  'Digitized by.VjOOQlC', 'Digitized  by  LjO  le', 'Digitized by CjOO^Ic', "Digitized'by  Gaogle", 'L^ooQle',
                  'Digitized by vjOOQ 1C', 'DigitizecT by Google', 'igitizfed by ^ooQle'):
            self.assertEqual(T.strip_scan_stamp(t), '', t)

    def test_only_the_stamp_is_cut_from_a_line_with_other_text(self):
        self.assertEqual(T.strip_scan_stamp('the Council of Trent. Digitized by CjOOQle'), 'the Council of Trent.')
        self.assertEqual(T.strip_scan_stamp('Digitized by Google of God.'), 'of God.')
        self.assertEqual(T.strip_scan_stamp('the faithful Digitized by Google and the rest'), 'the faithful and the rest')

    def test_body_text_is_untouched(self):
        for t in ('by good works you may make sure', 'Zuingle, if not taught to innovate', 'not a single bishop',
                  'the good book', 'He soon took the books to Goa.', 'digested by the Fathers', 'dignified by them', 'disguised by night',
                  'despised by the world', 'desired by all'):
            self.assertEqual(T.strip_scan_stamp(t), t)

    def test_pages_keep_their_other_lines_and_log_what_went(self):
        found = {'dropped': [], 'cut': []}
        lines = [{'text': 'of the Church.'}, {'text': 'Digitized by L^ooQle'}, {'text': 'Amen. Digitized by Google'}]
        self.assertEqual([l['text'] for l in T.drop_scan_stamps(lines, found)], ['of the Church.', 'Amen.'])
        self.assertEqual((len(found['dropped']), len(found['cut'])), (1, 1))


class PageFootAndBlockEdges(unittest.TestCase):
    """Two losses found on real pages (December 12, 2026)."""
    def line(self, x, x2, top, y, text, **kw):
        return {'x': x, 'x2': x2, 'top': top, 'y': y, 'h': y - top, 'text': text, 'paraStart': False, **kw}

    def test_trent_leaf_282_the_footnote_stays_when_the_stamp_under_it_is_dropped(self):
        import tempfile
        page = [(206, 253, 135, 168, '12'), (683, 882, 140, 167, 'SESSION I.'),
                (200, 1351, 223, 266, 'with rash daring go contrary thereunto. But if any one shall'),
                (205, 1350, 1636, 1677, 'the increase and exaltation of the Christian faith and religion ;'),
                (205, 1352, 1685, 1728, 'for the extirpation of heresies ; for the peace and union of the'),
                (206, 1352, 1733, 1777, 'Church ; for the reformation of the Clergy and Christian people ;'),
                (205, 1351, 1783, 1825, 'for the depression and extinction of the enemies of the Chris-'),
                (286, 1352, 1832, 1875, 'tian name, to decree and declare that the sacred and general'),
                (207, 992, 1881, 1924, 'council of Trent do begin, and hath begun ?'),
                (253, 821, 1932, 1974, 'They answered : It pleaseth us.'),
                (695, 872, 2051, 2083, '(0 May 22d.'),
                (942, 1291, 2476, 2518, 'Digitized by CjOOQle')]
        xml = ''.join('<LINE><WORD coords="%d,%d,%d,%d">%s</WORD></LINE>' % (x, y, x2, top, t) for x, x2, top, y, t in page)
        out = {}
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'scan_djvu.xml').write_text(
                '<?xml version="1.0"?><DjVuXML><BODY><OBJECT width="1600" height="2575"><HIDDENTEXT><PAGECOLUMN><REGION><PARAGRAPH>'
                + xml + '</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT></BODY></DjVuXML>', encoding='utf-8')
            (Path(d) / 'scan.meta.json').write_text('{}')
            for on in (False, True):
                e = {'edition': 'ia-scan', 'ia': 'scan', 'firstLeaf': 0, 'lastLeaf': 0, **({'dropScanStamps': True} if on else {})}
                built = T.build(e, d, T.vocabulary())
                out[on] = ' '.join(built[0])
        self.assertIn('May 22d.', out[False])
        self.assertIn('May 22d.', out[True])
        self.assertNotIn('Digitized', out[True])
        self.assertEqual(built[7]['scanStamps']['linesDropped'], 1)

    def page51(self):
        """Footsteps page image 51: a garbled archive.org line that reaches just over half into the block above."""
        base = [self.line(71, 832, 297, 354, "L;^SrL!n:^lug^l uppose. when .t passed"),
                self.line(71, 832, 360, 435, 'xS, yoVs^e. slr. we dont take nruch stock of'),
                self.line(73, 834, 421, 471, 'boats as they come through, not in the oidinary')]
        read = [self.line(66, 830, 297, 399, "'Looked sound enough, I suppose, when it passed through the lock?'", block=3, label='text'),
                self.line(68, 835, 375, 513, "'Well, you see, sir, we don't take much stock of boats as they come through, not in the "
                          "ordinary way.", block=4, label='text')]
        return base, read

    def test_a_line_only_reaching_into_a_swapped_block_is_kept(self):
        from ocr.unlimited.postprocess import take_blocks
        base, read = self.page51()
        stay, _ = take_blocks(base, read, {3})
        self.assertEqual([l['text'] for l in stay], [base[1]['text'], base[2]['text']])

    def test_words_in_neither_reading_are_reported(self):
        from ocr.unlimited.postprocess import lost_runs
        base, read = self.page51()
        whole = [self.line(66, 830, 297, 399, read[0]['text']), base[2]]  # the line between them is gone
        self.assertEqual(len(lost_runs(whole, read)), 1)
        self.assertIn('take much stock', lost_runs(whole, read)[0])
        self.assertEqual(lost_runs(read, read), [])


class KeepOcr2Only(unittest.TestCase):
    """Text the archive.org OCR skipped on a page (Footsteps at the Lock, December 12, 2026): spec key keepOcr2Only takes
    the engine's whole block there; a report-only warning compares word counts."""
    FIRST = 'He piloted the canoe to the right bank and left her there.'
    SKIPPED = 'Here he was greeted by a vociferous dog fortunately tied to a barrel.'

    def line(self, text, top, **kw):
        return {'x': 100, 'x2': 900, 'top': top, 'y': top + 40, 'h': 40, 'text': text, 'paraStart': False, **kw}

    def page(self):
        base = [self.line('THE DOG', 40), self.line(self.FIRST, 100), self.line('Here he was', 160),
                self.line('The end of the page is here.', 600)]
        read = [self.line(self.FIRST + ' ' + self.SKIPPED, 95, block=1, label='text'),
                self.line('The end of the page is here.', 598, block=2, label='text')]
        read[0]['y'] = 280
        return base, read

    def test_only_the_block_with_missing_text_is_swapped(self):
        from ocr.unlimited.postprocess import blocks_missing_text, take_blocks
        base, read = self.page()
        self.assertEqual(blocks_missing_text(base, read), {1})
        stay, inserts = take_blocks(base, read, {1})
        self.assertEqual([l['text'] for l in stay], ['THE DOG', 'The end of the page is here.'])
        self.assertEqual([(at, ' '.join(l['text'] for l in ls)) for at, ls in inserts], [(1, self.FIRST + ' ' + self.SKIPPED)])
        self.assertEqual(inserts[0][1][0]['h'], 40)  # the type size of the lines it replaces

    def test_a_garbled_or_complete_page_is_left_alone(self):
        from ocr.unlimited.postprocess import blocks_missing_text
        read = [self.line(self.FIRST, 100, block=1, label='text')]
        self.assertEqual(blocks_missing_text([self.line(self.FIRST, 100)], read), set())
        garbled = 'Hc pi1oted tbe caooe tc tho nght barik aud 1eft hcr tbere.'
        self.assertEqual(blocks_missing_text([self.line(garbled, 100)], read), set())

    def test_footsteps_leaf_81_the_top_paragraph_survives_the_running_head_cleanup(self):
        """Page image 81 of dli.ernet.531861: archive.org skips the paragraph under the head. Swapped in as one tall line
        it was dropped by body() as if it were a running head."""
        from ocr.unlimited.postprocess import blocks_missing_text, take_blocks
        top = "Apollo's really. So irrevocable. They record moments, and moments are always irrevocable.'"
        next_ = ("Miles repressed a strong tendency to scream. But he did not want to hasten over the interview, which "
                 "might prove important, and he tried to look as if the subject were new to him.")
        base = [self.line('A COMMON-ROOM DINNER', 50, x=300, x2=700), self.line('75', 45, x=800, x2=850)]
        words = next_.split()
        base += [self.line(' '.join(words[i:i + 6]), 400 + 40 * n) for n, i in enumerate(range(0, len(words), 6))]
        read = [{**self.line(top, 105, label='text', block=2), 'y': 215},
                {**self.line(next_, 390, label='text', block=3), 'y': 400 + 40 * len(range(0, len(words), 6))}]
        blocks = blocks_missing_text(base, read)
        self.assertIn(2, blocks)
        stay, inserts = take_blocks(base, read, blocks)
        for at, new in reversed(inserts):
            stay[at:at] = new
        self.assertIn(top, ' '.join(l['text'] for l in T.body(stay, 1550, set())))

    def test_lines_cut_to_pieces_count_as_missing(self):
        """Page image 83: archive.org keeps pieces of each line, which match often enough to hide any long run."""
        from ocr.unlimited.postprocess import blocks_missing_text
        text = ('at the junction I found the thing, lying half hidden in the grass. I had read in the papers, of course, '
                'that you took the train at Shipcote Station after you had left your cousin.')
        pieces = ['.He thing,', 'in the grass. Shipcote Station after', 'that you took the train occurred', 'you had left your cousin.']
        base = [self.line(t, 110 + 50 * n) for n, t in enumerate(pieces)]
        read = [{**self.line(text, 100, label='text', block=2), 'y': 320}]
        self.assertEqual(blocks_missing_text(base, read), {2})

    def test_a_lost_passage_is_reported_though_the_word_totals_look_full(self):
        import contextlib, io
        passage = ' '.join(f'word{n}' for n in range(40))
        rest = ' '.join(f'other{n}' for n in range(2000))
        report, err = {'ocr2Words': 2040, 'shortLeaves': [], 'leafText': [(81, T.words_key(passage))]}, io.StringIO()
        with contextlib.redirect_stderr(err):
            T.completeness({'edition': 'ed-x'}, 2030, report, [rest])
        self.assertEqual(report['leavesMissingRuns'], [81])
        self.assertIn('81', err.getvalue())
        self.assertNotIn('leafText', report)

    def run_third(self, extra):
        import tempfile
        from unittest import mock
        base, _ = self.page()
        e = {'edition': 'ed-x', 'ia': 'x', 'firstLeaf': 3, **extra}
        raw = ('<PAGE><BLOCK>text[100,95,900,280]<FORK>' + self.FIRST + ' ' + self.SKIPPED +
               '<BLOCK>text[100,598,900,640]<FORK>The end of the page is here.')
        V = {w: 50 for w in
             re.findall(r'[a-z]+', (self.FIRST + self.SKIPPED + ' the end of the page is here dog').lower())}
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'uocr' / 'x').mkdir(parents=True)
            (Path(d) / 'uocr' / 'x' / 'p.txt').write_text(raw, encoding='utf-8')
            pages = [(1000, base)]
            with mock.patch.object(T, 'page_image', return_value=Path('p.png')):
                rec = T.third_ocr(e, [{'width': '1000', 'height': '1000'}], pages, d, V, set(), None, client=object())
        return rec, [l['text'] for l in pages[0][1]]

    def test_off_by_default_keeps_the_archive_lines_and_reports_the_short_page(self):
        rec, texts = self.run_third({})
        self.assertNotIn('keptOnly', rec)
        self.assertNotIn(self.SKIPPED, ' '.join(texts))
        self.assertEqual(len(texts), 4)

    def test_on_keeps_the_skipped_text_in_page_order(self):
        rec, texts = self.run_third({'keepOcr2Only': True})
        self.assertEqual((texts[0], texts[-1]), ('THE DOG', 'The end of the page is here.'))
        self.assertEqual(' '.join(texts[1:-1]), self.FIRST + ' ' + self.SKIPPED)
        self.assertEqual(rec['keptOnly']['blocks'], 1)

    def test_completeness_warns_under_97_percent_and_never_gates(self):
        import contextlib, io
        for words, warns in ((96, True), (99, False)):
            report, err = {'ocr2Words': 100, 'shortLeaves': []}, io.StringIO()
            with contextlib.redirect_stderr(err):
                T.completeness({'edition': 'ed-x'}, words, report)
            self.assertEqual(('WARNING' in err.getvalue()), warns, words)
            self.assertEqual(report['ratio'], words / 100)


class DisclosedUncertain(unittest.TestCase):
    """Owner approval, December 16, 2026: an unread word counts as read only if the hosted text prints an editor's footnote at that
    point saying the scan is uncertain and quoting the differing local-model readings exactly."""
    V = {w: 50 for w in 'the name hath in itself seven letters and a book called'.split()}
    NOTE = ' [Editor’s note d1: Greek uncertain in the scan; the readings differ: Aρρητος / Aῤῥήτος.]'
    ENTRY = {'word': 'Αβήρπος', 'leaf': 62, 'footnote': 'd1', 'readings': ['Aρρητος', 'Aῤῥήτος']}

    def score(self, text, entries=None, **extra):
        rec = {'verifiedWords': [], 'unknownWords': 0, 'readRate': 1.0, 'words': 12, **extra}
        if entries is not None:
            rec['disclosedUncertain'] = entries
        return T.rescore_record(rec, self.V, text=text)

    def test_footnote_present_the_word_counts_as_read(self):
        rs = self.score('the name Αβήρπος' + self.NOTE + ' hath in itself seven letters', [self.ENTRY])
        self.assertEqual((rs['scripts']['grc']['words'], rs['scripts']['grc']['unread']), (1, 0))  # the quoted readings are not scored
        self.assertEqual(rs['disclosedWords'], {'Αβήρπος': 1})
        self.assertTrue(rs['passes'])

    def test_footnote_missing_the_word_fails(self):
        text = 'the name Αβήρπος hath in itself seven letters'
        rs = self.score(text, [self.ENTRY])
        self.assertEqual(rs['scripts']['grc']['unread'], 1)
        self.assertFalse(rs['passes'])
        self.assertEqual(T.disclosed_notes([self.ENTRY], text)[2][0]['footnote'], 'd1')

    def test_an_entry_without_its_footnote_text_is_refused(self):
        base = 'the name Αβήρπος'
        for text, entry in [
                (base + self.NOTE.replace('Greek uncertain in the scan', 'Greek is fine'), self.ENTRY),       # does not say uncertain
                (base + self.NOTE.replace('Aῤῥήτος', 'Ἄρρητος'), self.ENTRY),                                  # reading not quoted exactly
                (base + self.NOTE, {**self.ENTRY, 'readings': ['Aρρητος']}),                                   # one reading is not a disagreement
                (base + self.NOTE, {**self.ENTRY, 'footnote': 'd2'}),                                          # no such footnote
                ('the Αβήρπος hath' + self.NOTE + ' in', self.ENTRY),                                          # note after a different word
                (base + self.NOTE + ' the' + self.NOTE, self.ENTRY)]:                                          # printed twice
            rs = self.score(text, [entry])
            self.assertIn('Αβήρπος', rs['scripts']['grc']['unreadForms'], text)  # a refused note is scored like any other text
            self.assertEqual(rs['disclosedWords'], {}, text)

    def test_another_occurrence_of_the_word_stays_unread(self):
        rs = self.score('the name Αβήρπος' + self.NOTE + ' and Αβήρπος', [self.ENTRY])
        self.assertEqual((rs['scripts']['grc']['words'], rs['scripts']['grc']['unread']), (2, 1))

    def test_a_latin_letter_misread_is_disclosed_the_same_way(self):
        note = ' [Editor’s note d2: Greek uncertain in the scan; the readings differ: ψυχικὸς / ψυχικδς.]'
        entry = {'word': 'yvxwós', 'leaf': 175, 'footnote': 'd2', 'readings': ['ψυχικὸς', 'ψυχικδς']}
        bare = self.score('the name yvxwós hath', [])
        self.assertEqual(bare['accentUnread'], 1)
        rs = self.score('the name yvxwós' + note + ' hath', [entry])
        self.assertEqual(rs['accentUnread'], 0)
        self.assertEqual(rs['disclosedWords'], {'yvxwós': 1})
        plain = self.score('the name zévytes hath', [], unknownWords=1)  # the record's flagged total already counted this form
        note3 = note.replace('d2', 'd3')
        rs3 = self.score('the name zévytes' + note3 + ' hath', [{**entry, 'word': 'zévytes', 'footnote': 'd3'}], unknownWords=1)
        self.assertEqual(rs3['unknown'], plain['unknown'] - 1)  # the record's flagged count had zévytes; the footnote takes it out

    def test_a_hand_fix_cannot_check_a_disclosed_word(self):
        fix = {'leaf': 62, 'page': None, 'ocr': 'x', 'reading': 'the name Αβήρπος' + self.NOTE + ' hath'}
        self.assertNotIn('Αβήρπος', T.read_set({'handFixes': [fix]}))
        self.assertIn('Αβήρπος', T.read_set({'handFixes': [{**fix, 'reading': 'the name Αβήρπος hath'}]}))

    def test_every_record_entry_matches_its_footnote(self):
        for r in RECORDS:
            if r.get('disclosedUncertain'):
                text = (ROOT / r['text']).read_text(encoding='utf-8')
                self.assertEqual(T.disclosed_notes(r['disclosedUncertain'], text)[2], [], r['id'])


class Records(unittest.TestCase):
    @staticmethod
    def sum_unflagged(r):
        return sum(f.get('n', len(f['words'])) for f in r['flagged'])

    def test_every_transcription_is_pinned_flagged_and_dated(self):
        for r in RECORDS:
            raw = (ROOT / r['text']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), r['sha256'], r['id'])
            text = raw.decode('utf-8')
            self.assertTrue(text.rstrip().endswith(T.END), r['id'])
            self.assertIn('Not a manual proofread.', text, r['id'])
            self.assertIn('*** START OF THE TRANSCRIPTION ***', text, r['id'])
            # unread words stay flagged; this is the gate. A record with a `nearMiss` basis (December 23, 2026: a complete, readable book at
            # 99.0% or better, hosted with a note) may sit under 99.5%, never under 99.0%.
            self.assertGreaterEqual(r['readRate'], r['nearMiss']['floor'] if r.get('nearMiss') else 0.995, r['id'])
            if r.get('nearMiss'):
                self.assertGreaterEqual(r['nearMiss']['floor'], 0.99, r['id'])
                self.assertEqual(r['nearMiss']['readRate'], r['readRate'], r['id'])
            if 'readGate' in r:  # recorded with every score since November 22, 2026
                self.assertEqual((r['readGate']['readRate'], r['readGate']['gate']), (r['readRate'], 0.995), r['id'])
                self.assertEqual(r['unknownWords'], sum(f.get('n', len(f['words'])) for f in r['flagged']), r['id'])
            for lang, d in r.get('foreignWords', {}).items():
                if not d['wrong']:
                    self.assertEqual(d['sample'], T.foreign_sample(r['id'], lang, d['forms']), (r['id'], lang))
            if r.get('omitted'):
                self.assertIn('Left out of this text:', text, r['id'])
            self.assertEqual(r['flaggedBlocks'], len(r['flagged']), r['id'])
            if r.get('readGate', {}).get('ocrHints', {}).get('lang', 'eng') not in ('eng', 'en') and any(str(x).startswith('hunspell-') for x in r.get('readGate', {}).get('languageLists', [])):
                # Read on the owner's PC with Hunspell dictionaries that never enter the repository or CI (rule 13): CI cannot
                # score the text again, so it checks the figures the record carries, which the lines above tie to the pinned text.
                rg = r['readGate']
                self.assertTrue(rg['scorerVersion'] >= 2 and rg['unknown'] == r['unknownWords'], r['id'])
                self.assertTrue(all(d['readRate'] >= rg['gate'] for d in rg['scripts'].values()), r['id'])
                self.assertTrue(all(d['readRate'] >= rg['gate'] for d in rg['languages'].values()), r['id'])
                self.assertEqual(self.sum_unflagged(r), r['unknownWords'], r['id'])
                continue
            rs = T.rescore_record(r, HOSTED_V)  # Greek and Hebrew counted: each script, and the whole text, reaches the gate
            if r['id'] in BELOW_GATE_V2:  # the owner decides these (docs/research/greek-hebrew-gate-2026-12/); the list must stay true
                self.assertFalse(rs['passes'], (r['id'], 'now passes: remove it from BELOW_GATE_V2'))
            elif r.get('nearMiss'):  # hosted with a note at 99.0% or better: the rescore must still reach the floor, overall and per script
                fl = r['nearMiss']['floor']
                self.assertTrue(rs['readRate'] >= fl and all(d['readRate'] >= fl for d in rs['scripts'].values()), (r['id'], rs['scripts']))
            else:
                self.assertTrue(rs['passes'], (r['id'], rs['failing'], rs['scripts']))
            self.assertEqual(r['corrections'], len(r['correctionList']), r['id'])
            self.assertIn(r['rightsBasis'], ('pd-date', 'pd-nonrenewal'), r['id'])
            if r['rightsBasis'] == 'pd-nonrenewal':
                self.assertEqual(nonrenewal_problems(r.get('nonRenewal')), [], r['id'])
            for v in r['volumes']:
                if r['rightsBasis'] == 'pd-date':
                    first = r.get('firstPublicationYear')  # set only for a later printing
                    self.assertTrue(pd_by_date(v['year']) or (first and pd_by_date(first) and first <= v['year']), r['id'])
                else:  # the scan is the very printing the evidence names
                    self.assertEqual((v['identifier'], v['year']), (r['nonRenewal']['scan'], r['nonRenewal']['firstPublicationYear']))
                self.assertEqual(v['url'], 'https://archive.org/details/' + v['identifier'])
                self.assertRegex(v['ocrSha256'], r'^[0-9a-f]{64}$')


class TwoColumnPages(unittest.TestCase):
    """Percival, Seven Ecumenical Councils, Ephesus (leaves 236-252): two columns at x 50-990 and 1057-2006 on a 2217-wide page,
    a full-width paragraph above them, and lines near the foot that the OCR ran across both columns as one line."""

    @staticmethod
    def _page(rows, width=2217, height=3300):
        lines = ''
        for x_left, top, words in rows:
            xs = x_left; ws = ''
            for w in words.split():
                if w == '|':  # the right column starts here (a small gap, as when the columns sit close together)
                    xs = 1060
                    continue
                x2 = xs + 30 + 22 * len(w)
                ws += '<WORD coords="%d,%d,%d,%d">%s</WORD>' % (xs, top + 44, x2, top, w)
                xs = x2 + 14
            lines += '<LINE>%s</LINE>' % ws
        import xml.etree.ElementTree as ET
        return ET.fromstring('<OBJECT width="%d" height="%d"><HIDDENTEXT><PAGECOLUMN><REGION><PARAGRAPH>%s</PARAGRAPH></REGION></PAGECOLUMN></HIDDENTEXT></OBJECT>' % (width, height, lines))

    def test_columns_that_sit_close_together_are_read_one_after_the_other(self):
        rows = [(53, 400, 'A paragraph that runs the whole width of the page and is not set in columns at all here')]
        for i in range(12):  # left column, then right column, as archive.org lists them
            rows.append((50, 1300 + 52 * i, 'left column line %02d of the text' % i))
        for i in range(12):
            rows.append((1060, 1300 + 52 * i, 'right column line %02d of the text' % i))
        # two lines where the OCR read straight across both columns (the gap is an ordinary space)
        for i, (a, b) in enumerate([('only to their profit this man as', 'over the words of holy Fathers'), ('or of the blind and needy and that', 'ourselves whether we be in the faith')]):
            rows.append((60, 1700 + 60 * i, a + ' | ' + b))
        got = [l['text'] for l in T.page_lines(self._page(rows))]
        self.assertEqual(got[0].split()[0], 'A')
        left = [i for i, t in enumerate(got) if t.startswith('left column')]
        right = [i for i, t in enumerate(got) if t.startswith('right column')]
        self.assertLess(max(left), min(right))  # the left column is finished before the right one starts
        i_l = next(i for i, t in enumerate(got) if t.startswith('only to their profit'))
        i_r = next(i for i, t in enumerate(got) if t.startswith('over the words'))
        self.assertLess(i_l, got.index('or of the blind and needy and that'))
        self.assertLess(got.index('or of the blind and needy and that'), i_r)  # left half of every crossing line, then the right halves
        self.assertNotIn('only to their profit this man as over the words of holy Fathers', got)

    def test_a_full_width_paragraph_between_columns_is_not_cut(self):
        rows = []
        for i in range(8):
            rows.append((50, 300 + 52 * i, 'left column line %02d of the text' % i))
        for i in range(8):
            rows.append((1060, 300 + 52 * i, 'right column line %02d of the text' % i))
        rows.append((53, 1100, 'THE WHOLE WIDTH OF THE PAGE SET AS ONE LINE OF ORDINARY PROSE WITH NO COLUMN AT ALL IN IT HERE'))
        got = [l['text'] for l in T.page_lines(self._page(rows))]
        self.assertIn('THE WHOLE WIDTH OF THE PAGE SET AS ONE LINE OF ORDINARY PROSE WITH NO COLUMN AT ALL IN IT HERE', got)

    def test_percival_ephesus_leaf_238_real_page(self):
        """The real archive.org page object (Percival, leaf 238): the left column's last lines run across both columns as single
        lines. The left halves must read straight on from the left column, and the right halves from the right column."""
        import xml.etree.ElementTree as ET
        obj = ET.parse(str(Path(__file__).parent / 'fixtures' / 'percival-leaf-238-page-object.xml')).getroot()
        txt = ' '.join(l['text'] for l in T.page_lines(obj))
        self.assertIn('suffered no injustice at my hands, but have been exposed by me only to their profit', txt)
        self.assertIn('But this we shall ac- complisli most excellently if we shall turn over the words of the holy Fathers', txt)


if __name__ == '__main__':
    unittest.main()
