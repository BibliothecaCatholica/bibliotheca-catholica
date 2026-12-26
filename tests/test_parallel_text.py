"""Parallel (Latin beside English) texts: tools/parallel_text.py. The English TXT never changes; the Latin comes only from
the pinned original, minus named apparatus; every block is in at most one group; shown groups keep the length rule."""
import gzip, hashlib, json, re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import parallel_text as pt  # noqa: E402


def live(eid):
    # a corrected edition (-r2, -r3) takes over its predecessor's pairing: follow it, so a test names the book, not the revision
    for e in (eid, eid + '-r2', eid[:-3] + '-r3' if eid.endswith('-r2') else eid + '-r3'):
        if (ROOT / 'data/parallel' / (e + '.json')).exists():
            return e
    return eid


def load(eid):
    eid = live(eid)
    align = json.loads((ROOT / 'data/parallel' / (eid + '.json')).read_text())
    en_raw = (ROOT / 'data/texts' / (eid + '.txt')).read_bytes()
    la_raw = (ROOT / align['latin']['path'].lstrip('/')).read_bytes()  # data/parallel/texts/<eid>-la.txt, or the hosted original of a translation of ours
    return align, en_raw, la_raw, pt.blocks(en_raw.decode('utf-8-sig')), pt.blocks(la_raw.decode('utf-8'))


class Common(unittest.TestCase):
    def test_checksums_bound_and_english_untouched(self):
        lib = json.loads((ROOT / 'data/library.json').read_text())
        for eid in pt.EDITIONS:
            align, en_raw, la_raw, _, _ = load(eid)
            self.assertEqual(align['v'], 2)
            self.assertEqual(align['sha256'], hashlib.sha256(en_raw).hexdigest())
            self.assertEqual(align['latin']['sha256'], hashlib.sha256(la_raw).hexdigest())
            eds = [e for w in lib['works'] for e in w['editions'] if e['id'] == eid]
            self.assertEqual(eds[0]['sha256'], hashlib.sha256(en_raw).hexdigest())

    def test_pinned_originals_match_records(self):
        for src in ('ebible-latVUC-45-WIS.usfm.gz', 'ebible-latVUC-46-SIR.usfm.gz', 'pg-33849.txt.gz', 'pg-13316.txt.gz', 'bc-anselm-cur-deus-homo-la.txt.gz', 'bc-bernard-de-diligendo-deo-la.txt.gz',
                    *['ebible-latVUC-%s.usfm.gz' % c for c in ('09-RUT', '41-TOB', '42-JDT', '19-JOB', '21-PRO', '22-ECC', '23-SNG')]):
            rec = json.loads((ROOT / 'data/parallel/sources' / re.sub(r'\.(usfm|txt)\.gz$', '.json', src)).read_text())
            raw = gzip.decompress((ROOT / 'data/parallel/sources' / src).read_bytes())
            self.assertEqual(rec['sha256'], hashlib.sha256(raw).hexdigest())
            self.assertEqual(rec['rightsBasis'], 'pd-date')

    def test_no_block_in_two_groups_and_shown_groups_in_order(self):
        for eid in pt.EDITIONS:
            align, _, _, en, la = load(eid)
            groups = align['pairs'] + align.get('review', [])
            ens = [x for g in groups for x in g[0]]
            las = [x for g in groups for x in g[1]]
            self.assertEqual(len(ens), len(set(ens)))
            self.assertEqual(len(las), len(set(las)))
            self.assertLess(max(ens), len(en))
            self.assertLess(max(las), len(la))
            last = -1
            for g in align['pairs']:
                self.assertGreater(g[0][0], last)
                last = g[0][-1]

    def test_check_passes(self):
        pt.run(True)


class Wisdom(unittest.TestCase):
    def test_every_verse_paired_once_and_numbers_agree(self):
        align, _, _, en, la = load('ebible-dra-wisdom')
        self.assertEqual(len(align['pairs']), 439)
        self.assertNotIn('review', align)
        for ([a], [b]), (c, v) in zip(align['pairs'], align['refs']):
            self.assertTrue(en[a].startswith('%d ' % v), (a, v))
            self.assertTrue(la[b].startswith('%d ' % v), (b, v))

    def test_latin_text_is_the_original_minus_notes_and_brackets(self):
        raw = gzip.decompress((ROOT / 'data/parallel/sources/ebible-latVUC-45-WIS.usfm.gz').read_bytes()).decode('utf-8-sig')
        verses, notes, brackets = pt.latin_verses(raw)
        self.assertEqual((notes, brackets), (143, 68))
        align, _, _, _, la = load('ebible-dra-wisdom')
        words = lambda t: re.findall(r'\w+', t)
        rebuilt = [la[b].split(' ', 1)[1] for [_], [b] in align['pairs']]
        self.assertEqual([words(t) for t in rebuilt], [words(verses[tuple(r)]) for r in align['refs']])
        for t in rebuilt:
            self.assertNotIn('\\f', t)
            self.assertNotRegex(t, r'[\[\]]')


