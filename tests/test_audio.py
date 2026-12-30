"""Our own audio (tools/build_audio.py, docs/SELF-HOSTING.md): section maps, speakable text, and the recording data."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_audio as BA  # noqa: E402


class AudioTests(unittest.TestCase):
    def test_speakable_keeps_words_and_drops_marks(self):
        self.assertEqual(BA.speakable('A _great_ man [1] \u2014 and [Footnote 2: x] more.'), 'A great man , and more.')

    def test_chapter_sections_follow_the_text_map(self):
        lib = json.loads((ROOT / 'data/library.json').read_text())
        tp = json.loads((ROOT / 'data/text-pages.json').read_text())
        w = next(x for x in lib['works'] if x['id'] == 'orthodoxy')
        ed = next(e for e in w['editions'] if e.get('text') and not e.get('retired'))
        blocks = BA.split_text((ROOT / ed['text']).read_text(encoding='utf-8'))
        secs = BA.sections('orthodoxy', ed, blocks, tp)
        self.assertEqual(len(secs), 9)
        self.assertEqual(secs[0][0], 'Introduction in Defence of Everything Else')
        self.assertTrue(secs[0][1][0].startswith('Chapter 1.'))

    def test_roman_numerals_are_spoken_as_numbers(self):
        self.assertEqual([BA.roman_to_int(n) for n in ('I', 'IV', 'IX', 'XIV', '12', 'A')], ['1', '4', '9', '14', '12', 'A'])

    def test_unmapped_edition_gets_parts(self):
        blocks = ['word ' * 1000] * 11
        secs = BA.sections('nope', {'id': 'x'}, blocks, {'works': {}})
        self.assertEqual([s[0] for s in secs], ['Part 1', 'Part 2', 'Part 3'])
        self.assertEqual(sum(len(s[1]) for s in secs), 11)

    def test_recorded_audio_is_well_formed(self):
        data = json.loads((ROOT / 'data/audio.json').read_text())
        js = (ROOT / 'data/audio.js').read_text()
        self.assertEqual(js, 'window.BC_AUDIO=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
        for wid, recs in data['work'].items():
            for r in recs:
                pl = json.loads((ROOT / 'data/audio' / (r['id'] + '.json')).read_text())
                self.assertEqual(len(pl['sections']), r['tracks'])
                self.assertIn('synthetic', r['title'])
                for t in pl['sections']:
                    self.assertTrue(t['mp3'].startswith(BA.FILES + 'audio/'))
                    self.assertIn('synthetic', t['r'])

    def test_narrator_rules_cover_every_hosted_work(self):
        import audio_voice
        lib = json.loads((ROOT / 'data/library.json').read_text())
        for w in lib['works']:
            self.assertIn(audio_voice.voice_for(w), BA.VOICES)
        by_id = {w['id']: w for w in lib['works']}
        self.assertEqual(audio_voice.voice_for(by_id['orthodoxy']), 'bm_fable')
        self.assertEqual(audio_voice.voice_for(by_id['book-of-ruth-douay-rheims']), 'bf_isabella')
        self.assertEqual(audio_voice.voice_for(by_id['prophecy-of-amos-douay-rheims']), 'bm_daniel')

    def test_player_keeps_a_place_in_each_chapter_and_follows_the_reader(self):
        """Owner brief, December 19, 2026: chapter navigation and a remembered position in the Listen player."""
        js = (ROOT / 'scripts/library.js').read_text(encoding='utf-8')
        for needle in ('function keepPlace()', "st.p[st.sec]=Math.floor(au.currentTime)", "addEventListener('pause',keepPlace)",
                       'class="ld-back"', 'class="ld-fwd"', 'class="ld-speed"', "'bc-listen-speed'", 'class="ld-here"',
                       'class="ld-text"', 'DOCK.here=', "'Continue listening · '", 'a.listen-here', "setActionHandler('nexttrack'"):
            self.assertIn(needle, js)
        css = (ROOT / 'styles.css').read_text(encoding='utf-8')
        self.assertIn('.ld-ctl{', css)
        self.assertIn('.ld-along[hidden]', css)

    def test_narration_leaves_out_what_is_not_the_text(self):
        """Wave 3 prep, December 20, 2026: verse numbers, footnotes, scan debris and page furniture are not read; words are kept."""
        sp = BA.speakable
        self.assertEqual(sp('1 After this Job opened his mouth', verse=True), 'After this Job opened his mouth')
        self.assertEqual(sp('1 After this Job opened his mouth'), '1 After this Job opened his mouth')
        for skipped in ('[Note: 3 Ps. lxii. 8. 1 Sam. i. 15.]', '1 Col. i: 24.', '^ 2 Cor. iii. 17.', 'Digitized by Google', 'B2', '* * * *', 'IOI'):
            self.assertEqual(sp(skipped), '', skipped)
        for kept in ('He paused.', 'Why?', 'Amen.', 'It is I.', 'Mark the day well.', 'Psalm 3.', '3. After the temptation.'):
            self.assertEqual(sp(kept), kept)
        self.assertEqual(sp('SERVANT OF THE SERVANTS OF GOD, for a re- vealed self- dissection.', {'revealed'}),
                         'Servant of the servants of god, for a revealed self-dissection.')
        self.assertEqual(sp('CHAPTER IV.'), 'Chapter 4.')
        self.assertEqual(sp('John saw it [the writer] says.'), 'John saw it the writer says.')
        self.assertEqual(sp('sweeter than honey,\u201d 1 for all men know'), 'sweeter than honey,\u201d for all men know')
        self.assertEqual(sp('held Him fast in love. Imperfect love longs 1 Gen. xxv. 3 John xx.'), 'held Him fast in love. Imperfect love longs')
        self.assertEqual(sp('Thou lightest my lamp, 0 Lord.'), 'Thou lightest my lamp, O Lord.')
        self.assertEqual(sp('7. Often have I thought of the woman'), '7. Often have I thought of the woman')

    def test_scripture_chapters_are_announced_once(self):
        lib = {w['id']: w for w in json.loads((ROOT / 'data/library.json').read_text())['works']}
        tp = json.loads((ROOT / 'data/text-pages.json').read_text())
        for wid, lead in (('book-of-job-douay-rheims', 'Chapter 3.'), ('book-of-psalms-douay-rheims', 'Psalm 3.')):
            ed = next(e for e in lib[wid]['editions'] if e.get('text') and not e.get('retired'))
            secs = BA.sections(wid, ed, BA.split_text((ROOT / ed['text']).read_text(encoding='utf-8')), tp)
            self.assertEqual(secs[2][1][0], lead)


class MediaPolicy(unittest.TestCase):
    def test_media_src_allows_the_host_our_recordings_are_served_from(self):
        # The Listen player was silent site-wide when media-src left out our file host.
        hosts = {t['mp3'].split('/')[2] for f in (ROOT / 'data/audio').glob('bc-*.json')
                 for t in json.loads(f.read_text())['sections'] if t.get('mp3', '').startswith('https://')}
        policy = [l for l in (ROOT / '_headers').read_text().splitlines()
                  if 'Content-Security-Policy' in l and 'media-src' in l and 'default-src \'self\'; script-src \'self\' \'unsafe-inline\' \'wasm' in l][0]
        media = policy.split('media-src', 1)[1].split(';')[0].split()
        for h in hosts:
            self.assertIn('https://' + h, media, h)


if __name__ == '__main__':
    unittest.main()


class SectionReferences(unittest.TestCase):
    def test_section_references_and_footnote_markers_are_not_read(self):
        s = BA.speakable
        self.assertEqual(s('A proof (xxx.-xxxiv.) and more (vii.) here.'), 'A proof and more here.')
        self.assertEqual(s('Darkness,(1) and manna.(2)'), 'Darkness, and manna.')
        self.assertEqual(s('De invent. Rhetor., ii. 53.'), '')
        self.assertIn('(1999)', s('In the year (1999) it began.'))
        self.assertIn('(c)', s('(c) a list item'))
