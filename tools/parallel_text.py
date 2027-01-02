#!/usr/bin/env python3
"""Parallel (side-by-side) texts: a hosted English edition paired with its Latin original.

The English TXT in data/texts/ is never touched. For each paired edition this tool:

  * keeps the Latin source's original bytes (gzip, deterministic) in data/parallel/sources/ with a record (URL, retrieval
    date, SHA-256, rights, the exact notice);
  * writes the Latin reading text, data/parallel/texts/<edition>-la.txt, in the same shape as the English TXT (header,
    START and END markers, one block per verse or section). Only editorial apparatus is left out of it, and each kind is
    named and counted in the alignment file; all of it stays in the pinned original;
  * writes the alignment file, data/parallel/<edition>.json: the English TXT's checksum, the Latin TXT's checksum and path,
    and groups [[english blocks], [latin blocks]]. It holds no body text.

Two kinds of pairing:

  verse    chapter and verse numbers pair the two texts exactly (Wisdom). Any difference in numbering needs an explicit entry
           in the edition's VMAP with a reason; none is guessed.
  section  the Latin's numbered sections are aligned to the English paragraphs by length (Gale and Church, 1993: both
           texts keep a steady ratio of lengths when they are the same passage; here Latin is 0.87 of the English, sd 0.05
           in the pairs that are certain). Groups that fit are shown; every other group is listed under "review" and is
           not shown, for a hand pass. The ratio check is evidence of a match, not proof.

  units    the Consolation of Philosophy: its prose sections and metres (Prosa and Metrum) run in the same order in the Latin
           and in the English, so the Nth Latin unit of a book is the Nth English unit. Verse units are one group each (James's
           verse runs longer than the Latin, so no length rule applies to them); prose units are cut into paragraph groups by the same length rule when every group fits, otherwise they stay whole.

  dialogue Cur Deus Homo: the Latin is our own transcription of a dated printing (a Bibliotheca Catholica edition). Its pinned
           original is the transcription as the home machine pushed it, and its record carries the forms checked on the page
           images; the build fails unless the text passes the Latin read gate (tools/latin_gate.py). The Latin is cut into
           one block per speaker's turn and aligned book by book to the English paragraphs by length. A group is shown only
           when its lengths fit and the speaker named at the head of each side is the same; the rest go to "review".

  facing   the Athanasian Creed: one printing sets the Latin and an English version in facing columns, verse by verse, and
           both are hosted editions of the same work. The Nth block of the English is shown beside the Nth block of the
           Latin, between the START and END lines of both files; the build fails unless the two have the same number of
           blocks and each pair opens with the same verse number. Nothing here is a translation of ours.

  python3 tools/parallel_text.py --pin-own ID FINAL.txt VERIFIED-FORMS.txt   # pin a new transcription into its record

`--check` (part of `npm run build`) fails if a checksum differs, the Latin TXT or the alignment is not exactly what the
pinned original and the English TXT yield, a block is in no group or two groups, or a shown group breaks its rule.

  python3 tools/parallel_text.py          # build
  python3 tools/parallel_text.py --check  # verify only
"""
import gzip, hashlib, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAR = ROOT / 'data/parallel'

# Length model for section alignment (measured on the 230 one-to-one pairs of the Confessions that are certain).
C_RATIO, S2 = 0.87, 2.9
SHOW_RATIO = (0.75, 1.0)  # a group is shown only when its Latin/English length ratio falls here
PEN = {(1, 1): 0.1, (2, 1): 2.4, (1, 2): 2.4, (2, 2): 4.5, (1, 0): 5, (0, 1): 5, (3, 1): 6, (1, 3): 6, (3, 2): 7, (2, 3): 7}