class Ecclesiasticus(unittest.TestCase):
    def test_every_english_verse_paired_with_its_latin(self):
        align, _, _, en, la = load('ebible-dra-ecclesiasticus-r2')
        self.assertEqual(len(align['pairs']), 1591)
        self.assertNotIn('review', align)
        used = []
        for (e, l), (c, v) in zip(align['pairs'], align['refs']):
            self.assertEqual(len(e), 1)
            self.assertTrue(en[e[0]].startswith('%d ' % v))
            used += l
            if c != 29 or v < 16:
                self.assertEqual(len(l), 1)
                self.assertTrue(la[l[0]].startswith('%d ' % v), (c, v))
        self.assertEqual(len(used), len(set(used)))
        self.assertEqual(len(used), 1592)  # every Latin verse, once

    def test_chapter_29_versification_map(self):
        align, _, _, en, la = load('ebible-dra-ecclesiasticus-r2')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        e, l = got[(29, 16)]
        self.assertEqual([la[i].split(' ', 1)[0] for i in l], ['16', '17'])
        for v in (17, 33, 34):
            e, l = got[(29, v)]
            self.assertTrue(la[l[0]].startswith('%d ' % (v + 1)))
        self.assertIn('lender', en[got[(29, 34)][0][0]])
        self.assertIn('fœneratoris', la[got[(29, 34)][1][0]])

    def test_prologue_stands_unpaired_before_chapter_one(self):
        align, _, _, _, la = load('ebible-dra-ecclesiasticus-r2')
        paired = {i for _, l in align['pairs'] for i in l}
        pro = [i for i, b in enumerate(la) if b.startswith('Prologus')]
        self.assertEqual(len(pro), 1)
        self.assertNotIn(pro[0], paired)
        self.assertTrue(la[pro[0] + 1].startswith('ECCLESIASTICI 1'))


class Confessions(unittest.TestCase):
    def setUp(self):
        self.align, _, _, self.en, self.la = load('pg-3296')

    def test_sections_in_order_and_numbered(self):
        books = [i for i, b in enumerate(self.la) if re.fullmatch(r'LIBER [A-Z ]+\.', b)]
        self.assertEqual(len(books), 13)
        for k, h in enumerate(books):
            end = books[k + 1] if k + 1 < len(books) else next(i for i, b in enumerate(self.la) if b.startswith('*** END'))
            nums = [int(re.match(r'(\d+)\. ', b).group(1)) for b in self.la[h + 1:end] if re.match(r'\d+\. ', b)]
            self.assertEqual(nums, list(range(1, len(nums) + 1)), self.la[h])

    def test_no_apparatus_left_in_latin(self):
        a = self.la.index('*** START OF THE HOSTED TEXT: CONFESSIONES ***') + 1
        b = self.la.index('*** END OF THE HOSTED TEXT: CONFESSIONES ***')
        body = '\n'.join(self.la[a:b])
        for bad in ('Sidenote', '*', '{', '[1', '[2', '[3'):
            self.assertNotIn(bad, body, bad)

    def test_shown_groups_obey_the_length_rule_and_review_does_not(self):
        ln = lambda xs, t: sum(len(re.sub(r'\s+', ' ', t[x])) for x in xs)
        lo, hi = pt.SHOW_RATIO
        for en_g, la_g in self.align['pairs']:
            self.assertTrue(en_g and la_g)
            r = ln(la_g, self.la) / ln(en_g, self.en)
            self.assertTrue(lo - 0.002 <= r <= hi + 0.002, (en_g, la_g, r))
        for g in self.align['review']:
            self.assertTrue(not g[0] or not g[1] or not (lo <= g[2] <= hi))

    def test_counts_recorded(self):
        left = self.align['latin']
        self.assertEqual(left['groupsShown'], len(self.align['pairs']))
        self.assertEqual(left['groupsForReview'], len(self.align['review']))
        self.assertGreaterEqual(left['marginalSummaries'], 278)

    def test_chapter_headings(self):
        heads = self.align['heads']
        self.assertEqual(len(heads), 278)
        for k, h in heads.items():
            self.assertRegex(self.la[int(k)], r'^\d+\. ')  # each heading sits on a numbered section
            self.assertRegex(h, r'^[IVXL]+\. \S')
            self.assertNotRegex(h, r'\b(?:Ps|Jac|Pet|Rom)\. \d')  # Scripture references stay out
            self.assertNotIn(h, self.la[int(k)])
        self.assertEqual(heads[str(next(int(k) for k in heads))], 'I. Deum vult laudare ab ipso excitatus')
        self.assertIn('VIII. Evodii conversio', heads.values())

    def test_latin_is_our_own_transcription(self):
        rec = json.loads((ROOT / 'data/parallel/sources/bc-augustine-confessions-la.json').read_text())
        self.assertEqual(rec['kind'], 'bibliotheca-catholica-transcription')
        self.assertGreaterEqual(rec['readGate']['readRate'], 0.995)
        self.assertEqual(self.align['latin']['record'], '/data/parallel/sources/bc-augustine-confessions-la.json')
        self.assertIn('knownFaults', rec['transcription'])

    def test_a_known_pair(self):
        # Book I, section 1 (Magnus es, Domine) pairs with the English paragraph that begins "Great art Thou".
        for en_g, la_g in self.align['pairs']:
            if self.en[en_g[0]].startswith('Great art Thou, O Lord'):
                self.assertTrue(self.la[la_g[0]].startswith('1. Magnus es, Domine'))
                return
        self.fail('Book I opening not paired')