EDITIONS = {
    'ebible-dra-wisdom': {
        'kind': 'verse', 'work': 'book-of-wisdom-douay-rheims', 'usfm': 'sources/ebible-latVUC-45-WIS.usfm.gz',
        'en_heading': r'^Wisdom of Solomon (\d+)$', 'la_title': 'LIBER SAPIENTIÆ SOLOMONIS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org', 'la_chapter': 'SAPIENTIÆ SOLOMONIS',
        'vmap': {},  # (chapter, english verse) -> [(chapter, latin verse), ...]; none needed for Wisdom
    },
    'ebible-dra-ecclesiasticus-r2': {
        'kind': 'verse', 'work': 'ecclesiasticus-douay-rheims', 'usfm': 'sources/ebible-latVUC-46-SIR.usfm.gz',
        'en_heading': r'^Sirach (\d+)$', 'la_title': 'LIBER ECCLESIASTICI', 'la_chapter': 'ECCLESIASTICI',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'prologue_marker': 'Omnis sapientia a Domino Deo est',
        # Sirach 29: the Clementine text divides English verse 16 into two verses (16, 17), so its verses run one ahead
        # of the Douay-Rheims from 17 through 33, and English 34 is Latin 35.
        'vmap': dict([((29, 16), [(29, 16), (29, 17)])] + [((29, n), [(29, n + 1)]) for n in range(17, 35)]),
    },
    'ebible-dra-ruth': {
        'kind': 'verse', 'work': 'book-of-ruth-douay-rheims', 'usfm': 'sources/ebible-latVUC-09-RUT.usfm.gz',
        'en_heading': r'^Ruth (\d+)$', 'la_title': 'LIBER RUTH', 'la_chapter': 'RUTH',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-tobias': {
        'kind': 'verse', 'work': 'book-of-tobias-douay-rheims', 'usfm': 'sources/ebible-latVUC-41-TOB.usfm.gz',
        'en_heading': r'^Tobit (\d+)$', 'la_title': 'LIBER TOBIÆ', 'la_chapter': 'TOBIÆ',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
        # Tobias 7: the Douay-Rheims divides the Latin verse 3 into its verses 3 and 4 and joins the Latin 6 and 7 in its 7.
        'groups': [([(7, 3), (7, 4)], [(7, 3)]), ([(7, 5)], [(7, 4)]), ([(7, 6)], [(7, 5)]), ([(7, 7)], [(7, 6), (7, 7)])],
    },
    'ebible-dra-judith-r2': {
        'kind': 'verse', 'work': 'book-of-judith-douay-rheims', 'usfm': 'sources/ebible-latVUC-42-JDT.usfm.gz',
        'en_heading': r'^Judith (\d+)$', 'la_title': 'LIBER JUDITH', 'la_chapter': 'JUDITH',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        # Judith 4: the Douay-Rheims joins the Clementine verses 5 and 6 in its verse 5, so its verses 6 to 16 are the Latin 7 to 17.

        'vmap': dict([((4, 5), [(4, 5), (4, 6)])] + [((4, n), [(4, n + 1)]) for n in range(6, 17)]),
    },
    'ebible-dra-job-r2': {
        'kind': 'verse', 'work': 'book-of-job-douay-rheims', 'usfm': 'sources/ebible-latVUC-19-JOB.usfm.gz',
        'en_heading': r'^Job (\d+)$', 'la_title': 'LIBER JOB', 'la_chapter': 'JOB',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-proverbs-r2': {
        'kind': 'verse', 'work': 'book-of-proverbs-douay-rheims', 'usfm': 'sources/ebible-latVUC-21-PRO.usfm.gz',
        'en_heading': r'^Proverbs (\d+)$', 'la_title': 'LIBER PROVERBIORUM', 'la_chapter': 'PROVERBIORUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-ecclesiastes': {
        'kind': 'verse', 'work': 'ecclesiastes-douay-rheims', 'usfm': 'sources/ebible-latVUC-22-ECC.usfm.gz',
        'en_heading': r'^Ecclesiastes (\d+)$', 'la_title': 'LIBER ECCLESIASTES', 'la_chapter': 'ECCLESIASTES',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-canticle': {
        'kind': 'verse', 'work': 'canticle-of-canticles-douay-rheims', 'usfm': 'sources/ebible-latVUC-23-SNG.usfm.gz',
        'en_heading': r'^Song of Solomon (\d+)$', 'la_title': 'CANTICUM CANTICORUM', 'la_chapter': 'CANTICORUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-exodus-r2': {
        'kind': 'verse', 'work': 'book-of-exodus-douay-rheims', 'usfm': 'sources/ebible-latVUC-03-EXO.usfm.gz',
        'en_heading': r'^Exodus (\d+)$', 'la_title': 'LIBER EXODUS', 'la_chapter': 'EXODUS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-leviticus-r2': {
        'kind': 'verse', 'work': 'book-of-leviticus-douay-rheims', 'usfm': 'sources/ebible-latVUC-04-LEV.usfm.gz',
        'en_heading': r'^Leviticus (\d+)$', 'la_title': 'LIBER LEVITICUS', 'la_chapter': 'LEVITICUS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(6, 21), (6, 22)], [(6, 21), (6, 22)])],
        'vmap': {},
    },
    'ebible-dra-deuteronomy-r2': {
        'kind': 'verse', 'work': 'book-of-deuteronomy-douay-rheims', 'usfm': 'sources/ebible-latVUC-06-DEU.usfm.gz',
        'en_heading': r'^Deuteronomy (\d+)$', 'la_title': 'LIBER DEUTERONOMII', 'la_chapter': 'DEUTERONOMII',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-judges-r2': {
        'kind': 'verse', 'work': 'book-of-judges-douay-rheims', 'usfm': 'sources/ebible-latVUC-08-JDG.usfm.gz',
        'en_heading': r'^Judges (\d+)$', 'la_title': 'LIBER JUDICUM', 'la_chapter': 'JUDICUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-joel': {
        'kind': 'verse', 'work': 'prophecy-of-joel-douay-rheims', 'usfm': 'sources/ebible-latVUC-30-JOL.usfm.gz',
        'en_heading': r'^Joel (\d+)$', 'la_title': 'JOËL PROPHETA', 'la_chapter': 'JOËL',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-amos': {
        'kind': 'verse', 'work': 'prophecy-of-amos-douay-rheims', 'usfm': 'sources/ebible-latVUC-31-AMO.usfm.gz',
        'en_heading': r'^Amos (\d+)$', 'la_title': 'AMOS PROPHETA', 'la_chapter': 'AMOS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-abdias': {
        'kind': 'verse', 'work': 'prophecy-of-abdias-douay-rheims', 'usfm': 'sources/ebible-latVUC-32-OBA.usfm.gz',
        'en_heading': r'^Obadiah (\d+)$', 'la_title': 'ABDIAS PROPHETA', 'la_chapter': 'ABDIAS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-nahum': {
        'kind': 'verse', 'work': 'prophecy-of-nahum-douay-rheims', 'usfm': 'sources/ebible-latVUC-35-NAM.usfm.gz',
        'en_heading': r'^Nahum (\d+)$', 'la_title': 'NAHUM PROPHETA', 'la_chapter': 'NAHUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-habacuc': {
        'kind': 'verse', 'work': 'prophecy-of-habacuc-douay-rheims', 'usfm': 'sources/ebible-latVUC-36-HAB.usfm.gz',
        'en_heading': r'^Habakkuk (\d+)$', 'la_title': 'HABACUC PROPHETA', 'la_chapter': 'HABACUC',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-sophonias': {
        'kind': 'verse', 'work': 'prophecy-of-sophonias-douay-rheims', 'usfm': 'sources/ebible-latVUC-37-ZEP.usfm.gz',
        'en_heading': r'^Zephaniah (\d+)$', 'la_title': 'SOFONIAS PROPHETA', 'la_chapter': 'SOFONIAS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-malachias': {
        'kind': 'verse', 'work': 'prophecy-of-malachias-douay-rheims', 'usfm': 'sources/ebible-latVUC-40-MAL.usfm.gz',
        'en_heading': r'^Malachi (\d+)$', 'la_title': 'MALACHI PROPHETA', 'la_chapter': 'MALACHI',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(1, 6), (1, 7)], [(1, 6), (1, 7)])],
        'vmap': {},
    },
    'ebible-dra-osee-r2': {
        'kind': 'verse', 'work': 'prophecy-of-osee-douay-rheims', 'usfm': 'sources/ebible-latVUC-29-HOS.usfm.gz',
        'en_heading': r'^Hosea (\d+)$', 'la_title': 'OSEE PROPHETA', 'la_chapter': 'OSEE',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-jonas': {
        'kind': 'verse', 'work': 'prophecy-of-jonas-douay-rheims', 'usfm': 'sources/ebible-latVUC-33-JON.usfm.gz',
        'en_heading': r'^Jonah (\d+)$', 'la_title': 'JONAS PROPHETA', 'la_chapter': 'JONAS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-micheas': {
        'kind': 'verse', 'work': 'prophecy-of-micheas-douay-rheims', 'usfm': 'sources/ebible-latVUC-34-MIC.usfm.gz',
        'en_heading': r'^Micah (\d+)$', 'la_title': 'MICHA PROPHETA', 'la_chapter': 'MICHA',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-aggeus': {
        'kind': 'verse', 'work': 'prophecy-of-aggeus-douay-rheims', 'usfm': 'sources/ebible-latVUC-38-HAG.usfm.gz',
        'en_heading': r'^Haggai (\d+)$', 'la_title': 'AGGÆI PROPHETÆ', 'la_chapter': 'AGGÆUS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-zacharias-r2': {
        'kind': 'verse', 'work': 'prophecy-of-zacharias-douay-rheims', 'usfm': 'sources/ebible-latVUC-39-ZEC.usfm.gz',
        'en_heading': r'^Zechariah (\d+)$', 'la_title': 'ZACCHARIAS PROPHETA', 'la_chapter': 'ZACHARIAS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-lamentations': {
        'kind': 'verse', 'work': 'lamentations-of-jeremias-douay-rheims', 'usfm': 'sources/ebible-latVUC-26-LAM.usfm.gz',
        'en_heading': r'^Lamentations (\d+)$', 'la_title': 'LAMENTATIONES', 'la_chapter': 'LAMENTATIONES',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'prologue_marker': 'Aleph Quomodo sedet',
        'vmap': {},
    },
    'ebible-dra-daniel-r2': {
        'kind': 'verse', 'work': 'prophecy-of-daniel-douay-rheims', 'usfm': 'sources/ebible-latVUC-28-DAN.usfm.gz',
        'en_heading': r'^Daniel (\d+)$', 'la_title': 'DANIHELIS PROPHETÆ', 'la_chapter': 'DANIEL',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-isaias-r2': {
        'kind': 'verse', 'work': 'prophecy-of-isaias-douay-rheims', 'usfm': 'sources/ebible-latVUC-24-ISA.usfm.gz',
        'en_heading': r'^Isaiah (\d+)$', 'la_title': 'ISAIÆ PROPHETA', 'la_chapter': 'ISAIAS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(45, 23), (45, 24)], [(45, 23)]), ([(45, 25)], [(45, 24)]), ([(45, 26)], [(45, 25)]),
                   ([(46, 11)], [(46, 11), (46, 12)]), ([(46, 12)], [(46, 13)])],
        'vmap': {},
    },
    'ebible-dra-jeremias-r2': {
        'kind': 'verse', 'work': 'prophecy-of-jeremias-douay-rheims', 'usfm': 'sources/ebible-latVUC-25-JER.usfm.gz',
        'en_heading': r'^Jeremiah (\d+)$', 'la_title': 'JEREMIÆ PROPHETA', 'la_chapter': 'JEREMIAS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-baruch': {
        'kind': 'verse', 'work': 'prophecy-of-baruch-douay-rheims', 'usfm': 'sources/ebible-latVUC-47-BAR.usfm.gz',
        'en_heading': r'^Baruch (\d+)$', 'la_title': 'BARUCH', 'la_chapter': 'BARUCH',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-kings-1-r2': {
        'kind': 'verse', 'work': 'first-book-of-kings-douay-rheims', 'usfm': 'sources/ebible-latVUC-10-1SA.usfm.gz',
        'en_heading': r'^1 Samuel (\d+)$', 'la_title': 'I SAMUELIS', 'la_chapter': 'I SAMUELIS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(24, 14), (24, 15)], [(24, 14), (24, 15)])],
        'vmap': {},
    },
    'ebible-dra-kings-2-r2': {
        'kind': 'verse', 'work': 'second-book-of-kings-douay-rheims', 'usfm': 'sources/ebible-latVUC-11-2SA.usfm.gz',
        'en_heading': r'^2 Samuel (\d+)$', 'la_title': 'II SAMUELIS', 'la_chapter': 'II SAMUELIS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-kings-3-r2': {
        'kind': 'verse', 'work': 'third-book-of-kings-douay-rheims', 'usfm': 'sources/ebible-latVUC-12-1KI.usfm.gz',
        'en_heading': r'^1 Kings (\d+)$', 'la_title': 'I REGUM', 'la_chapter': 'I REGUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-kings-4-r2': {
        'kind': 'verse', 'work': 'fourth-book-of-kings-douay-rheims', 'usfm': 'sources/ebible-latVUC-13-2KI.usfm.gz',
        'en_heading': r'^2 Kings (\d+)$', 'la_title': 'II REGUM', 'la_chapter': 'II REGUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-paralipomenon-2-r2': {
        'kind': 'verse', 'work': 'second-book-of-paralipomenon-douay-rheims', 'usfm': 'sources/ebible-latVUC-15-2CH.usfm.gz',
        'en_heading': r'^2 Chronicles (\d+)$', 'la_title': 'II PARALIPOMENON', 'la_chapter': 'II PARALIPOMENON',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-esther-r2': {
        'kind': 'verse', 'work': 'book-of-esther-douay-rheims', 'usfm': 'sources/ebible-latVUC-18-EST.usfm.gz',
        'en_heading': r'^Esther (\d+)$', 'la_title': 'ESTHER', 'la_chapter': 'ESTHER',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-machabees-1': {
        'kind': 'verse', 'work': 'first-book-of-machabees-douay-rheims', 'usfm': 'sources/ebible-latVUC-52-1MA.usfm.gz',
        'en_heading': r'^1 Maccabees (\d+)$', 'la_title': 'PRIMUS MACCHABEORUM', 'la_chapter': 'I MACCHABEORUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-machabees-2-r2': {
        'kind': 'verse', 'work': 'second-book-of-machabees-douay-rheims', 'usfm': 'sources/ebible-latVUC-53-2MA.usfm.gz',
        'en_heading': r'^2 Maccabees (\d+)$', 'la_title': 'MACCHABEORUM SECUNDUS', 'la_chapter': 'II MACCHABEORUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-genesis': {
        'kind': 'verse', 'work': 'book-of-genesis-douay-rheims', 'usfm': 'sources/ebible-latVUC-02-GEN.usfm.gz',
        'en_heading': r'^Genesis (\d+)$', 'la_title': 'GENESIS', 'la_chapter': 'GENESIS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(5, 31), (5, 32)], [(5, 31)]), ([(7, 2), (7, 3)], [(7, 2), (7, 3)])],
        'vmap': {},
    },
    'ebible-dra-numbers-r2': {
        'kind': 'verse', 'work': 'book-of-numbers-douay-rheims', 'usfm': 'sources/ebible-latVUC-05-NUM.usfm.gz',
        'en_heading': r'^Numbers (\d+)$', 'la_title': 'LIBER NUMERI', 'la_chapter': 'LIBER NUMERI',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(4, 4), (4, 5)], [(4, 4), (4, 5)])],
        'vmap': {},
    },
    'ebible-dra-josue-r2': {
        'kind': 'verse', 'work': 'book-of-josue-douay-rheims', 'usfm': 'sources/ebible-latVUC-07-JOS.usfm.gz',
        'en_heading': r'^Joshua (\d+)$', 'la_title': 'IOSUE', 'la_chapter': 'IOSUE',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-paralipomenon-1-r2': {
        'kind': 'verse', 'work': 'first-book-of-paralipomenon-douay-rheims', 'usfm': 'sources/ebible-latVUC-14-1CH.usfm.gz',
        'en_heading': r'^1 Chronicles (\d+)$', 'la_title': 'I PARALIPOMENON', 'la_chapter': 'I PARALIPOMENON',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-esdras-1-r2': {
        'kind': 'verse', 'work': 'first-book-of-esdras-douay-rheims', 'usfm': 'sources/ebible-latVUC-16-EZR.usfm.gz',
        'en_heading': r'^Ezra (\d+)$', 'la_title': 'ESDRÆ', 'la_chapter': 'ESDRÆ',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-nehemias-r2': {
        'kind': 'verse', 'work': 'second-book-of-esdras-douay-rheims', 'usfm': 'sources/ebible-latVUC-17-NEH.usfm.gz',
        'en_heading': r'^Nehemiah (\d+)$', 'la_title': 'NEHEMIÆ', 'la_chapter': 'NEHEMIÆ',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-matthew-r2': {
        'kind': 'verse', 'work': 'gospel-of-matthew-douay-rheims', 'usfm': 'sources/ebible-latVUC-70-MAT.usfm.gz',
        'en_heading': r'^Matthew (\d+)$', 'la_title': 'MATTHEUM', 'la_chapter': 'MATTHEUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(1, 5), (1, 6)], [(1, 5), (1, 6)]),
                   ([(16, 3), (16, 4)], [(16, 3), (16, 4)])],
        'vmap': {},
    },
    'ebible-dra-mark-r2': {
        'kind': 'verse', 'work': 'gospel-of-mark-douay-rheims', 'usfm': 'sources/ebible-latVUC-71-MRK.usfm.gz',
        'en_heading': r'^Mark (\d+)$', 'la_title': 'MARCUM', 'la_chapter': 'MARCUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-luke-r2': {
        'kind': 'verse', 'work': 'gospel-of-luke-douay-rheims', 'usfm': 'sources/ebible-latVUC-72-LUK.usfm.gz',
        'en_heading': r'^Luke (\d+)$', 'la_title': 'LUCAM', 'la_chapter': 'LUCAM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-john': {
        'kind': 'verse', 'work': 'gospel-of-john-douay-rheims', 'usfm': 'sources/ebible-latVUC-73-JHN.usfm.gz',
        'en_heading': r'^John (\d+)$', 'la_title': 'IOHANNEM', 'la_chapter': 'IOHANNEM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(11, 56), (11, 57)], [(11, 56)])],
        'vmap': {},
    },
    'ebible-dra-acts-r2': {
        'kind': 'verse', 'work': 'acts-douay-rheims', 'usfm': 'sources/ebible-latVUC-74-ACT.usfm.gz',
        'en_heading': r'^Acts (\d+)$', 'la_title': 'ACTUUM APOSTOLORUM', 'la_chapter': 'ACTUUM APOSTOLORUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(8, 7), (8, 8)], [(8, 7)]),
                   ([(8, 9)], [(8, 8), (8, 9)])],
        'vmap': {},
    },
    'ebible-dra-romans': {
        'kind': 'verse', 'work': 'romans-douay-rheims', 'usfm': 'sources/ebible-latVUC-75-ROM.usfm.gz',
        'en_heading': r'^Romans (\d+)$', 'la_title': 'ROMANOS', 'la_chapter': 'ROMANOS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-corinthians-1': {
        'kind': 'verse', 'work': 'corinthians-1-douay-rheims', 'usfm': 'sources/ebible-latVUC-76-1CO.usfm.gz',
        'en_heading': r'^1 Corinthians (\d+)$', 'la_title': 'CORINTHIOS I', 'la_chapter': 'CORINTHIOS I',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-corinthians-2-r2': {
        'kind': 'verse', 'work': 'corinthians-2-douay-rheims', 'usfm': 'sources/ebible-latVUC-77-2CO.usfm.gz',
        'en_heading': r'^2 Corinthians (\d+)$', 'la_title': 'CORINTHIOS II', 'la_chapter': 'CORINTHIOS II',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(1, 23), (1, 24)], [(1, 23)])],
        'vmap': {},
    },
    'ebible-dra-ephesians': {
        'kind': 'verse', 'work': 'ephesians-douay-rheims', 'usfm': 'sources/ebible-latVUC-79-EPH.usfm.gz',
        'en_heading': r'^Ephesians (\d+)$', 'la_title': 'EPHESIOS', 'la_chapter': 'EPHESIOS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-philippians': {
        'kind': 'verse', 'work': 'philippians-douay-rheims', 'usfm': 'sources/ebible-latVUC-80-PHP.usfm.gz',
        'en_heading': r'^Philippians (\d+)$', 'la_title': 'PHILIPPENSES', 'la_chapter': 'PHILIPPENSES',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-colossians': {
        'kind': 'verse', 'work': 'colossians-douay-rheims', 'usfm': 'sources/ebible-latVUC-81-COL.usfm.gz',
        'en_heading': r'^Colossians (\d+)$', 'la_title': 'COLOSSENES', 'la_chapter': 'COLOSSENES',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-thessalonians-1': {
        'kind': 'verse', 'work': 'thessalonians-1-douay-rheims', 'usfm': 'sources/ebible-latVUC-82-1TH.usfm.gz',
        'en_heading': r'^1 Thessalonians (\d+)$', 'la_title': 'THESSALONICENSES I', 'la_chapter': 'THESSALONICENSES I',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(4, 11)], [(4, 11), (4, 12)]),
                   ([(4, 12)], [(4, 13)]),
                   ([(4, 13)], [(4, 14)]),
                   ([(4, 14)], [(4, 15)]),
                   ([(4, 15)], [(4, 16)]),
                   ([(4, 16)], [(4, 17)]),
                   ([(4, 17)], [(4, 18)])],
        'vmap': {},
    },
    'ebible-dra-thessalonians-2': {
        'kind': 'verse', 'work': 'thessalonians-2-douay-rheims', 'usfm': 'sources/ebible-latVUC-83-2TH.usfm.gz',
        'en_heading': r'^2 Thessalonians (\d+)$', 'la_title': 'THESSALONICENSES II', 'la_chapter': 'THESSALONICENSES II',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(2, 10)], [(2, 10), (2, 11)]),
                   ([(2, 11)], [(2, 12)]),
                   ([(2, 12)], [(2, 13)]),
                   ([(2, 13)], [(2, 14)]),
                   ([(2, 14)], [(2, 15)]),
                   ([(2, 15)], [(2, 16)]),
                   ([(2, 16)], [(2, 17)])],
        'vmap': {},
    },
    'ebible-dra-timothy-2': {
        'kind': 'verse', 'work': 'timothy-2-douay-rheims', 'usfm': 'sources/ebible-latVUC-85-2TI.usfm.gz',
        'en_heading': r'^2 Timothy (\d+)$', 'la_title': 'TIMOTHEUM II', 'la_chapter': 'TIMOTHEUM II',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-titus': {
        'kind': 'verse', 'work': 'titus-douay-rheims', 'usfm': 'sources/ebible-latVUC-86-TIT.usfm.gz',
        'en_heading': r'^Titus (\d+)$', 'la_title': 'TITUM', 'la_chapter': 'TITUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-hebrews-r2': {
        'kind': 'verse', 'work': 'hebrews-douay-rheims', 'usfm': 'sources/ebible-latVUC-88-HEB.usfm.gz',
        'en_heading': r'^Hebrews (\d+)$', 'la_title': 'HEBRÆOS', 'la_chapter': 'HEBRÆOS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-james': {
        'kind': 'verse', 'work': 'james-douay-rheims', 'usfm': 'sources/ebible-latVUC-89-JAS.usfm.gz',
        'en_heading': r'^James (\d+)$', 'la_title': 'IACOBI', 'la_chapter': 'IACOBI',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-peter-1': {
        'kind': 'verse', 'work': 'peter-1-douay-rheims', 'usfm': 'sources/ebible-latVUC-90-1PE.usfm.gz',
        'en_heading': r'^1 Peter (\d+)$', 'la_title': 'PETRI I', 'la_chapter': 'PETRI I',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-john-1': {
        'kind': 'verse', 'work': 'john-1-douay-rheims', 'usfm': 'sources/ebible-latVUC-92-1JN.usfm.gz',
        'en_heading': r'^1 John (\d+)$', 'la_title': 'IOHANNIS I', 'la_chapter': 'IOHANNIS I',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-john-3': {
        'kind': 'verse', 'work': 'john-3-douay-rheims', 'usfm': 'sources/ebible-latVUC-94-3JN.usfm.gz',
        'en_heading': r'^3 John (\d+)$', 'la_title': 'IOHANNIS III', 'la_chapter': 'IOHANNIS III',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-jude': {
        'kind': 'verse', 'work': 'jude-douay-rheims', 'usfm': 'sources/ebible-latVUC-95-JUD.usfm.gz',
        'en_heading': r'^Jude (\d+)$', 'la_title': 'IUDÆ', 'la_chapter': 'IUDÆ',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-apocalypse-r2': {
        'kind': 'verse', 'work': 'apocalypse-douay-rheims', 'usfm': 'sources/ebible-latVUC-96-REV.usfm.gz',
        'en_heading': r'^Revelation (\d+)$', 'la_title': 'APOCALYPSIS', 'la_chapter': 'APOCALYPSIS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-ezechiel-r2': {
        'kind': 'verse', 'work': 'prophecy-of-ezechiel-douay-rheims', 'usfm': 'sources/ebible-latVUC-27-EZK.usfm.gz',
        'en_heading': r'^Ezekiel (\d+)$', 'la_title': 'HIEZECHIELIS PROPHETÆ', 'la_chapter': 'HIEZECHIELIS PROPHETÆ',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-galatians': {
        'kind': 'verse', 'work': 'galatians-douay-rheims', 'usfm': 'sources/ebible-latVUC-78-GAL.usfm.gz',
        'en_heading': r'^Galatians (\d+)$', 'la_title': 'GALATAS', 'la_chapter': 'GALATAS',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-timothy-1': {
        'kind': 'verse', 'work': 'timothy-1-douay-rheims', 'usfm': 'sources/ebible-latVUC-84-1TI.usfm.gz',
        'en_heading': r'^1 Timothy (\d+)$', 'la_title': 'TIMOTHEUM I', 'la_chapter': 'TIMOTHEUM I',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-philemon': {
        'kind': 'verse', 'work': 'philemon-douay-rheims', 'usfm': 'sources/ebible-latVUC-87-PHM.usfm.gz',
        'en_heading': r'^Philemon (\d+)$', 'la_title': 'PHILEMONEM', 'la_chapter': 'PHILEMONEM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-peter-2': {
        'kind': 'verse', 'work': 'peter-2-douay-rheims', 'usfm': 'sources/ebible-latVUC-91-2PE.usfm.gz',
        'en_heading': r'^2 Peter (\d+)$', 'la_title': 'PETRI II', 'la_chapter': 'PETRI II',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-john-2': {
        'kind': 'verse', 'work': 'john-2-douay-rheims', 'usfm': 'sources/ebible-latVUC-93-2JN.usfm.gz',
        'en_heading': r'^2 John (\d+)$', 'la_title': 'IOHANNIS II', 'la_chapter': 'IOHANNIS II',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'vmap': {},
    },
    'ebible-dra-psalms-r3': {
        'kind': 'verse', 'work': 'book-of-psalms-douay-rheims', 'usfm': 'sources/ebible-latVUC-20-PSA.usfm.gz',
        'en_heading': r'^Psalms (\d+)$', 'la_title': 'PSALMORUM', 'la_chapter': 'PSALMORUM',
        'la_label': 'Clementine Vulgate (1598), Latin text from eBible.org',
        'groups': [([(15, 10), (15, 11)], [(15, 10)]), ([(19, 9)], [(19, 9), (19, 10)]),
                   ([(42, 4), (42, 5), (42, 6)], [(42, 4), (42, 5)]), ([(125, 6), (125, 7)], [(125, 6)]),
                   ([(135, 26), (135, 27)], [(135, 26)])],
        'vmap': {},
    },
    'pg-14328-r2': {
        'kind': 'units', 'work': 'consolation-philosophy', 'source': 'sources/pg-13316.txt.gz',
        'la_label': 'Loeb Classical Library text, Stewart and Rand, 1918',
    },
    'ia-stanselmeproslog00anseuoft-r3': {
        'kind': 'dialogue', 'work': 'anselm-proslogium-monologium-cur-deus-homo',
        'source': 'sources/bc-anselm-cur-deus-homo-la.txt.gz',
        'la_label': 'Bibliotheca Catholica edition, transcribed from the Fritzsche printing, Zurich, 1886',
    },
    'ia-saintbernardlove00bernuoft-r2': {
        'kind': 'chapters', 'work': 'bernard-on-the-love-of-god',
        'source': 'sources/bc-bernard-de-diligendo-deo-la.txt.gz',
        'la_label': 'Bibliotheca Catholica edition, transcribed from Migne, Patrologia Latina, volume 182, Paris',
        'englishChapters': 11, 'latinChapters': 15, 'englishEnd': 'FRAGMENTS',
        'latinTitle': 'S. BERNARDI ABBATIS\nDE DILIGENDO DEO\nLIBER SEU TRACTATUS',
        'markTitle': 'DE DILIGENDO DEO',
        'note': ("Latin original of On the Love of God (De diligendo Deo). A Bibliotheca Catholica edition, transcribed from Migne's "
                 "Patrologia Latina, volume 182, from the scan at %s. The text was read from the page images by character recognition, "
                 "and doubtful words were checked against the page image; the record of that work, with its known faults, is "
                 "data/parallel/sources/%s.json. Left out of this reading text: the editor's admonitions and notes, the running heads, "
                 "and the page numbers. The printing's chapter headings run CAPUT I. to CAPUT XV.; the English translation has the first "
                 "eleven chapters. About one word in a hundred is still misread or not yet checked against the page, mostly in the "
                 "Scripture references; these will be corrected in a later edition. Public domain.")},
    'ia-disciplinarycouncils': {
        'kind': 'canons', 'work': 'disciplinary-decrees-of-the-general-councils',
        'source': 'sources/bc-schroeder-canones-la.txt.gz', 'firstCouncil': 8,
        'la_label': 'Schroeder, Disciplinary Decrees of the General Councils, "Canones Conciliorum" (Herder, 1937)',
        'councils': [{'n': 8, 'ratio': (1.0, 12.0)}, {'n': 9}, {'n': 10}, {'n': 11}, {'n': 12}, {'n': 13, 'seriesHeading': 'SERIES SECUNDA'}, {'n': 14}, {'n': 15}, {'n': 16, 'sequence': True}, {'n': 17, 'sequence': True}, {'n': 18, 'sequence': True}],
        'latinTitle': 'CANONES CONCILIORUM',
        'markTitle': 'CANONES CONCILIORUM',
        'note': ("Latin originals of the canons of the Eighth to the Eighteenth General Councils (Constantinople IV to Lateran V), "
                 "a Bibliotheca Catholica edition transcribed from the \"Canones Conciliorum\" printed at the back of Schroeder's "
                 "Disciplinary Decrees of the General Councils (Herder, 1937), from the scan at %s. The text was read from the page "
                 "images by three character-recognition engines, and doubtful words were settled on the page image; the record of that "
                 "work, with its known faults, is data/parallel/sources/%s.json. Left out of this reading text: the footnotes, the "
                 "page numbers and running heads, and the references to the Corpus Iuris Canonici that close many canons. The English "
                 "of the Eighth Council is a summary of each canon, so its Latin is longer. Every word the Latin lists did not know was "
                 "checked against the page image; a few misprints of the printing are kept as printed and named in the record. "
                 "Public domain.")},
    'pg-3296': {
        'kind': 'section', 'work': 'confessions', 'source': 'sources/bc-augustine-confessions-la.txt.gz', 'own': True,
        'la_label': 'Du Bois and Pusey, Oxford, 1838',
    },
    # Our own machine-assisted translation (docs/PROJECT-RULES.md, rule 13): the hosted English edition is the translation and
    # the "Latin" side is the hosted original itself, block for block.
    'cc-pl24-1845-isaiah-prologue-en-r2': {
        'kind': 'translation', 'work': 'jerome-isaiah-prologue', 'original': 'cc-pl24-1845-isaiah-prologue', 'lang': 'la',
        'la_label': 'Migne, Patrologia Latina, volume 24, Paris, 1845',
    },
    'ia-lavieintellectue00sert-ne-r4-en': {
        'kind': 'translation', 'work': 'la-vie-intellectuelle-sertillanges', 'original': 'ia-lavieintellectue00sert-ne-r4', 'lang': 'fr',
        'la_label': 'Éditions de la Revue des Jeunes, Paris, 1921',
    },
    'ia-regoledellavitam00cheruoft-ne-en-r2': {
        'kind': 'translation', 'work': 'regole-della-vita-matrimoniale', 'original': 'ia-regoledellavitam00cheruoft-ne', 'lang': 'it',
        'la_label': 'Fava e Garagnani, Bologna, 1888',
    },
    'ia-viedesaintraymon0000cons-ne-en': {
        'kind': 'translation', 'work': 'vie-de-saint-raymond-de-pennafort', 'original': 'ia-viedesaintraymon0000cons-ne', 'lang': 'fr',
        'la_label': 'Gaume et Cie, Paris, 1888',
    },
    'hab-413-theol-2f-de-pace-fidei-ne-en': {
        'kind': 'translation', 'work': 'cusa-de-pace-fidei', 'original': 'hab-413-theol-2f-de-pace-fidei-ne', 'lang': 'la',
        'la_label': 'Basel, 1565',
    },
    'mdz-bsb11207929-ne-en-r2': {
        'kind': 'translation', 'work': 'cornaeus-ens-rationis', 'original': 'mdz-bsb11207929-ne', 'lang': 'la',
        'la_label': 'Job Hertz, 1659',
    },
    'ia-lebienheureuxray00corm-ne-en': {
        'kind': 'translation', 'work': 'le-bienheureux-raymond-de-capoue', 'original': 'ia-lebienheureuxray00corm-ne', 'lang': 'fr',
        'la_label': 'Imprimerie Vaticane, Rome, 1899',
    },
    'ia-bub_gb_Y29JAAAAMAAJ-ne-en': {
        'kind': 'translation', 'work': 'lettere-giovanni-dalle-celle', 'original': 'ia-bub_gb_Y29JAAAAMAAJ-ne', 'lang': 'it',
        'la_label': 'Tipografia dei classici sacri, Roma, 1845',
    },
    'ia-disciplinadeglis00cava-ne-en': {
        'kind': 'translation', 'work': 'disciplina-degli-spirituali', 'original': 'ia-disciplinadeglis00cava-ne', 'lang': 'it',
        'la_label': 'Giovanni Silvestri, Milan, 1838',
    },
    # A printing with the original and an English version in facing columns, both hosted (January 2, 2027).
    'schaff-creeds2-athanasian-en': {
        'kind': 'facing', 'work': 'athanasian-creed', 'original': 'schaff-creeds2-athanasian-la', 'lang': 'la',
        'la_label': 'Schaff, The Creeds of Christendom, volume II, New York, 1878',
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def blocks(raw):
    """Same as splitText() in scripts/library.js: blank-line blocks, trimmed, empties dropped."""
    return [p.strip() for p in re.split(r'\n\s*\n', raw.replace('\r', '')) if p.strip()]


# ---------------------------------------------------------------- verse pairing (Wisdom)

def latin_verses(usfm):
    """(chapter, verse) -> text, plus counts of what was left out."""
    chapter, out, notes, brackets = None, {}, 0, 0
    usfm = re.sub(r'\r?\n(?!\\)', ' ', usfm)  # a line with no marker continues the line before it (a footnote that wraps, Job 1:1)
    for line in usfm.splitlines():
        m = re.match(r'\\c (\d+)', line)
        if m:
            chapter = int(m.group(1))
            continue
        m = re.match(r'\\v (\d+) (.*)$', line)
        if not m:
            continue
        text = m.group(2)
        text, n = re.subn(r'\\f .*?\\f\*', '', text)
        notes += n
        text = re.sub(r'\\it\*\s*', ' ', re.sub(r'\\it\s+', '', text))  # italic marks (a title word such as "Prologus" or a Hebrew letter name) end in a space, not run into the next word
        brackets += text.count('[') + text.count(']')
        text = re.sub(r'[\[\]]', '', text)
        out[(chapter, int(m.group(1)))] = re.sub(r'\s+', ' ', text).strip()
    return out, notes, brackets


def english_verses(raw, heading_re):
    chapter, out = None, {}
    for i, b in enumerate(blocks(raw)):
        h = re.match(heading_re, b)
        if h:
            chapter = int(h.group(1))
            continue
        m = re.match(r'(\d+) \S', b)
        if m and chapter:
            key = (chapter, int(m.group(1)))
            if key in out:
                raise SystemExit('English verse repeated: %s:%s' % key)
            out[key] = i
    return out


def build_verse(eid, cfg, en_raw):
    usfm = gzip.decompress((PAR / cfg['usfm']).read_bytes())
    rec = json.loads((PAR / cfg['usfm'].replace('.usfm.gz', '.json')).read_text())
    if rec['sha256'] != sha(usfm):
        raise SystemExit('%s: pinned original does not match its record' % eid)
    verses, notes, brackets = latin_verses(usfm.decode('utf-8-sig'))
    prologue = None
    if cfg.get('prologue_marker'):  # the Vulgate prologue is run into verse 1; it has no English pair
        t = verses[(1, 1)]
        at = t.index(cfg['prologue_marker'])
        prologue, verses[(1, 1)] = t[:at].strip(), t[at:].strip()
    en = english_verses(en_raw.decode('utf-8-sig'), cfg['en_heading'])
    lines = [cfg['la_title'], '',
             'Latin original of the Douay-Rheims book (Clementine Vulgate)', '',
             'Source: %s (%s), reproduced below with its own notices. Glossa Ordinaria footnotes and the brackets around the '
             'passages they comment on are left out of the reading text; both remain in the pinned original '
             '(data/parallel/sources/). No words were changed.%s %s' % (rec['sourceName'], rec['sourcePage'],
                                                       ' The Vulgate prologue, which has no English pair, stands first and is not paired.' if cfg.get('prologue_marker') else '',
                                                       rec['sourceNotice']), '',
             '*** START OF THE HOSTED TEXT: %s ***' % cfg['la_title'], cfg['la_title'], '']
    if prologue:
        lines += [prologue, '']
    cur = None
    for (c, v), t in sorted(verses.items()):
        if c != cur:
            cur = c
            lines += ['%s %d' % (cfg['la_chapter'], c), '']
        lines += ['%d %s' % (v, t), '']
    lines += ['*** END OF THE HOSTED TEXT: %s ***' % cfg['la_title'], '']
    txt = '\n'.join(lines)
    order = [i for i, b in enumerate(blocks(txt)) if re.match(r'\d+ \S', b)]
    if len(order) != len(verses):
        raise SystemExit('%s: Latin verse blocks do not match the verse count' % eid)
    idx = dict(zip(sorted(verses), order))
    vmap, used, groups, refs = cfg['vmap'], set(), [], []
    # 'groups': explicit groups of English verses with the Latin verses they translate, where the English divides the
    # verses differently from the Latin in a way a one-to-one map cannot say (Tobias 7: its verses 3 and 4 are the Latin 3)
    first = {tuple(e[0]): (e, l) for e, l in cfg.get('groups', [])}
    skipped = {tuple(k) for e, _ in cfg.get('groups', []) for k in e[1:]}
    for key, eb in sorted(en.items()):
        if key in skipped:
            continue
        if key in first:
            eks, lks = first[key]
            for lkey in map(tuple, lks):
                if lkey not in idx or lkey in used:
                    raise SystemExit('Latin verse missing or used twice: %d:%d' % lkey)
                used.add(lkey)
            groups.append([[en[tuple(k)] for k in eks], [idx[tuple(k)] for k in lks]])
            refs.append(list(key))
            continue
        lkeys = [tuple(k) for k in vmap.get(key, [key])]
        for lkey in lkeys:
            if lkey not in idx:
                raise SystemExit('No Latin verse for English %d:%d' % key)
            if lkey in used:
                raise SystemExit('Latin verse used twice: %d:%d' % lkey)
            used.add(lkey)
        groups.append([[eb], [idx[k] for k in lkeys]])
        refs.append(list(key))
    if set(idx) - used:
        raise SystemExit('Latin verses with no English pair: %s' % sorted(set(idx) - used)[:10])
    left = {'glossaNotesLeftOut': notes, 'bracketsLeftOut': brackets}
    return txt, rec, groups, [], refs, left


# ---------------------------------------------------------------- section pairing (Confessions)

def cost(le, ll):
    if le == 0 and ll == 0:
        return 0.0
    d = (ll - le * C_RATIO) / math.sqrt(max(le, ll / C_RATIO, 1) * S2)
    return d * d / 2


def align(E, L, extra=None):
    """Monotone alignment of two lists of lengths; returns [(english indexes, latin indexes)].

    extra(i, ni, j, nj), when given, adds a cost to the group of English i..ni-1 and Latin j..nj-1."""
    n, m, INF = len(E), len(L), 1e18
    pe, pl = [0], [0]
    for x in E:
        pe.append(pe[-1] + x)
    for x in L:
        pl.append(pl[-1] + x)
    D = [[INF] * (m + 1) for _ in range(n + 1)]
    B = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0.0
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] >= INF:
                continue
            for (a, b), pen in PEN.items():
                ni, nj = i + a, j + b
                if ni > n or nj > m:
                    continue
                c = D[i][j] + cost(pe[ni] - pe[i], pl[nj] - pl[j]) + pen
                if extra and a and b:
                    c += extra(i, ni, j, nj)
                if c < D[ni][nj]:
                    D[ni][nj], B[ni][nj] = c, (i, j)
    out, i, j = [], n, m
    while (i, j) != (0, 0):
        pi, pj = B[i][j]
        out.append((list(range(pi, i)), list(range(pj, j))))
        i, j = pi, pj
    return out[::-1]


HMARK = '\u0001'
# a Scripture reference such as "Ps. 67, 7." or "1 Pet. 5, 5." that follows a chapter summary
REF = re.compile(r'\s(?:\d\s)?[A-Z][a-zæ]{1,7}\.?\s\d+(?:[,;.]|\s|$)')


def clean_confessions(raw_text):
    """The Latin books of the Du Bois and Pusey text, without marginal summaries, page and note marks, and appendices.

    Returns (header lines, [(heading, [paragraph strings])], tail text, counts)."""
    t = raw_text.replace('\r', '')
    start = re.search(r'\*\*\* ?START OF THE PROJECT GUTENBERG EBOOK[^\n]*\*\*\*', t)
    end = re.search(r'\*\*\* ?END OF THE PROJECT GUTENBERG EBOOK[^\n]*\*\*\*', t)
    firsts = [m.start() for m in re.finditer(r'LIBER PRIMUS\.', t)]
    a = firsts[1]  # the first is the table of contents
    stop = t.index('sic aperietur. Amen.') + len('sic aperietur. Amen.')
    title_at = t.rfind('S. AUR. AUGUSTINI', 0, a)
    counts = {'marginalSummaries': 0, 'pageMarks': 0, 'noteMarks': 0, 'variantStars': 0, 'rules': 0}
    body = t[title_at:stop]
    heads = []

    def side(m):
        txt = re.sub(r'\s+', ' ', m.group(1)).strip()
        if re.match(r'[IVXL]+\. ', txt):  # a chapter summary (the others are Scripture references)
            num, rest = txt.split('. ', 1)
            cut = REF.search(rest)
            rest = (rest[:cut.start()] if cut else rest).strip().rstrip('.')
            heads.append('%s. %s' % (num, rest))
            return ' %s%d%s ' % (HMARK, len(heads) - 1, HMARK)
        return ' '
    body, counts['marginalSummaries'] = re.subn(r'\[Sidenote:(.*?)\]', side, body, flags=re.S)
    body, counts['pageMarks'] = re.subn(r'\{\d+\}', '', body)
    body, counts['noteMarks'] = re.subn(r'\[\d+\]', '', body)
    body, counts['rules'] = re.subn(r'(?m)^\s*\*(?:\s+\*)+\s*$', '', body)
    body, counts['variantStars'] = re.subn(r'\*', '', body)
    if 'Sidenote' in body or re.search(r'\*', body):
        raise SystemExit('Latin Confessions: apparatus left in the text')
    pre, *rest = re.split(r'(?m)^(LIBER [A-Z ]+\.)$', body)
    books = []
    for head, text in zip(rest[0::2], rest[1::2]):
        paras = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
        merged = []
        for p in paras:  # a chapter summary stands in its own paragraph; it belongs with the one after it
            if merged and re.fullmatch(r'(?:%s\d+%s\s*)+' % (HMARK, HMARK), merged[-1]):
                p = merged.pop() + ' ' + p
            merged.append(p)
        books.append((head, merged))
    title = re.sub(r'\s+', ' ', pre).strip()
    header = t[:start.end()]
    tail = t[end.start():]
    return header, title, books, tail, counts, heads


def parse_own_confessions(text, rec):
    """Our own transcription: LIBER headings, one argument, numbered sections. Returns what clean_confessions returns."""
    heads = rec['chapterHeads']
    hl, books = [], []
    body = re.sub(r'(?m)^=== leaf \d+ ===\n?', '', text)
    pre, *rest = re.split(r'(?m)^(LIBER [A-Z ]+\.)$', body)
    if pre.strip():
        raise SystemExit('Latin Confessions: text before the first book')
    for bi, (head, chunk) in enumerate(zip(rest[0::2], rest[1::2]), 1):
        lines = [l.strip() for l in chunk.split('\n') if l.strip()]
        paras, nxt = [], 1
        for l in lines:
            m = re.match(r'(\d+)\. ', l)
            if m and int(m.group(1)) == nxt:
                paras.append(l)
                nxt += 1
            elif paras:
                paras[-1] += ' ' + l
            else:
                paras.append(l)
        for i, p in enumerate(paras):
            m = re.match(r'(\d+)\. ', p)
            h = heads.get('%d.%s' % (bi, m.group(1))) if m else None
            if h:
                hl.append(h)
                paras[i] = '%s%d%s %s' % (HMARK, len(hl) - 1, HMARK, p)
        books.append((head, paras))
    if len(hl) != len(heads):
        raise SystemExit('Latin Confessions: chapter summaries do not match the sections')
    title = 'S. AUR. AUGUSTINI HIPPONENSIS EPISCOPI CONFESSIONUM LIBRI TREDECIM.'
    return title, title, books, 'x\n', {'marginalSummaries': len(hl), 'readGate': rec['readGate']['readRate']}, hl


def split_sections(paras):
    """Argument paragraph(s) and the numbered sections 1, 2, 3 ... of one book (numbers must run on without a gap)."""
    out, intro, nxt = [], [], 1
    for p in paras:
        m = re.match(r'(?:%s\d+%s\s*)*(\d+)\. ' % (HMARK, HMARK), p)
        if m and int(m.group(1)) == nxt:
            out.append(p)
            nxt += 1
        elif out:
            out[-1] += ' ' + p  # a later paragraph of the same section
        else:
            intro.append(p)
    return intro, out


def build_section(eid, cfg, en_raw):
    src = gzip.decompress((PAR / cfg['source']).read_bytes())
    rec = json.loads((PAR / cfg['source'].replace('.txt.gz', '.json')).read_text())
    if rec['sha256'] != sha(src):
        raise SystemExit('%s: pinned original does not match its record' % eid)
    if cfg.get('own'):
        own_latin(rec, src)
        header, title, books, tail, counts, hl = parse_own_confessions(src.decode('utf-8'), rec)
        note = ('Latin Confessiones, a Bibliotheca Catholica edition transcribed from the Oxford printing of 1838 (Du Bois and '
                'Pusey, J. H. Parker; scan on the Internet Archive, a545544600auguuoft). Left out: the footnotes, the Scripture '
                'references in the margins, running heads and page numbers, and the editor\'s note at the end of Book X. About '
                'one word in five hundred is still misread or not yet checked against the page, mostly in Scripture references; these '
                'will be corrected in a later edition (%s). The marginal chapter summaries are carried as chapter headings in '
                'the alignment file (data/parallel/%s.json).' % (rec['source'], eid))
    else:
        header, title, books, tail, counts, hl = clean_confessions(src.decode('utf-8-sig'))
        note = ('Reading text of the Latin Confessiones, prepared by Bibliotheca Catholica from the Project Gutenberg eBook #33849 '
                '(Du Bois and Pusey, Oxford, 1838). Left out of this reading text, and kept in the pinned original '
                '(data/parallel/sources/pg-33849.txt.gz): the Scripture references in the margins, the page and note marks, '
                'the textual and patristic footnotes, the front matter, and the appendices after Book XIII. No words of the Latin '
                'books were changed. The marginal chapter summaries are carried as chapter headings in the alignment file '
                '(data/parallel/pg-3296.json).')
    lines = [header.rstrip(), '', note, '', '*** START OF THE HOSTED TEXT: CONFESSIONES ***', '', title, '']
    la_sections = []  # per book: indexes into the final block list, filled below
    plan = []
    for head, paras in books:
        intro, secs = split_sections(paras)
        if any(HMARK in p for p in intro):
            raise SystemExit('Latin Confessions: a chapter summary sits in the argument of %s' % head)
        found = []
        for i, p in enumerate(secs):
            ids = [int(x) for x in re.findall(HMARK + r'(\d+)' + HMARK, p)]
            found.append(ids)
            secs[i] = re.sub(r'\s+', ' ', re.sub(HMARK + r'\d+' + HMARK, '', p)).strip()
        lines += [head, '']
        for p in intro:
            lines += [p, '']
        plan.append((head, len(intro), secs, found))
        for p in secs:
            lines += [p, '']
    lines += ['*** END OF THE HOSTED TEXT: CONFESSIONES ***', '', tail.split('\n', 1)[1] if '\n' in tail else '']
    txt = '\n'.join(lines)
    lb = blocks(txt)
    pos = {}
    cursor = lb.index('*** START OF THE HOSTED TEXT: CONFESSIONES ***') + 2
    book_secs = []
    heads_out = {}
    for head, nintro, secs, found in plan:
        if lb[cursor] != head:
            raise SystemExit('Latin block order lost at %s' % head)
        cursor += 1 + nintro
        book_secs.append(list(range(cursor, cursor + len(secs))))
        for k, ids in enumerate(found):
            if len(ids) > 1:
                raise SystemExit('Latin Confessions: two chapter summaries on one section in %s' % head)
            if ids:
                heads_out[str(book_secs[-1][k])] = hl[ids[0]]
        cursor += len(secs)
        for k, p in enumerate(secs):
            if lb[book_secs[-1][k]] != p:
                raise SystemExit('Latin section mismatch in %s' % head)
    # English paragraphs of each book
    eb = blocks(en_raw.decode('utf-8-sig'))
    heads = [i for i, b in enumerate(eb) if re.fullmatch(r'BOOK [IVX]+', b)]
    stop = next(i for i, b in enumerate(eb) if b.startswith('*** END'))
    heads.append(stop)
    if len(heads) != len(plan) + 1:
        raise SystemExit('English books and Latin books differ in number')
    groups, review, shown_n = [], [], 0
    for k, (head, nintro, secs, found) in enumerate(plan):
        eidx = list(range(heads[k] + 1, heads[k + 1]))
        el = [len(re.sub(r'\s+', ' ', eb[i])) for i in eidx]
        ll = [len(s) for s in secs]
        for ea, la in align(el, ll):
            en_g = [eidx[x] for x in ea]
            la_g = [book_secs[k][y] for y in la]
            le, lt = sum(el[x] for x in ea), sum(ll[y] for y in la)
            ratio = round(lt / le, 3) if le else None
            ok = bool(en_g) and bool(la_g) and ratio is not None and SHOW_RATIO[0] <= ratio <= SHOW_RATIO[1]
            (groups if ok else review).append([en_g, la_g] if ok else [en_g, la_g, ratio])
            shown_n += ok
    if len(heads_out) != len(hl):
        raise SystemExit('Latin Confessions: a chapter summary was lost')
    left = dict(counts, groupsShown=len(groups), groupsForReview=len(review), heads=heads_out)
    return txt, rec, groups, review, None, left


# ---------------------------------------------------------------- unit pairing (Consolation of Philosophy)

UNIT_HEAD = re.compile(r'(?:INCIPIT )?LIBER ([IVX]+)\.?$')
ROMAN = re.compile(r'[IVXL]+\.$')
EN_UNIT = re.compile(r'(SONG )?([IVXL]+)\.?(?:\[\w+\])?$')
UNIT_RATIO = (0.6, 1.25)  # a group is shown only when its Latin/English length ratio falls here


def clean_boethius(raw_text):
    """The Latin of the five books, from the Loeb text (Latin pages with English translations facing).

    The English pages (indented), the textual footnotes ([85] ...), the line numbers and the front and back matter are left
    out. Returns (header, books, counts); books = [[(heading numeral or None, [[line, ...] per Latin block])] per unit]."""
    t = raw_text.replace('\r', '')
    start = re.search(r'\*\*\* ?START OF THE PROJECT GUTENBERG EBOOK[^\n]*\*\*\*', t)
    a = t.index('PHILOSOPHIAE CONSOLATIONIS\n\nLIBER I.')
    stop = t.index('SYMMACHI VERSVS')
    blocks_ = [b.strip('\n') for b in re.split(r'\n\s*\n', t[a:stop]) if b.strip()]
    counts = {'englishBlocks': 0, 'textualFootnotes': 0, 'lineNumbers': 0, 'footnoteMarks': 0}
    books, state = [], {'run': None, 'head': None, 'pending': None}

    def kind(blks):
        """'verse' when the lines are short (metres), 'prose' when they run to the page width, None when a single line."""
        ls = [len(x.strip()) for b in blks for x in b.split('\n')[:-1]]
        return None if not ls else 'verse' if sum(ls) / len(ls) < 56 else 'prose'

    def close():
        if state['run']:
            prev = books[-1][-1] if books[-1] else None
            # Latin of one unit may be set in more than one stretch, with English between; a stretch with no heading and of the
            # same kind as the unit before it continues that unit. A new unit alternates (prose, metre) and so changes kind.
            if state['head'] is None and prev and kind(state['run']) in (None, kind(prev[1])):
                prev[1].extend(state['run'])
            else:
                books[-1].append((state['head'], state['run']))
        state['run'], state['head'] = None, None

    for b in blocks_:
        if b[0] == ' ':  # an English block: the facing translation, its notes and headings
            counts['englishBlocks'] += 1
            close()
            state['pending'] = None
            continue
        if UNIT_HEAD.match(b):
            close()
            books.append([])
            state['pending'] = None
            continue
        if re.match(r'(PHILOSOPHIAE CONSOLATIONIS|LIBER \w+ EXPLICIT|ANICII|V\.C\. ET)', b):
            close()
            continue
        if ROMAN.match(b):  # a heading: of the Latin that follows, or, set flush left, of an English block that follows
            close()
            state['pending'] = b[:-1]
            continue
        if re.match(r'\[\d+\]', b):
            counts['textualFootnotes'] += 1
            continue
        if state['run'] is None:
            state['run'], state['head'], state['pending'] = [], state['pending'], None
        state['run'].append(b)
    close()
    out = []
    for bk in books:
        units = []
        for h, bl in bk:
            cleaned = []
            for b in bl:
                lines = []
                for ln in b.split('\n'):
                    ln, n = re.subn(r'\s{3,}\d+\s*$', '', ln)
                    counts['lineNumbers'] += n
                    ln, n = re.subn(r'\[\d+\]', '', ln)
                    counts['footnoteMarks'] += n
                    lines.append(ln.strip())
                cleaned.append(lines)
            units.append((h, cleaned))
        out.append(units)
    return t[:start.end()], out, counts


def build_units(eid, cfg, en_raw):
    src = gzip.decompress((PAR / cfg['source']).read_bytes())
    rec = json.loads((PAR / cfg['source'].replace('.txt.gz', '.json')).read_text())
    if rec['sha256'] != sha(src):
        raise SystemExit('%s: pinned original does not match its record' % eid)
    header, books, counts = clean_boethius(src.decode('utf-8-sig'))
    eb = blocks(en_raw.decode('utf-8-sig'))
    # English units: a heading block (SONG n. or n.) opens each; of each pair of "BOOK n." blocks the second opens the body.
    pairs = [i for i, b in enumerate(eb) if re.fullmatch(r'BOOK [IVX]+\.', b)]
    if len(pairs) != 10 or len(books) != 5:
        raise SystemExit('Consolation: books differ in number (%d English, %d Latin)' % (len(pairs) // 2, len(books)))
    # each book has a summary page (its first "BOOK n.", with the book's argument) and then its body (the second)
    book_at = pairs[1::2]
    book_end = pairs[2::2] + [next(i for i, b in enumerate(eb) if b == 'EPILOGUE.')]
    en_units = []
    for k in range(5):
        heads = [i for i in range(book_at[k] + 1, book_end[k]) if len(eb[i]) < 14 and EN_UNIT.match(eb[i])]
        heads.append(book_end[k])
        en_units.append([(EN_UNIT.match(eb[heads[j]]).group(1) is not None, EN_UNIT.match(eb[heads[j]]).group(2),
                          list(range(heads[j] + 1, heads[j + 1]))) for j in range(len(heads) - 1)])
    note = ('Reading text of the Latin Consolatio Philosophiae, prepared by Bibliotheca Catholica from the Project Gutenberg '
            "eBook #13316 (The Theological Tractates and The Consolation of Philosophy, Loeb Classical Library, text of "
            "H. F. Stewart and E. K. Rand, London: William Heinemann, and New York: G. P. Putnam's Sons, 1918). Left out of this "
            'reading text, and kept in the pinned original (data/parallel/sources/pg-13316.txt.gz): the facing English translation, '
            'the textual footnotes, the line numbers, the introduction, the Tractates, the index and the other front and back matter. '
            'Footnote marks were removed; no words were changed. Greek words stand as Project Gutenberg transcribes them.')
    lines = [header.rstrip(), '', note, '', '*** START OF THE HOSTED TEXT: PHILOSOPHIAE CONSOLATIO ***', '',
             'ANICII MANLII SEVERINI BOETHII PHILOSOPHIAE CONSOLATIONIS', '']
    plan = []  # (is verse, English block indexes, number of Latin blocks, their texts)
    for k in range(5):
        eu, lu = en_units[k], books[k]
        if len(eu) != len(lu):
            raise SystemExit('Consolation book %d: %d English units, %d Latin' % (k + 1, len(eu), len(lu)))
        lines += ['LIBER %s' % ['I', 'II', 'III', 'IV', 'V'][k], '']
        for (is_song, num, eidx), (h, lbl) in zip(eu, lu):
            if h is not None and h != num:
                raise SystemExit('Consolation book %d: Latin heading %s against English %s' % (k + 1, h, num))
            texts = ['\n'.join(b) if is_song else re.sub(r'\s+', ' ', ' '.join(b)) for b in lbl]
            lines += ['%s %s' % ('Metrum' if is_song else 'Prosa', num), '']
            for tx in texts:
                lines += [tx, '']
            plan.append((is_song, eidx, texts))
    lines += ['*** END OF THE HOSTED TEXT: PHILOSOPHIAE CONSOLATIO ***', '']
    txt = '\n'.join(lines)
    lb = blocks(txt)
    groups, review = [], []
    cursor = lb.index('ANICII MANLII SEVERINI BOETHII PHILOSOPHIAE CONSOLATIONIS') + 1
    elen = lambda x: len(re.sub(r'\s+', ' ', eb[x]))
    for is_song, eidx, texts in plan:
        if lb[cursor].startswith('LIBER'):
            cursor += 1
        cursor += 1  # the unit heading
        la = list(range(cursor, cursor + len(texts)))
        if any(lb[y] != tx for y, tx in zip(la, texts)):
            raise SystemExit('Consolation: Latin block mismatch')
        cursor += len(texts)
        # a song's title line and the translator's footnotes (FOOTNOTES:, [O] ...) stay unpaired
        body_e = [i for i in eidx if not (len(eb[i]) < 60 and re.fullmatch(r"[A-Z ,.:'\-]+", eb[i])) and not re.match(r'\[[A-Z]\] ', eb[i])]
        if not body_e:
            raise SystemExit('Consolation: a unit has no English text')
        cand = [[body_e, la]]
        if not is_song and len(body_e) > 1 and len(la) > 1:
            alt = [[[body_e[x] for x in ea], [la[y] for y in lab]] for ea, lab in align([elen(i) for i in body_e], [len(lb[y]) for y in la])]
            if all(g[0] and g[1] and UNIT_RATIO[0] <= sum(len(lb[y]) for y in g[1]) / sum(elen(x) for x in g[0]) <= UNIT_RATIO[1] for g in alt):
                cand = alt
        for g in cand:
            ratio = round(sum(len(lb[y]) for y in g[1]) / sum(elen(x) for x in g[0]), 3)
            # a metre is paired by its place in the book (the heading numerals agree); James renders the verse more freely
            # and at greater length than the Latin, so the length rule is applied to prose only
            if is_song or UNIT_RATIO[0] <= ratio <= UNIT_RATIO[1]:
                groups.append(g)
            else:
                review.append(g + [ratio])
    left = dict(counts, groupsShown=len(groups), groupsForReview=len(review), units=len(plan))
    return txt, rec, groups, review, None, left


# ---------------------------------------------------------------- dialogue pairing (Cur Deus Homo, our own Latin)

DIALOGUE_RATIO = (0.6, 1.15)  # Latin/English length of a shown group (the two books run at 0.83 and 0.86 overall)
SPEAKER_CLASH = 8             # alignment cost of a group whose sides open with different speakers
SHORT_TURN = 90               # below this on both sides a turn is too short for the length rule; the speaker decides
LEAF = re.compile(r'=== leaf \d+ ===')
LA_TURN = re.compile(r'(?<=[.?!:]) (?=(?:Ans|Bos|Boso|Anselmus)\. )')
LA_SPEAKER = re.compile(r'(Ans|Anselmus|Bos|Boso)\. ')
EN_SPEAKER = re.compile(r'\W?(Anselm|Boso)[.,] ')
NUMERAL = re.compile(r'[IVXL]+\.')


def own_latin(rec, src):
    """The pinned transcription must pass the Latin read gate with the forms its record says were checked on the page."""
    sys.path.insert(0, str(ROOT / 'tools'))
    import latin_gate
    got = latin_gate.score(LEAF.sub(' ', src.decode('utf-8')), rec['verifiedForms'])
    gate = {k: got[k] for k in ('words', 'unread', 'readRate', 'gate', 'lists', 'verifiedForms', 'method')}
    waiver = rec.get('gateWaiver')  # an owner decision to host below the gate: who, when, the lowest rate allowed, and why
    if got['readRate'] < got['gate'] and not (waiver and got['readRate'] >= waiver['floor'] and waiver.get('by') and waiver.get('on')):
        raise SystemExit('%s: Latin read rate %.4f is below the gate' % (rec['id'], got['readRate']))
    if rec.get('readGate') != gate:
        raise SystemExit('%s: the recorded read gate is not what the pinned text yields (run --pin-own)' % rec['id'])


def parse_cur_deus_homo(raw_text):
    """(preface, chapter titles of each book, [[(numeral, [turns])]]) from the transcription; leaf marks counted."""
    lines = [l.strip() for l in LEAF.sub('\n', raw_text).split('\n') if l.strip()]
    if lines[:2] != ['PRAEFATIO ANSELMI', 'IN LIBRUM CUR DEUS HOMO.']:
        raise SystemExit('Cur Deus Homo: the Latin does not open with the preface heading')
    preface, caps, books, cur = [], [], [], None
    i = 2
    while i < len(lines):
        l = lines[i]
        if l == 'ANSELMI' and re.fullmatch(r'LIBER (PRIMUS|SECUNDUS)', lines[i + 1]) and lines[i + 2] == 'CUR DEUS HOMO.':
            cur = []
            books.append(cur)
            i += 3
            continue
        if cur is None and re.fullmatch(r'CAPITULA (PRIMI|SECUNDI) LIBRI\.', l):
            caps.append([])
        elif cur is None and caps:
            m = re.match(r'(\d+)\. (.+)', l)
            if not m or int(m.group(1)) != len(caps[-1]) + 1:
                raise SystemExit('Cur Deus Homo: the list of chapter titles is out of order at %r' % l[:40])
            caps[-1].append(m.group(2))
        elif cur is None:
            preface.append(l)
        elif NUMERAL.fullmatch(l):
            cur.append((l, []))
        else:
            cur[-1][1].append(l)
        i += 1
    out = [[(num, [t.strip() for t in LA_TURN.split(re.sub(r'\s+', ' ', ' '.join(ls))) if t.strip()]) for num, ls in b]
           for b in books]
    return re.sub(r'\s+', ' ', ' '.join(preface)), caps, out, len(LEAF.findall(raw_text))


def build_dialogue(eid, cfg, en_raw):
    src = gzip.decompress((PAR / cfg['source']).read_bytes())
    rec = json.loads((PAR / cfg['source'].replace('.txt.gz', '.json')).read_text())
    if rec['sha256'] != sha(src):
        raise SystemExit('%s: pinned original does not match its record' % eid)
    own_latin(rec, src)
    preface, caps, books, leaves = parse_cur_deus_homo(src.decode('utf-8'))
    if [len(b) for b in books] != [25, 22] or [len(c) for c in caps] != [25, 22]:
        raise SystemExit('Cur Deus Homo: chapters differ from 25 and 22 (%s)' % [len(b) for b in books])
    for b in books:
        for num, turns in b:
            if not turns:
                raise SystemExit('Cur Deus Homo: chapter %s has no text' % num)
    eb = blocks(en_raw.decode('utf-8-sig'))
    b1 = max(i for i, b in enumerate(eb) if b == 'BOOK FIRST.')
    b2 = max(i for i, b in enumerate(eb) if b == 'BOOK SECOND.')
    end = next(i for i, b in enumerate(eb) if b.startswith('*** END OF THE TRANSCRIPTION'))
    if eb[b1 - 2] != 'PREFACE.' or not b1 < b2 < end:
        raise SystemExit('Cur Deus Homo: the English books are not where they were')
    title = 'ANSELMI CANTUARIENSIS ARCHIEPISCOPI LIBRI DUO CUR DEUS HOMO'
    note = ('Latin original of Cur Deus Homo. A Bibliotheca Catholica edition, transcribed from the printing edited by '
            'O. Fridolin Fritzsche (Zurich: Friedrich Schulthess, second edition, 1886), from the scan at %s. The text was read '
            'from the page images by character recognition and checked against them; the record of that work is '
            'data/parallel/sources/%s.json. Left out of this reading text: the title pages, the '
            "editor's notes on the readings of the manuscripts, and the page headings. The printing sets each chapter as one "
            'paragraph; here each speaker begins a new paragraph, so that the Latin can stand beside the English. The '
            'printing gives the titles of the chapters in two lists after the preface, and they stand there in this text. '
            'No words were changed. Public domain.' % (rec['source'], rec['id']))
    lines = [title, '', note, '', '*** START OF THE HOSTED TEXT: CUR DEUS HOMO ***', '', title, '',
             'PRAEFATIO ANSELMI IN LIBRUM CUR DEUS HOMO', '', preface, '']
    for k, c in enumerate(caps):
        lines += ['CAPITULA %s LIBRI' % ('PRIMI', 'SECUNDI')[k], '']
        for n, t in enumerate(c):
            lines += ['%d. %s' % (n + 1, t), '']
    for k, b in enumerate(books):
        lines += ['LIBER %s' % ('PRIMUS', 'SECUNDUS')[k], '']
        for num, turns in b:
            lines += [num, '']
            for t in turns:
                lines += [t, '']
    lines += ['*** END OF THE HOSTED TEXT: CUR DEUS HOMO ***', '']
    txt = '\n'.join(lines)
    lb = blocks(txt)
    elen = lambda x: len(re.sub(r'\s+', ' ', eb[x]))
    who = lambda m: m.group(1)[0] if m else None
    groups, review = [], []

    en_who = lambda x: who(EN_SPEAKER.match(eb[x]))
    la_who = lambda y: who(LA_SPEAKER.match(lb[y]))

    def judge(g):
        ratio = round(sum(len(lb[y]) for y in g[1]) / sum(elen(x) for x in g[0]), 3)
        # the speakers named in the group must be the same on both sides, in the same order (a paragraph that carries
        # no name continues the speech before it)
        se, sl = [en_who(x) for x in g[0]], [la_who(y) for y in g[1]]
        same = se[0] == sl[0] and [w for w in se if w] == [w for w in sl if w]
        short = max(sum(elen(x) for x in g[0]), sum(len(lb[y]) for y in g[1])) < SHORT_TURN
        if same and (DIALOGUE_RATIO[0] <= ratio <= DIALOGUE_RATIO[1] or (short and se[0])):
            groups.append(g)
        else:
            review.append(g + [ratio])

    judge([[b1 - 1], [lb.index('PRAEFATIO ANSELMI IN LIBRUM CUR DEUS HOMO') + 1]])
    cursor = lb.index('LIBER PRIMUS')
    titles, heads = 0, {}
    for k, (a, z) in enumerate(((b1, b2), (b2, end))):
        # a chapter's printed title (a short block with no speaker at its head) has no Latin beside it: the Latin printing
        # lists its titles apart, and they are not in the reading text
        E = [i for i in range(a + 1, z) if EN_SPEAKER.match(eb[i]) or elen(i) >= 300]
        titles += z - a - 1 - len(E)
        L = []
        cursor += 1  # LIBER
        for n, (num, turns) in enumerate(books[k]):
            cursor += 1  # the numeral
            # shown above the chapter's first Latin paragraph: its numeral and its title from the printing's list
            heads[str(cursor)] = '%s %s' % (num, caps[k][n])
            for t in turns:
                if lb[cursor] != t:
                    raise SystemExit('Cur Deus Homo: Latin block mismatch')
                L.append(cursor)
                cursor += 1
        # a group whose two sides open with different speakers is not a match, whatever its lengths
        clash = lambda i, ni, j, nj: 0 if en_who(E[i]) == la_who(L[j]) else SPEAKER_CLASH
        for ea, la in align([elen(i) for i in E], [len(lb[y]) for y in L], clash):
            g = [[E[x] for x in ea], [L[y] for y in la]]
            if g[0] and g[1]:
                judge(g)
            else:
                review.append(g + [None])
    left = {'leafMarks': leaves, 'englishTitleBlocksUnpaired': titles, 'chapters': sum(len(b) for b in books),
            'turns': sum(len(t) for b in books for _, t in b), 'groupsShown': len(groups), 'groupsForReview': len(review),
            'readGate': rec['readGate']['readRate'], 'heads': heads}
    return txt, rec, groups, review, None, left


# ---------------------------------------------------------------- chapter pairing (own Latin with numbered chapters)

CHAPTER_RATIO = (0.7, 1.15)  # Latin/English length of a shown group inside a chapter
LA_CHAPTER = re.compile(r'CA[A-Z]UT ?[IVXLHU]+\.?$')  # the PC keeps a misread heading as the page prints it: taken in order
LA_SECTION = re.compile(r'\d+\. ')


def parse_chapters(raw_text, heading=LA_CHAPTER):
    """[(title lines, [section texts])] from a transcription: chapters open at heading lines (taken in order, so a misread
    numeral does not shift them); the printing's numbered sections are the blocks, or the whole chapter when it has none."""
    chapters, cur = [], None
    for l in (l.strip() for l in LEAF.sub('\n', raw_text).split('\n')):
        if not l:
            continue
        if heading.match(l):
            cur = []
            chapters.append(cur)
        elif cur is not None:
            cur.append(l)
    out = []
    for ch in chapters:
        secs, title = [], []
        for l in ch:
            if LA_SECTION.match(l):
                secs.append([LA_SECTION.sub('', l, 1)])
            elif secs:
                secs[-1].append(l)
            else:
                title.append(l)
        if not secs:
            secs, title = [title], []
        out.append((' '.join(title), [' '.join(x) for x in secs]))
    return out


def pair_chapters(en_chapters, la_chapters, elen, llen, ratios=None):
    """Chapter n pairs with chapter n; inside, blocks are aligned by length. (shown, review) groups of [english, latin]
    indexes into the texts; en_chapters / la_chapters hold those indexes, elen / llen their lengths."""
    shown, review = [], []
    for ci, (E, L) in enumerate(zip(en_chapters, la_chapters)):
        lo, hi = ratios[ci] if ratios else CHAPTER_RATIO
        for ea, lab in align([elen(i) for i in E], [llen(i) for i in L]):
            g = [[E[x] for x in ea], [L[y] for y in lab]]
            if not g[0] or not g[1]:
                review.append(g + [None])
                continue
            r = round(sum(llen(y) for y in g[1]) / sum(elen(x) for x in g[0]), 3)
            (shown if lo <= r <= hi else review).append(g if lo <= r <= hi else g + [r])
    return shown, review


def pin_own(rid, final, verified):
    """Pin a transcription pushed by the home machine: deterministic gzip, checksum, checked forms and read gate in the record."""
    sys.path.insert(0, str(ROOT / 'tools'))
    import latin_gate
    data = Path(final).read_bytes()
    rp = PAR / 'sources' / (rid + '.json')
    rec = json.loads(rp.read_text())
    forms = sorted(set(Path(verified).read_text(encoding='utf-8').split()))
    got = latin_gate.score(LEAF.sub(' ', data.decode('utf-8')), forms)
    frag, hyph = latin_gate.fragments(data.decode('utf-8'), forms), latin_gate.unjoined(data.decode('utf-8'))
    if frag or hyph:
        raise SystemExit('%s: not pinned. Checked forms that are halves of divided words: %s. Hyphens left at a line end: %s'
                         % (rid, sorted(frag) or 'none', ['%s- (line %d)' % h for h in hyph[:20]] or 'none'))
    (PAR / 'sources' / (rid + '.txt.gz')).write_bytes(gzip.compress(data, 9, mtime=0))
    rec.update(sha256=sha(data), bytes=len(data), verifiedForms=forms,
               readGate={k: got[k] for k in ('words', 'unread', 'readRate', 'gate', 'lists', 'verifiedForms', 'method')},
               unreadForms=got['unreadForms'])
    rp.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + '\n')
    print('%s: %d words, read rate %.4f (gate %.3f), %d forms still unread' % (rid, got['words'], got['readRate'], got['gate'], len(got['unreadForms'])))


MARKS = ('*** START OF THE HOSTED TEXT ***', '*** END OF THE HOSTED TEXT ***')
MARK_PAIRS = (MARKS, ('*** START OF THE TRANSCRIPTION ***', '*** END OF THE TRANSCRIPTION ***'))  # ours: hosted text, or our own transcription of a scan


def hosted_body(text, eid):
    """(index among the file's blocks of the first block of the text, the text's blocks without the START and END lines).
    A START or END line may stand alone or be joined to the first or last block, as in the files hosted before rule 13."""
    MARKS = next((m for m in MARK_PAIRS if text.count(m[0]) == 1 and text.count(m[1]) == 1), None)
    if MARKS is None:
        raise SystemExit('%s: the hosted text needs one START and one END line' % eid)
    whole = blocks(text)
    a = next(i for i, b in enumerate(whole) if MARKS[0] in b)
    z = next(i for i, b in enumerate(whole) if MARKS[1] in b)
    first = a + 1 if whole[a] == MARKS[0] else a
    last = z - 1 if whole[z] == MARKS[1] else z
    body = [b.replace(MARKS[0], '').replace(MARKS[1], '').strip() for b in whole[first:last + 1]]
    if not body or not all(body):
        raise SystemExit('%s: no text between the START and END lines' % eid)
    return first, body


def build_translation(eid, cfg, en_raw):
    """A translation of ours beside its hosted original (rule 13): one translation block for each block of the original, in
    order, between the START and END lines of both files. The original's hosted TXT is the other column as it stands (no
    second copy is written). The scripted checks of tools/translation_checks.py must pass with the names map kept in the
    translation's source record, and the record must name the model, carry the label and say no person has reviewed it,
    unless it names the reviewer."""
    sys.path.insert(0, str(ROOT / 'tools'))
    import translation_checks
    lib = json.loads((ROOT / 'data/library.json').read_text())
    eds = {e['id']: e for w in lib['works'] if w['id'] == cfg['work'] for e in w['editions']}
    orig, mine = eds[cfg['original']], eds[eid]
    la_raw = (ROOT / orig['text']).read_bytes()
    if sha(la_raw) != orig['sha256']:
        raise SystemExit('%s: the original is not the hosted file of its record' % eid)
    if list(eds).index(cfg['original']) > list(eds).index(eid):
        raise SystemExit('%s: the original is listed before its translation' % eid)
    rec = json.loads((ROOT / 'data/sources' / (eid + '.json')).read_text())
    tr = rec.get('translation') or {}
    if rec.get('kind') != 'machine-translation' or tr.get('original') != cfg['original'] or tr.get('originalSha256') != orig['sha256']:
        raise SystemExit('%s: the source record does not name this original and its checksum' % eid)
    if not tr.get('model') or not (tr.get('humanReview') is None or tr['humanReview'].get('reviewer')):
        raise SystemExit('%s: the source record needs the model, and a reviewer if it claims a human review' % eid)
    la_text, en_text = la_raw.decode('utf-8'), en_raw.decode('utf-8-sig')
    la0, lb = hosted_body(la_text, cfg['original'])
    en0, ebk = hosted_body(en_text, eid)
    if tr.get('humanReview') is None and translation_checks.LABEL not in en_text:
        raise SystemExit('%s: an unreviewed translation carries the label in its header' % eid)
    flags = translation_checks.check('\n\n'.join(lb), '\n\n'.join(ebk), names_map=tr.get('names'), glossary=tr.get('glossary'))
    # A flag the drafter or a reader has looked at and cleared is listed in the record with the reason (an OCR footnote mark or a
    # French common word that the original capitalises is not a name or a number); any other flag still stops the build.
    cleared = {(c['block'], c['check'], c['detail']) for c in tr.get('clearedFlags', [])}
    flags = [f for f in flags if (f['block'], f['check'], f['detail']) not in cleared]
    if flags:
        raise SystemExit('%s: translation checks flag %s' % (eid, json.dumps(flags, ensure_ascii=False)))
    groups = [[[en0 + i], [la0 + i]] for i in range(len(lb))]
    left = {'path': '/' + orig['text'], 'record': '/data/sources/%s.json' % cfg['original'], 'translation': True,
            'blocks': len(lb), 'model': tr['model'], 'humanReviewed': bool(tr.get('humanReview'))}
    return la_text, {'id': cfg['original'], 'source': orig['source'], 'rights': orig['rights'], 'rightsBasis': orig['rightsBasis']}, groups, [], None, left


def build_facing(eid, cfg, en_raw):
    """The original and an English version from the same printing, set there in facing columns (the Athanasian Creed in
    Schaff): both are hosted editions of one work, the original listed first, and block N of one stands beside block N of
    the other. No translation checks apply, since neither text is ours; the numbered verses must agree."""
    lib = json.loads((ROOT / 'data/library.json').read_text())
    eds = {e['id']: e for w in lib['works'] if w['id'] == cfg['work'] for e in w['editions']}
    orig = eds[cfg['original']]
    la_raw = (ROOT / orig['text']).read_bytes()
    if sha(la_raw) != orig['sha256']:
        raise SystemExit('%s: the original is not the hosted file of its record' % eid)
    if list(eds).index(cfg['original']) > list(eds).index(eid):
        raise SystemExit('%s: the original is listed after the English' % eid)
    if eds[eid].get('translation') or eds[eid]['source'] != orig['source']:
        raise SystemExit('%s: a facing pair is two texts of one printing, and neither is a translation of ours' % eid)
    la_text, en_text = la_raw.decode('utf-8'), en_raw.decode('utf-8-sig')
    la0, lb = hosted_body(la_text, cfg['original'])
    en0, ebk = hosted_body(en_text, eid)
    num = lambda b: (re.match(r'(\d+)\. ', b) or [None, None])[1]
    if len(lb) != len(ebk) or any(num(a) != num(b) for a, b in zip(lb, ebk)):
        raise SystemExit('%s: the two texts do not have the same verses in the same order' % eid)
    groups = [[[en0 + i], [la0 + i]] for i in range(len(lb))]
    left = {'path': '/' + orig['text'], 'record': '/data/sources/%s.json' % cfg['original'], 'blocks': len(lb)}
    return la_text, {'id': cfg['original'], 'source': orig['source'], 'rights': orig['rights'], 'rightsBasis': orig['rightsBasis']}, groups, [], None, left


def build_chapters(eid, cfg, en_raw):
    """Our own Latin with numbered chapters (Bernard, On the Love of God): chapter n beside chapter n, blocks aligned by length."""
    src = gzip.decompress((PAR / cfg['source']).read_bytes())
    rec = json.loads((PAR / cfg['source'].replace('.txt.gz', '.json')).read_text())
    if rec['sha256'] != sha(src):
        raise SystemExit('%s: pinned original does not match its record' % eid)
    own_latin(rec, src)
    la = parse_chapters(src.decode('utf-8'))
    eb = blocks(en_raw.decode('utf-8-sig'))
    heads = [i for i, b in enumerate(eb) if re.fullmatch(r'CHAPTER [IVXL]+\.', b)]
    stop = next((i for i in range(heads[-1], len(eb)) if eb[i] == cfg['englishEnd']), len(eb))
    en = [[i for i in range(a + 1, z) if not re.fullmatch(r"[A-Z][A-Z ,.'\u2019;:-]+", eb[i])] for a, z in zip(heads, heads[1:] + [stop])]
    if len(en) != cfg['englishChapters'] or len(la) != cfg['latinChapters']:
        raise SystemExit('%s: chapters differ from %s English and %s Latin (%d, %d)' % (
            eid, cfg['englishChapters'], cfg['latinChapters'], len(en), len(la)))
    roman = lambda n: ('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX')[n]
    lines = [cfg['latinTitle'], '', cfg['note'] % (rec['source'], rec['id']), '', '*** START OF THE HOSTED TEXT: %s ***' % cfg['markTitle'], '']
    lines += cfg['latinTitle'].split('\n') + ['']
    marks = []  # (chapter, section) -> the section's text, in the order set down
    num = 0
    for c, (title, secs) in enumerate(la):
        lines += ['CAPUT %s.' % roman(c), '']
        if title:
            lines += [title, '']
        for t in secs:
            num += 1
            lines += ['%d. %s' % (num, t) if len(secs) > 1 or num > 1 else t, '']
            marks.append((c, t))
    lines += ['*** END OF THE HOSTED TEXT: %s ***' % cfg['markTitle'], '']
    txt = '\n'.join(lines)
    lb = blocks(txt)
    cursor, L = 0, []
    for c, (title, secs) in enumerate(la):
        cursor = next(i for i in range(cursor, len(lb)) if lb[i] == 'CAPUT %s.' % roman(c)) + 1
        idx = []
        for t in secs:
            cursor = next(i for i in range(cursor, len(lb)) if lb[i].endswith(t))
            idx.append(cursor)
            cursor += 1
        L.append(idx)
    shown, review = pair_chapters(en, L[:len(en)], lambda i: len(re.sub(r'\s+', ' ', eb[i])), lambda i: len(lb[i]))
    left = {'chapters': len(la), 'chaptersPaired': len(en), 'groupsShown': len(shown), 'groupsForReview': len(review),
            'readGate': rec['readGate']['readRate'], 'heads': {str(L[c][0]): 'CAPUT %s' % roman(c) for c in range(len(la))}}
    return txt, rec, shown, review, None, left


# ---------------------------------------------------------------- canons (Schroeder, councils 8 to 18)

COUNCIL_HEAD = re.compile(r'CANONES CONCILI')
BULL_HEAD = re.compile(r'Ex Bulla ')
UNNUMBERED = '\x00'
SEQUENCE_RATIO = (0.4, 2.5)  # canons aligned by length, not by number: a looser band, and the review list names the rest
CANON_RATIO = (0.5, 2.0)  # canon n is beside canon n, so only a grossly mismatched pair is held for review
EN_COUNCIL = re.compile(r'THE [A-Z]+ GENERAL COUNCIL \(')
CANON_NUM = re.compile(r'(?:Can\.?\s+)?(\d+)\.\s')


def parse_canons(text, order):
    """Our transcription of the canons: council headings (CANONES CONCILI...), then numbered canons. A series that starts
    again at 1 (Lyons I) opens with its own printed heading line. Returns [(heading lines, [(series heading or None, [canon text])])]."""
    lines = [l.strip() for l in LEAF.sub('\n', text).split('\n') if l.strip()]
    councils = []
    for l in lines:
        if COUNCIL_HEAD.match(l):
            councils.append(([l], [[None, []]]))
            continue
        heads, series = councils[-1]
        if re.fullmatch(r'SERIES SECUNDA', l):  # the printed heading of a series that starts again at 1
            series.append([None, []])
            continue
        if BULL_HEAD.match(l):  # Lateran V prints each bull under its own heading line
            if series[-1][0] is None and not series[-1][1]:
                series[-1][0] = l
            else:
                series.append([l, []])
            continue
        cur = series[-1][1]
        if not cur and not CANON_NUM.match(l):
            if series[-1][0] is not None:
                cur.append(UNNUMBERED + l)  # a decree that the printing leaves unnumbered
            else:
                heads.append(l)  # the rest of the council's printed title
            continue
        m = CANON_NUM.match(l)
        if m and int(m.group(1)) == len(cur) + 1:
            cur.append(CANON_NUM.sub('', l, count=1))
        elif m and int(m.group(1)) == 1 and len(cur) > 1:
            series.append([None, [CANON_NUM.sub('', l, count=1)]])
        elif cur:
            cur[-1] += ' ' + l
        else:
            heads.append(l)
    return councils


EN_NUMBER = re.compile(r'^(\d+|[zZ]|[gG]|[lI]\d?)\s*[.,:;-]?\s+')


def en_number(b):
    """The canon number an English block starts with, reading the engines' usual slips (z for 2, g for 9, a comma for the stop)."""
    if re.fullmatch(r'\d+', b):  # the number stands alone on its line
        return int(b)
    m = EN_NUMBER.match(b)
    if not m:
        return None
    w = m.group(1)
    return 2 if w in 'zZ' else 9 if w in 'gG' else int(w) if w.isdigit() else None


def pair_by_number(en_idx, la_idx, la_nums, eb, lb, band):
    """Canons printed in one run: English blocks are grouped under the number they start with (blocks without a number
    belong to the canon before; a run's unnumbered start pairs with an unnumbered Latin decree) and set beside the next
    Latin canon of that number. Anything unmatched stays alone, in the review list."""
    entries = []  # [number or None, [english blocks]]
    for i in en_idx:
        n = en_number(eb[i])
        if n is None and entries:
            entries[-1][1].append(i)
        else:
            entries.append([n, [i]])
    shown, review, p = [], [], 0
    for n, blocks_ in entries:
        j = next((j for j in range(p, len(la_idx)) if la_nums[j] == n), None) if la_idx else None
        if j is None or (n is None and j != p):
            review.append([blocks_, [], None])
            continue
        for k in range(p, j):
            review.append([[], [la_idx[k]], None])
        p = j + 1
        el = sum(len(re.sub(r'\s+', ' ', eb[i])) for i in blocks_)
        r = round(len(lb[la_idx[j]]) / el, 3)
        (shown if band[0] <= r <= band[1] else review).append([blocks_, [la_idx[j]]] if band[0] <= r <= band[1] else [blocks_, [la_idx[j]], r])
    review += [[[], [la_idx[k]], None] for k in range(p, len(la_idx))]
    return shown, review


def canon_line(n, t):
    return t[1:] if t.startswith(UNNUMBERED) else '%d. %s' % (n, t)


def build_canons(eid, cfg, en_raw):
    src = gzip.decompress((PAR / cfg['source']).read_bytes())
    rec = json.loads((PAR / cfg['source'].replace('.txt.gz', '.json')).read_text())
    if rec['sha256'] != sha(src):
        raise SystemExit('%s: pinned original does not match its record' % eid)
    own_latin(rec, src)
    la = parse_canons(src.decode('utf-8'), cfg['councils'])
    if len(la) != len(cfg['councils']):
        raise SystemExit('%s: %d councils in the Latin, %d expected' % (eid, len(la), len(cfg['councils'])))
    eb = blocks(en_raw.decode('utf-8-sig'))
    eh = [i for i, b in enumerate(eb) if EN_COUNCIL.search(b)]
    stop = next(i for i, b in enumerate(eb) if b.startswith('*** END'))
    lines = [cfg['latinTitle'], '', cfg['note'] % (rec['source'], rec['id']), '', '*** START OF THE HOSTED TEXT: %s ***' % cfg['markTitle'], '']
    marks = []
    for (heads, series), c in zip(la, cfg['councils']):
        lines += ['\n'.join(heads), '']
        ser = []
        for k, (title, cans) in enumerate(series):
            if title or (k and c.get('seriesHeading')):
                lines += [title or c['seriesHeading'], '']
            idx = []
            for n, t in enumerate(cans, 1):
                lines += [canon_line(n, t), '']
                idx.append(t)
            ser.append(idx)
        marks.append(ser)
    lines += ['*** END OF THE HOSTED TEXT: %s ***' % cfg['markTitle'], '']
    txt = '\n'.join(lines)
    lb = blocks(txt)
    cursor = lb.index('*** START OF THE HOSTED TEXT: %s ***' % cfg['markTitle']) + 1
    L = []  # per council, per series, per canon: the Latin block index
    for (heads, series), c in zip(la, cfg['councils']):
        cursor = next(i for i in range(cursor, len(lb)) if lb[i] == '\n'.join(heads)) + 1
        sl = []
        for k, (title, cans) in enumerate(series):
            if title or (k and c.get('seriesHeading')):
                cursor = next(i for i in range(cursor, len(lb)) if lb[i] == (title or c['seriesHeading'])) + 1
            idx = []
            for n, t in enumerate(cans, 1):
                cursor = next(i for i in range(cursor, len(lb)) if lb[i] == canon_line(n, t))
                idx.append(cursor)
                cursor += 1
            sl.append(idx)
        L.append(sl)
    en_chapters, la_chapters, head_out, ratios, nums, seq_shown, seq_review = [], [], {}, [], [], [], []
    for ci, ((heads, series), c) in enumerate(zip(la, cfg['councils'])):
        a = eh[c['n'] - cfg['firstCouncil']]
        z = eh[c['n'] - cfg['firstCouncil'] + 1] if c['n'] - cfg['firstCouncil'] + 1 < len(eh) else stop
        nums.append({})
        if c.get('sequence'):
            # Councils whose English has no CANON headings: the canons of a bull (or of the whole council) are aligned by
            # length as one run; a bull heading in the English ("From the bull ...") starts the next run.
            def run_key(title):
                w = re.sub(r'[^a-z ]', ' ', re.sub(r'^(From the bull|Ex Bulla)', '', title or '').lower()).split()
                return ' '.join(w[:2])
            en_runs, la_runs = [['', []]], []
            for i in range(a + 1, z):
                b = eb[i]
                if re.match(r'From the bull ', b):
                    en_runs.append([run_key(b), []])
                elif re.fullmatch(r'[A-Z][A-Z ]+|Of the following decrees.*', b):
                    continue  # the council's title or its editor's note
                else:
                    en_runs[-1][1].append(i)
            for (title, cans), idx in zip(series, L[ci]):
                if title or not la_runs:
                    la_runs.append([run_key(title), []])
                la_runs[-1][1] += idx
                nums[ci].setdefault(la_runs[-1][0], []).extend(None if t.startswith(UNNUMBERED) else n for n, t in enumerate(cans, 1))
            en_runs = [r for r in en_runs if r[1]]
            by_key = {k: ix for k, ix in la_runs}
            if len(by_key) != len(la_runs) or not set(by_key) <= {k for k, _ in en_runs}:
                raise SystemExit('%s: council %d: the bulls of the Latin are not all in the English' % (eid, c['n']))
            for key, er in en_runs:  # a bull the Latin does not print stands in English alone
                sh, rv = pair_by_number(er, by_key.get(key, []), nums[ci].get(key, []), eb, lb, c.get('ratio', SEQUENCE_RATIO))
                seq_shown += sh
                seq_review += rv
            continue
        ecan = []
        for i in range(a + 1, z):
            if re.fullmatch(r'CANON \d+', eb[i]):
                ecan.append([])
            elif re.fullmatch(r'SECOND SERIES', eb[i]):
                ecan.append(None)  # a new series starts
            elif ecan and ecan[-1] is not None:
                ecan[-1].append(i)
        series_en, curr = [], []
        for x in ecan:
            if x is None:
                series_en.append(curr)
                curr = []
            else:
                curr.append(x)
        series_en.append(curr)
        if len(series_en) != len(L[ci]):
            raise SystemExit('%s: council %d has %d series in English, %d in Latin' % (eid, c['n'], len(series_en), len(L[ci])))
        for se, sl in zip(series_en, L[ci]):
            for k in range(max(len(se), len(sl))):
                en_chapters.append(se[k] if k < len(se) else [])
                la_chapters.append([sl[k]] if k < len(sl) else [])
                ratios.append(c.get('ratio', CANON_RATIO))
    shown, review = pair_chapters([e for e in en_chapters], la_chapters, lambda i: len(re.sub(r'\s+', ' ', eb[i])), lambda i: len(lb[i]), ratios)
    shown, review = shown + seq_shown, review + seq_review
    left = {'councils': len(la), 'canonsPaired': sum(1 for e, l in zip(en_chapters, la_chapters) if e and l),
            'groupsShown': len(shown), 'groupsForReview': len(review), 'readGate': rec['readGate']['readRate'], 'heads': head_out}
    return txt, rec, shown, review, None, left


BUILDERS = {'verse': build_verse, 'section': build_section, 'units': build_units, 'dialogue': build_dialogue,
            'translation': build_translation, 'chapters': build_chapters, 'canons': build_canons, 'facing': build_facing}


def check_groups(eid, en_raw, txt, groups, review):
    """Every English block of a paired range and every Latin section is in at most one group; shown groups are ordered."""
    seen_en, seen_la = set(), set()
    for g in groups + review:
        for x in g[0]:
            if x in seen_en:
                raise SystemExit('%s: English block %d in two groups' % (eid, x))
            seen_en.add(x)
        for y in g[1]:
            if y in seen_la:
                raise SystemExit('%s: Latin block %d in two groups' % (eid, y))
            seen_la.add(y)
    en_n, la_n = len(blocks(en_raw.decode('utf-8-sig'))), len(blocks(txt))
    if max(seen_en, default=0) >= en_n or max(seen_la, default=0) >= la_n:
        raise SystemExit('%s: a group points past the end of a text' % eid)


def run(check):
    bad = []
    for eid, cfg in EDITIONS.items():
        en_raw = (ROOT / 'data/texts' / (eid + '.txt')).read_bytes()
        txt, rec, groups, review, refs, left = BUILDERS[cfg['kind']](eid, cfg, en_raw)
        check_groups(eid, en_raw, txt, groups, review)
        txt_b = txt.encode('utf-8')
        out = {
            'v': 2, 'edition': eid, 'work': cfg['work'], 'kind': cfg['kind'], 'sha256': sha(en_raw),
            'latin': dict({'path': '/data/parallel/texts/%s-la.txt' % eid, 'sha256': sha(txt_b), 'label': cfg['la_label'],
                           'lang': cfg.get('lang', 'la'), 'source': rec['source'], 'rights': rec['rights'], 'rightsBasis': rec['rightsBasis'],
                           'record': '/data/parallel/sources/%s.json' % rec['id']}, **left),
            'pairs': groups,
        }
        heads = left.pop('heads', None)
        out['latin'].pop('heads', None)
        if heads:
            out['heads'] = heads
        if review:
            out['review'] = review
        if refs:
            out['refs'] = refs
        out_s = json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n'
        lp, ap = PAR / 'texts' / (eid + '-la.txt'), PAR / (eid + '.json')
        if cfg['kind'] in ('translation', 'facing'):  # the other column is the hosted original itself: no copy under data/parallel/texts
            lp = ROOT / out['latin']['path'].lstrip('/')
        if check:
            if not lp.exists() or lp.read_bytes() != txt_b:
                bad.append('%s: Latin TXT is not what the pinned original yields (run tools/parallel_text.py)' % eid)
            if not ap.exists() or ap.read_text() != out_s:
                bad.append('%s: alignment file is out of date (run tools/parallel_text.py)' % eid)
        else:
            if cfg['kind'] not in ('translation', 'facing'):
                lp.parent.mkdir(parents=True, exist_ok=True)
                lp.write_bytes(txt_b)
            ap.write_text(out_s)
            print('%s: %d groups shown, %d for review; left out of the Latin text: %s' % (
                eid, len(groups), len(review), {k: v for k, v in left.items() if not k.startswith('groups')}))
    if bad:
        print('\n'.join(bad))
        sys.exit(1)
    if check:
        print('parallel texts OK (%d editions)' % len(EDITIONS))


if __name__ == '__main__':
    if '--pin-own' in sys.argv:
        pin_own(*sys.argv[sys.argv.index('--pin-own') + 1:][:3])
    else:
        run('--check' in sys.argv)