if __name__ == '__main__':
    unittest.main()


class Consolation(unittest.TestCase):
    def setUp(self):
        self.align, _, _, self.en, self.la = load('pg-14328-r2')

    def test_every_unit_present_in_order_with_the_same_numeral(self):
        heads = [b for b in self.la if re.fullmatch(r'(Metrum|Prosa) [IVXL]+', b)]
        self.assertEqual(len(heads), 78)  # 39 prose sections and 39 metres across the five books
        self.assertEqual(sum(h.startswith('Metrum') for h in heads), 39)
        self.assertEqual(len([b for b in self.la if re.fullmatch(r'LIBER [IVX]+', b)]), 5)

    def test_no_english_footnotes_or_apparatus_in_the_latin(self):
        a = self.la.index('*** START OF THE HOSTED TEXT: PHILOSOPHIAE CONSOLATIO ***') + 1
        b = self.la.index('*** END OF THE HOSTED TEXT: PHILOSOPHIAE CONSOLATIO ***')
        body = '\n'.join(self.la[a:b])
        self.assertNotRegex(body, r'\[\d+\]')
        self.assertNotRegex(body, r'\s{3,}\d+\n')
        self.assertEqual(len(re.findall(r'\b(?:the|which|that)\b', body)), 0)

    def test_metres_keep_their_lines_and_prose_is_one_line(self):
        verse = {y for g in self.align['pairs'] for y in g[1] if '\n' in self.la[y]}
        self.assertGreater(len(verse), 30)
        for y in verse:
            self.assertTrue(all(len(x) < 90 for x in self.la[y].split('\n')))

    def test_nothing_held_for_review_and_every_group_is_nonempty(self):
        self.assertNotIn('review', self.align)
        for e, l in self.align['pairs']:
            self.assertTrue(e and l)


class DouayBooks(unittest.TestCase):
    """The books added December 18, 2026: every English verse paired once with its Latin verse."""
    COUNTS = {'ruth': (85, 85), 'tobias': (298, 297), 'judith': (345, 345), 'job': (1070, 1070), 'proverbs': (915, 915),
              'ecclesiastes': (222, 222), 'canticle': (116, 116),
              'exodus': (1211, 1211), 'leviticus': (858, 857), 'deuteronomy': (959, 959), 'judges': (618, 618),
              'joel': (73, 73), 'amos': (147, 147), 'abdias': (21, 21), 'nahum': (47, 47), 'habacuc': (56, 56),
              'sophonias': (53, 53), 'malachias': (55, 54),
              'osee': (198, 198), 'jonas': (48, 48), 'micheas': (104, 104), 'aggeus': (38, 38), 'zacharias': (211, 211),
              'lamentations': (154, 154), 'daniel': (531, 531),
              'isaias': (1292, 1291), 'jeremias': (1363, 1363), 'baruch': (213, 213),
              'kings-1': (811, 810), 'kings-2': (695, 695), 'kings-3': (817, 817), 'kings-4': (719, 719),
              'paralipomenon-2': (822, 822), 'esther': (275, 275), 'machabees-1': (929, 929), 'machabees-2': (558, 558),
              'genesis': (1531, 1529), 'numbers': (1288, 1287), 'josue': (658, 658), 'paralipomenon-1': (940, 940),
              'esdras-1': (280, 280), 'nehemias': (404, 404),
              'matthew': (1070, 1068), 'mark': (677, 677), 'luke': (1151, 1151),
              'john': (880, 879), 'acts': (1004, 1003), 'romans': (433, 433),
              'corinthians-1': (437, 437), 'corinthians-2': (256, 255), 'ephesians': (155, 155),
              'philippians': (104, 104), 'colossians': (95, 95), 'thessalonians-1': (88, 88),
              'thessalonians-2': (46, 46), 'timothy-2': (83, 83), 'titus': (46, 46),
              'hebrews': (303, 303), 'james': (108, 108), 'peter-1': (105, 105),
              'john-1': (105, 105), 'john-3': (14, 14), 'jude': (25, 25),
              'apocalypse': (405, 405),
              'ezechiel': (1272, 1272), 'galatians': (149, 149), 'timothy-1': (113, 113), 'philemon': (25, 25), 'peter-2': (61, 61), 'john-2': (13, 13), 'psalms-r2': (2530, 2525)}  # (English verses, groups shown)

    def test_every_verse_paired_and_numbers_agree(self):
        for slug, (nv, ng) in self.COUNTS.items():
            align, _, _, en, la = load('ebible-dra-' + slug)
            self.assertEqual(len(align['pairs']), ng, slug)
            self.assertNotIn('review', align)
            used = [y for _, l in align['pairs'] for y in l]
            self.assertEqual(len(used), len(set(used)), slug)
            self.assertEqual(sum(len(e) for e, _ in align['pairs']), nv, slug)
            for (e, l), (c, v) in zip(align['pairs'], align['refs']):
                self.assertTrue(en[e[0]].startswith('%d ' % v), (slug, c, v))

    def test_leviticus_6_21_22_joined(self):
        align, _, _, en, la = load('ebible-dra-leviticus-r2')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        e, l = got[(6, 21)]
        self.assertEqual((len(e), len(l)), (2, 2))
        self.assertTrue(la[l[1]].startswith('22 '))
        self.assertNotIn((6, 22), got)

    def test_malachias_1_6_7_joined(self):
        align, _, _, en, la = load('ebible-dra-malachias')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        e, l = got[(1, 6)]
        self.assertEqual((len(e), len(l)), (2, 2))
        self.assertNotIn((1, 7), got)

    def test_italic_marks_do_not_run_words_together(self):
        for slug in ('lamentations', 'ecclesiasticus'):
            la = open(ROOT / ('data/parallel/texts/%s-la.txt' % live('ebible-dra-' + slug)), encoding='utf-8').read()
            self.assertNotIn('PrologusEt', la)
            self.assertNotRegex(la, r'\n\d+ (Beth|Ghimel|Daleth)[A-Z]')
        la = open(ROOT / ('data/parallel/texts/%s-la.txt' % live('ebible-dra-lamentations')), encoding='utf-8').read()
        self.assertIn('\n2 Beth Plorans ploravit', la)

    def test_isaias_45_46_versification(self):
        align, _, _, en, la = load('ebible-dra-isaias-r2')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        self.assertEqual([len(x) for x in got[(45, 23)]], [2, 1])
        self.assertEqual([len(x) for x in got[(46, 11)]], [1, 2])
        self.assertTrue(la[got[(46, 12)][1][0]].startswith('13 '))

    def test_kings_1_24_14_15_joined(self):
        align, _, _, en, la = load('ebible-dra-kings-1-r2')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        self.assertEqual([len(x) for x in got[(24, 14)]], [2, 2])
        self.assertNotIn((24, 15), got)

    def test_genesis_and_numbers_joined_verses(self):
        for slug, ref, sizes in (('genesis', (5, 31), [2, 1]), ('genesis', (7, 2), [2, 2]), ('numbers', (4, 4), [2, 2])):
            align, _, _, en, la = load('ebible-dra-' + slug)
            got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
            self.assertEqual([len(x) for x in got[ref]], sizes, (slug, ref))

    def test_names_confirmed_against_the_scan_are_recorded(self):
        import json
        # Genesis now passes on its own (99.57%, the names of the other hosted books being known words by then)
        for slug in ('numbers', 'josue', 'paralipomenon-1', 'esdras-1', 'nehemias'):
            rec = json.loads((ROOT / ('data/sources/%s.json' % live('ebible-dra-' + slug))).read_text())
            c = rec['readGateConfirmedNames']
            self.assertTrue(c['confirmedNames'] and c['confirmedOccurrences'] >= len(c['confirmedNames']), slug)
            self.assertLess(c['rateBeforeConfirmation'], 0.995, slug)
            self.assertGreaterEqual(rec['readGate']['readRate'], 0.995, slug)
            for w in c['confirmedNames']:
                self.assertTrue(w[:1].isupper(), (slug, w))

    def test_new_testament_joined_verses(self):
        for slug, ref, sizes in (('matthew', (1, 5), [2, 2]), ('john', (11, 56), [2, 1]), ('acts', (8, 7), [2, 1]),
                                 ('acts', (8, 9), [1, 2]), ('thessalonians-1', (4, 11), [1, 2]), ('corinthians-2', (1, 23), [2, 1])):
            align, _, _, en, la = load('ebible-dra-' + slug)
            got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
            self.assertEqual([len(x) for x in got[ref]], sizes, (slug, ref))

    def test_psalms_joined_verses(self):
        align, _, _, en, la = load('ebible-dra-psalms-r3')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        for ref, sizes in (((15, 10), [2, 1]), ((19, 9), [1, 2]), ((42, 4), [3, 2]), ((125, 6), [2, 1]), ((135, 26), [2, 1])):
            self.assertEqual([len(x) for x in got[ref]], sizes, ref)

    def test_second_scan_witness_for_books_under_the_gate_on_the_first(self):
        import json
        for slug in ('galatians', 'timothy-1', 'philemon', 'peter-2', 'john-2', 'ezechiel', 'psalms'):
            rec = json.loads((ROOT / ('data/sources/%s.json' % live('ebible-dra-' + slug))).read_text())
            self.assertEqual(rec['iaWitness']['identifier'], 'holybibletransla00soui', slug)
            self.assertGreaterEqual(rec['collation']['agreement'], 0.95, slug)

    def test_judith_4_versification(self):
        align, _, _, en, la = load('ebible-dra-judith-r2')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        e, l = got[(4, 5)]
        self.assertEqual([la[i].split(' ', 1)[0] for i in l], ['5', '6'])
        e, l = got[(4, 16)]
        self.assertTrue(la[l[0]].startswith('17 '))
        self.assertIn('visit his people', en[e[0]])

    def test_tobias_7_versification(self):
        align, _, _, en, la = load('ebible-dra-tobias')
        got = {tuple(r): (e, l) for (e, l), r in zip(align['pairs'], align['refs'])}
        e, l = got[(7, 3)]
        self.assertEqual([en[i].split(' ', 1)[0] for i in e], ['3', '4'])
        self.assertEqual([la[i].split(' ', 1)[0] for i in l], ['3'])
        e, l = got[(7, 7)]
        self.assertEqual([la[i].split(' ', 1)[0] for i in l], ['6', '7'])
        self.assertTrue(la[got[(7, 8)][1][0]].startswith('8 '))

    def test_job_1_1_has_no_footnote_text(self):
        _, _, _, _, la = load('ebible-dra-job-r2')
        v1 = next(b for b in la if b.startswith('1 Vir erat'))
        self.assertEqual(v1, '1 Vir erat in terra Hus, nomine Job: et erat vir ille simplex, et rectus, ac timens Deum, et recedens a malo.')


class BernardOnTheLoveOfGod(unittest.TestCase):
    """Our own Latin of De diligendo Deo: hosted below the read gate on the owner's waiver, so the waiver and the faults stay on record."""
    def setUp(self):
        self.align, _, _, self.en, self.la = load('ia-saintbernardlove00bernuoft-r2')
        self.rec = json.loads((ROOT / 'data/parallel/sources/bc-bernard-de-diligendo-deo-la.json').read_text())
        self.src = gzip.decompress((ROOT / 'data/parallel/sources/bc-bernard-de-diligendo-deo-la.txt.gz').read_bytes()).decode('utf-8')

    def test_the_waiver_names_who_when_a_floor_and_the_note_to_readers(self):
        w = self.rec['gateWaiver']
        self.assertTrue(w['by'].startswith('Micah'))
        self.assertEqual(w['on'], '2026-12-23')
        self.assertIn('coordinator', w['floorSetBy'])
        self.assertIn('one word in a hundred', self.la[1])
        self.assertGreaterEqual(self.rec['readGate']['readRate'], w['floor'])
        self.assertLess(self.rec['readGate']['readRate'], self.rec['readGate']['gate'])
        self.assertIn('knownFaults', self.rec['transcription'])

    def test_no_word_is_divided_and_no_running_head_is_left(self):
        import latin_gate
        self.assertEqual(latin_gate.unjoined(self.src), [])
        self.assertEqual(latin_gate.fragments(self.src, self.rec['verifiedForms']), {})
        self.assertNotIn('CLARÆ-VALLENSIS', self.src)
        self.assertEqual(self.src.count('S. BERNARDI ABBATIS'), 1)

    def test_fifteen_chapters_in_order_eleven_paired(self):
        heads = self.align['heads']
        self.assertEqual(len(heads), 15)
        self.assertEqual([heads[k] for k in sorted(heads, key=int)][:3], ['CAPUT I', 'CAPUT II', 'CAPUT III'])
        self.assertEqual(self.align['latin']['chaptersPaired'], 11)
        self.assertGreaterEqual(len(self.align['pairs']), 20)
        last_en = max(x for g in self.align['pairs'] for x in g[0])
        self.assertLess(max(y for g in self.align['pairs'] for y in g[1]), int(sorted(heads, key=int)[11]))
        self.assertIn('Bibliotheca Catholica edition', self.align['latin']['label'])
        self.assertTrue(last_en > 0)


class CurDeusHomo(unittest.TestCase):
    """Our own Latin transcription beside the English: the read gate, the record, and the speakers of each shown pair."""
    def setUp(self):
        self.align, _, _, self.en, self.la = load('ia-stanselmeproslog00anseuoft-r2')
        self.rec = json.loads((ROOT / 'data/parallel/sources/bc-anselm-cur-deus-homo-la.json').read_text())
        self.src = gzip.decompress((ROOT / 'data/parallel/sources/bc-anselm-cur-deus-homo-la.txt.gz').read_bytes()).decode('utf-8')

    def test_the_transcription_passes_the_latin_read_gate_with_its_checked_forms(self):
        import latin_gate
        got = latin_gate.score(pt.LEAF.sub(' ', self.src), self.rec['verifiedForms'])
        self.assertGreaterEqual(got['readRate'], 0.995)
        self.assertEqual(got['readRate'], self.rec['readGate']['readRate'])
        self.assertEqual(got['gate'], 0.995)
        self.assertEqual(self.rec['unreadForms'], got['unreadForms'])
        folded = {latin_gate.fold(w) for w in latin_gate.WORD.findall(self.src)}
        for form in self.rec['verifiedForms']:  # a checked form that is not in the text was not checked on this text
            self.assertIn(latin_gate.fold(form), folded, form)

    def test_the_record_names_the_printing_and_the_scan_agreement_passes(self):
        self.assertEqual(self.rec['kind'], 'bibliotheca-catholica-transcription')
        self.assertIn('1886', self.rec['title'])
        self.assertTrue(self.rec['source'].startswith('https://archive.org/details/'))
        self.assertIn('No hosted model supplied any word', self.rec['transcription']['rule'])
        self.assertGreaterEqual(self.rec['scanAgreement']['share'], self.rec['scanAgreement']['gate'])
        self.assertEqual(self.rec['scanAgreement']['gate'], 0.95)
        self.assertIn('Bibliotheca Catholica edition', self.align['latin']['label'])

    def test_two_books_with_every_chapter_and_no_leaf_marks(self):
        a = self.la.index('*** START OF THE HOSTED TEXT: CUR DEUS HOMO ***')
        b = self.la.index('*** END OF THE HOSTED TEXT: CUR DEUS HOMO ***')
        body = self.la[a + 1:b]
        self.assertEqual([x for x in body if x.startswith('LIBER ')], ['LIBER PRIMUS', 'LIBER SECUNDUS'])
        self.assertEqual(len([x for x in body if pt.NUMERAL.fullmatch(x)]), 47)
        heads = self.align['heads']
        self.assertEqual(len(heads), 47)
        self.assertEqual(heads[min(heads, key=int)], 'I. Quaestio, de qua totum opus pendet.')
        listed = [b.split('. ', 1)[1] for b in body if re.match(r'\d+\. ', b)]
        for k, h in heads.items():  # each heading is a title from the printing's own list, above its chapter's first paragraph
            self.assertIn(h.split('. ', 1)[1], listed)
            self.assertRegex(self.la[int(k) - 1], r'^[IVXL]+\.$')
        self.assertNotIn('=== leaf', '\n'.join(self.la))
        # every word of the pinned transcription is in the reading text, in order (only headings were reset)
        words = lambda t: re.findall(r'[^\W\d_]+', t)
        self.assertEqual(words(pt.LEAF.sub(' ', self.src).replace('PRAEFATIO ANSELMI\nIN LIBRUM', 'PRAEFATIO ANSELMI IN LIBRUM')
                               .replace('LIBRI.\n', 'LIBRI\n')
                               .replace('ANSELMI\nLIBER PRIMUS\nCUR DEUS HOMO.', 'LIBER PRIMUS')
                               .replace('ANSELMI\nLIBER SECUNDUS\nCUR DEUS HOMO.', 'LIBER SECUNDUS')),
                         words('\n'.join(body[1:])))

    def test_shown_pairs_have_the_same_speaker_and_fit_or_are_short(self):
        en_who = lambda x: (pt.EN_SPEAKER.match(self.en[x]) or [None, None])[1]
        la_who = lambda y: (pt.LA_SPEAKER.match(self.la[y]) or [None, None])[1]
        self.assertGreater(len(self.align['pairs']), 440)
        self.assertLess(len(self.align.get('review', [])), 30)
        for e, l in self.align['pairs']:
            self.assertEqual((en_who(e[0]) or ' ')[0], (la_who(l[0]) or ' ')[0])
            le, ll = sum(len(self.en[x]) for x in e), sum(len(self.la[y]) for y in l)
            self.assertTrue(pt.DIALOGUE_RATIO[0] <= ll / le <= pt.DIALOGUE_RATIO[1] + 0.02 or max(le, ll) < pt.SHORT_TURN + 10,
                            (e, l))

    def test_only_cur_deus_homo_is_paired_in_this_volume(self):
        first = self.en.index("ANSELM'S CUR DEUS HOMO.")
        self.assertTrue(all(e[0] > first for e, _ in self.align['pairs']))


class OwnTranslation(unittest.TestCase):
    """A machine-assisted translation of ours beside its hosted original (docs/PROJECT-RULES.md, rule 13)."""
    EID, OID = 'cc-pl24-1845-isaiah-prologue-en-r2', 'cc-pl24-1845-isaiah-prologue'

    def setUp(self):
        import translation_checks
        self.tc = translation_checks
        self.align, self.en_raw, self.la_raw, self.en, self.la = load(self.EID)
        self.rec = json.loads((ROOT / 'data/sources' / (self.EID + '.json')).read_text())
        lib = json.loads((ROOT / 'data/library.json').read_text())
        self.work = next(w for w in lib['works'] if w['id'] == 'jerome-isaiah-prologue')

    def test_the_other_column_is_the_hosted_original_block_for_block(self):
        self.assertEqual(self.align['kind'], 'translation')
        self.assertEqual(self.align['latin']['path'], '/data/texts/%s.txt' % self.OID)
        self.assertFalse((ROOT / 'data/parallel/texts' / (self.EID + '-la.txt')).exists())
        self.assertEqual(len(self.align['pairs']), 8)
        self.assertNotIn('review', self.align)
        for (a,), (b,) in self.align['pairs']:
            self.assertNotIn('Translation:', self.en[a])  # header blocks are not paired
        self.assertIn('ignorance of the Scriptures is ignorance of Christ', self.en[self.align['pairs'][4][0][0]])
        self.assertIn('ignoratio Scripturarum, ignoratio Christi est', self.la[self.align['pairs'][4][1][0]])

    def test_label_credit_model_and_order(self):
        ids = [e['id'] for e in self.work['editions']]
        self.assertLess(ids.index(self.OID), ids.index(self.EID))  # the original is listed first
        e = self.work['editions'][ids.index(self.EID)]
        tr = self.rec['translation']
        self.assertEqual(self.rec['kind'], 'machine-translation')
        self.assertIsNone(tr['humanReview'])
        self.assertIn(self.tc.LABEL, self.en_raw.decode('utf-8'))
        self.assertTrue(e['note'].startswith(self.tc.LABEL))
        self.assertIn('machine-assisted, Claude Fable 5.2', e['editionCredit'])
        self.assertIn('Patrologia Latina, volume 24 (Paris, 1845)', e['editionCredit'])
        self.assertEqual(e['rightsBasis'], 'open-license')
        self.assertEqual(e['translation'], {'of': self.OID, 'model': 'Claude Fable 5.2', 'humanReviewed': False})
        self.assertEqual(tr['originalSha256'], hashlib.sha256(self.la_raw).hexdigest())
        js = (ROOT / 'scripts/library.js').read_text(encoding='utf-8')
        self.assertIn("var TR_LABEL='" + self.tc.LABEL + "';", js)

    def test_a_changed_numeral_or_a_dropped_block_fails_the_build(self):
        cfg = pt.EDITIONS[self.EID]
        with self.assertRaises(SystemExit):
            pt.build_translation(self.EID, cfg, self.en_raw.replace(b'(John V, 39)', b'(John V, 93)'))
        cut = self.en_raw.decode('utf-8').replace('\n\nIN EIGHTEEN BOOKS', '').encode('utf-8')
        with self.assertRaises(SystemExit):
            pt.build_translation(self.EID, cfg, cut)
        with self.assertRaises(SystemExit):  # an unreviewed translation without its label
            pt.build_translation(self.EID, cfg, self.en_raw.replace(b'not human-reviewed', b'reviewed'))


class ChapterPairing(unittest.TestCase):
    """The chapter pairing for own Latin with numbered chapters (Bernard on the Love of God waits on a passing text)."""
    LA = ('=== leaf 1 ===\nS. BERNARDI\nCAPUT I.\nQuare et quomodo\n1. ' + 'a' * 90 + '\n'
          'CAQUT II.\nTitulus\n1. ' + 'b' * 40 + '\n2. ' + 'c' * 60 + '\n=== leaf 2 ===\nCAPUTIII.\nNon sectum ' + 'd' * 80 + '\n')

    def test_chapters_are_taken_in_order_even_when_a_heading_is_misread(self):
        ch = pt.parse_chapters(self.LA)
        self.assertEqual([t for t, _ in ch], ['Quare et quomodo', 'Titulus', ''])
        self.assertEqual([len(s) for _, s in ch], [1, 2, 1])
        self.assertTrue(ch[2][1][0].startswith('Non sectum'))

    def test_groups_fit_the_length_rule_or_go_to_review(self):
        en = [[0], [1, 2], [3]]
        el = {0: 100, 1: 45, 2: 65, 3: 300}
        la = [[10], [11, 12], [13]]
        ll = {10: 95, 11: 44, 12: 63, 13: 90}
        shown, review = pt.pair_chapters(en, la, el.get, ll.get)
        self.assertEqual(shown, [[[0], [10]], [[1], [11]], [[2], [12]]])
        self.assertEqual(review, [[[3], [13], 0.3]])


class TranslationOriginalLanguage(unittest.TestCase):
    """The original shown beside a translation carries its own language code (it sets hyphenation and letter shapes in the reader)."""

    def test_codes(self):
        want = {'ia-lavieintellectue00sert-ne-r3-en': 'fr', 'ia-viedesaintraymon0000cons-ne-en': 'fr',
                'ia-lebienheureuxray00corm-ne-en': 'fr', 'ia-regoledellavitam00cheruoft-ne-en': 'it',
                'cc-pl24-1845-isaiah-prologue-en': 'la'}
        for eid, lang in want.items():
            p = ROOT / 'data/parallel' / (eid + '.json')
            if p.exists():
                self.assertEqual(json.loads(p.read_text())['latin']['lang'], lang, eid)

class SchroederCouncilsLatin(unittest.TestCase):
    """Our own Latin of the canons of councils 8 to 14 (Schroeder 1937), beside the English canon by canon."""
    def setUp(self):
        self.align, _, _, self.en, self.la = load('ia-disciplinarycouncils')
        self.rec = json.loads((ROOT / 'data/parallel/sources/bc-schroeder-canones-la.json').read_text())
        self.src = gzip.decompress((ROOT / 'data/parallel/sources/bc-schroeder-canones-la.txt.gz').read_bytes()).decode('utf-8')

    def test_pinned_original_matches_its_record_and_every_unknown_word_was_checked(self):
        import latin_gate
        self.assertEqual(self.rec['sha256'], hashlib.sha256(self.src.encode('utf-8')).hexdigest())
        self.assertEqual(self.rec['rightsBasis'], 'pd-nonrenewal')
        self.assertGreaterEqual(self.rec['readGate']['readRate'], self.rec['readGate']['gate'])
        self.assertEqual(latin_gate.unjoined(self.src), [])
        self.assertEqual(latin_gate.fragments(self.src, self.rec['verifiedForms']), {})
        words = set(latin_gate.fold(w) for w in latin_gate.WORD.findall(pt.LEAF.sub(' ', self.src)))
        self.assertTrue(set(latin_gate.fold(f) for f in self.rec['verifiedForms']) <= words)
        self.assertIn('keptAsPrinted', self.rec['transcription']['pageCheck'])

    def test_no_citation_to_the_corpus_iuris_and_no_footnote_text(self):
        for bad in ('(C.', 'X, De ', 'VIo,', 'Textus latinus', 'Mansi', '\u00b2', '\u00b3'):
            self.assertNotIn(bad, self.src)

    def test_canon_counts_and_series(self):
        la = pt.parse_canons(self.src, pt.EDITIONS['ia-disciplinarycouncils']['councils'])
        want = [[27], [22], [30], [27], [70], [17, 9], [31], [20], [7], [15], [1, 7, 18, 11, 1, 9, 5, 22]]  # councils 8 to 18, as printed
        self.assertEqual([[len(s[1]) for s in series] for _, series in la], want[:len(la)])
        self.assertEqual(self.align['latin']['councils'], len(la))

    def test_vienne_pairs_canon_by_canon_and_the_english_extras_stay_unpaired(self):
        if self.align['latin']['councils'] < 8:
            return
        pairs = {tuple(g[1]): g[0] for g in self.align['pairs']}
        def beside(latin_start):
            li = next(i for i, b in enumerate(self.la) if b.startswith(latin_start))
            return ' '.join(self.en[i] for i in pairs[(li,)])
        self.assertIn('Adhering firmly to the foundation', beside('1. Fidei catholicae fundamento'))
        self.assertIn('Grave complaints have come to us', beside('19. Gravis ad nos praelatorum'))
        # the English holds a second series of eighteen Clementine canons that Schroeder prints only in English
        self.assertTrue(any(not g[1] and self.en[g[0][0]].startswith('Abbots and other religious') for g in self.align['review']))

    def test_constance_and_basel_pair_by_the_number_the_english_prints(self):
        if self.align['latin']['councils'] < 10:
            return
        pairs = {tuple(g[1]): g[0] for g in self.align['pairs']}
        def beside(latin_start):
            li = next(i for i, b in enumerate(self.la) if b.startswith(latin_start))
            return ' '.join(self.en[i] for i in pairs[(li,)])
        self.assertIn('Wishing to remove what is derogatory', beside('1. Attendentes, quod a tempore'))
        self.assertIn('Since, in regard to the unions', beside('2. Uniones et incorporationes'))
        self.assertIn('Every cleric, whatever may be his status', beside('1. Quicumque clericus, cujuscumque status'))
        self.assertIn('Whoever, having a colored title', beside('6. Quicumque non violentus'))

    def test_lateran_v_keeps_its_bulls_and_pairs_only_what_the_english_has(self):
        if self.align['latin']['councils'] < 11:
            return
        for head in ('Ex Bulla \u201cApostolici regiminis', 'Ex Bulla "Supernae dispositionis arbitrio', 'Ex Bulla \u201cSupernae majestatis praesidio'):
            self.assertTrue(any(b.startswith(head) for b in self.la), head)
        pairs = {tuple(g[1]): g[0] for g in self.align['pairs']}
        li = next(i for i, b in enumerate(self.la) if b.startswith('Cum itaque diebus nostris'))
        self.assertIn('sower of cockle', ' '.join(self.en[i] for i in pairs[(li,)]))
        # the two bulls the English prints and Schroeder's Latin does not stay English-only
        for first in ('Inter sollicitudines', 'Dum intra mentis arcana'):
            self.assertFalse(any(b.startswith('Ex Bulla') and first in b for b in self.la))

    def test_known_canons_stand_beside_their_english(self):
        pairs = {tuple(g[1]): g[0] for g in self.align['pairs']}
        def beside(latin_start):
            li = next(i for i, b in enumerate(self.la) if b.startswith(latin_start))
            return ' '.join(self.en[i] for i in pairs[(li,)])
        self.assertIn('We firmly believe and openly confess', beside('1. Firmiter credimus'))
        self.assertIn('All the faithful of both sexes', beside('21. Omnis utriusque sexus'))
        self.assertIn('Schroeder', self.align['latin']['label'])

    def test_corrected_words_stay_corrected(self):
        self.assertIn(' esset ', self.src)
        self.assertNotIn(' esser ', self.src)
        self.assertNotIn(' cosdem ', self.src)
        self.assertIn('Omnia mihi licent', self.src)
