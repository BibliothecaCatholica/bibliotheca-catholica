#!/usr/bin/env python3
"""Structured-text pilot (Orthodoxy, PR #24): an intermediate structure file from Project Gutenberg's own HTML.

Orthodoxy uses the hosted edition's own HTML (#130), structure only. Nothing is
borrowed from #16769; its pinned file stays as reference evidence only.

The intermediate file (data/structured/<work>-<edition>.json) holds STRUCTURE ONLY, keyed to the block indexes of the
hosted TXT (the same indexes the reader's anchors, saved notes, and chapter pages use: blank-line split, as
splitText() in scripts/library.js and text_split() in tools/build_static.py). It never holds the book's words.
Renderers keep taking every character from data/texts/<file>.txt, so this pipeline cannot change wording.

Fidelity gate (run here and in tests/test_structured_text.py):
  1. The TXT and the pinned HTML match their recorded SHA-256 checksums.
  2. Every HTML block in the book body matches exactly one TXT block, in order, word for word (whitespace and the
     HTML's line wrapping are the only differences allowed).
  3. Every TXT block between Gutenberg's START and END markers is covered by an HTML block, except the ones listed
     in ALLOWED_TXT_ONLY with a reason.
  4. The Chapter IV formatting pilot (readerFormatting in data/library.json) is carried over unchanged, with its
     evidence, and still validates against the TXT.

  python3 tools/structure_text.py           build data/structured/*.json and print the gate report
  python3 tools/structure_text.py --check   gate only; exit 1 on any failure (no writes)
"""
import argparse, gzip, hashlib, html, json, re, sys, unicodedata
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
Q_LINE = re.compile(r'^QUESTION \d+')
from reader_formatting import validate_formatting  # noqa: E402

# One entry per pilot edition. Only Orthodoxy is built; the registry shape is for later editions.
EDITIONS = {
    ('orthodoxy', 'pg-130-r2'): {
        'html': 'data/sources/gutenberg-html/pg130-images.json',
        'out': 'data/structured/orthodoxy-pg-130-r2.json',
        # TXT blocks inside the markers that the HTML body does not carry, with the reason.
        'allowed_txt_only': {},
        # Step 2b, per-edition presentation overrides. No characters change: a role override
        # only changes a block's class, and 'front' blocks move into the reader's collapsed front matter (and the
        # EPUB's notice appendix). Each override names the block by index and checks its exact text.
        'presentation': {
            'decision': 'Step 2b: centre the "by" line as a byline and move the '
                        'proofreader\'s credit line into the collapsed front matter; no characters change; the same in the EPUB.',
            'roles': {7: ('by', 'byline')},
            'front': {5: 'This etext was proofread by Martin Ward'},
        },
    },
    ('story-of-a-soul', 'pg-16772'): {
        'html': 'data/sources/gutenberg-html/pg16772-images.json',
        'out': 'data/structured/story-of-a-soul-pg-16772.json',
        'allowed_txt_only': {},
        'decision': 'Story of a Soul is built with accent-insensitive matching in the fidelity '
                    'check (the displayed text still comes from the hosted TXT) and with the italics from its own '
                    'Gutenberg HTML; verse stays as the source\'s line breaks; bracketed notes stay as plain text. '
                    'A line break next to "--" in the TXT is ignored '
                    'for comparison only, in the two places where the HTML has none).',
        'fold': True,       # accent- and ligature-insensitive block matching (fold_accents)
        'italics': True,    # the HTML's <i> spans, mapped to TXT character offsets
        'classify': 'headings',  # h1 title; h4/h5 "CHAPTER N TITLE" chapters; other h4/h5 headings; no contents guess
    },
}
# Map mode (editions batch 1, November 15, 2026): structure from the edition's existing chapter or story map
# (tools/text_pages.py, checked against the TXT by tools/build_text_pages.py), with no HTML. Only the mapped heading
# blocks get a role; nothing else is inferred.
for _wid, _ed in (('innocence-father-brown', 'pg-204-r2'), ('wisdom-father-brown', 'pg-223-r2'), ('secret-father-brown', 'pg-70175-r2'),
                  ('incredulity-father-brown', 'se-incredulity-father-brown'),
                  # editions batch 2 (November 15, 2026)
                  ('heretics', 'pg-470-r2'), ('ball-and-cross', 'pg-5265-r2'), ('man-thursday', 'pg-1695-r2'),
                  ('chesterton-francis', 'pg-63084-r2'), ('grammar-assent', 'pg-34022-r2'), ('development-doctrine', 'pg-35110'),
                  ('paradoxes-catholicism', 'pg-16309-r2'), ('life-of-teresa', 'pg-8120-r2'), ('apologia', 'pg-19690-r2'),
                  ('virgin-saints-and-martyrs', 'pg-53841-r2'),
                  # Chesterton editions (November 15, 2026)
                  ('catholic-church-conversion', 'pg-76305-r2'), ('ballad-white-horse', 'pg-1719-r2'), ('whats-wrong-world', 'pg-1717-r2'),
                  ('manalive', 'pg-1718-r2'), ('club-queer-trades', 'pg-1696'), ('short-history-england', 'pg-20897-r2'),
                  ('man-who-knew-too-much', 'pg-1720-r2'), ('flying-inn', 'pg-59239'), ('trees-of-pride', 'pg-1721'),
                  # Orthodoxy flow batch 1 (November 19, 2026)
                  ('confessions', 'pg-3296'), ('betrothed', 'pg-35155-r2'), ('revelations-divine-love', 'pg-52958'),
                  # Orthodoxy flow batch 2 (November 19, 2026)
                  ('bede-ecclesiastical-history', 'pg-38326-r2'), ('consolation-philosophy', 'pg-14328-r2'), ('abandonment', 'pg-52057-r2'),
                  # Orthodoxy flow batch 3 (November 20, 2026)
                  ('catherine-letters', 'pg-7403-r2'), ('apostolic-fathers', 'pg-77576'), ('europe-faith', 'pg-8442-r2'),
                  # Orthodoxy flow batch 4 (November 20, 2026)
                  ('idea-university', 'pg-24526-r2'), ('aquinas-prayer-contemplative', 'pg-22295-r2'), ('glories-of-mary', 'pg-72411-r2'),
                  # Councils Part 3 (November 20, 2026)
                  ('council-of-trent', 'peo-trent-1848-r2'),
                  # Chesterton polish batch 1 (November 21, 2026)
                  ('everlasting-man', 'pg-65688-r2'), ('tremendous-trifles', 'pg-8092-r2'), ('new-jerusalem', 'pg-13468'),
                  # Chesterton polish batch 2 (November 21, 2026)
                  ('charles-dickens-critical-study', 'pg-68682-r2'), ('poet-and-lunatics', 'pga-0900711'), ('return-don-quixote', 'pga-0900401'),
                  # Chesterton polish batch 3 (November 21, 2026)
                  ('william-cobbett', 'pga-0900441'), ('robert-louis-stevenson-1927', 'pga-0900631'), ('irish-impressions', 'pg-61758-r2'),
                  # Chesterton polish batch 4 (November 21, 2026)
                  ('napoleon-notting-hill', 'pg-20058-r3'), ('victorian-age-literature', 'pg-18639-r2'), ('four-faultless-felons', 'pga-0300781'),
                  # Chesterton polish batch 5 (November 21, 2026)
                  ('eugenics-other-evils', 'pg-25308-r2'), ('tales-long-bow', 'pg-69185'),
                  # Douay-Rheims Wisdom and Ecclesiasticus (November 21, 2026)
                  ('book-of-wisdom-douay-rheims', 'ebible-dra-wisdom'), ('ecclesiasticus-douay-rheims', 'ebible-dra-ecclesiasticus-r2'),
                  ('prophecy-of-ezechiel-douay-rheims', 'ebible-dra-ezechiel-r2'), ('galatians-douay-rheims', 'ebible-dra-galatians'), ('timothy-1-douay-rheims', 'ebible-dra-timothy-1'), ('philemon-douay-rheims', 'ebible-dra-philemon'), ('peter-2-douay-rheims', 'ebible-dra-peter-2'), ('john-2-douay-rheims', 'ebible-dra-john-2'), ('book-of-psalms-douay-rheims', 'ebible-dra-psalms-r3'),
                  ('gospel-of-matthew-douay-rheims', 'ebible-dra-matthew-r2'), ('gospel-of-mark-douay-rheims', 'ebible-dra-mark-r2'), ('gospel-of-luke-douay-rheims', 'ebible-dra-luke-r2'), ('gospel-of-john-douay-rheims', 'ebible-dra-john'), ('acts-douay-rheims', 'ebible-dra-acts-r2'), ('romans-douay-rheims', 'ebible-dra-romans'), ('corinthians-1-douay-rheims', 'ebible-dra-corinthians-1'), ('corinthians-2-douay-rheims', 'ebible-dra-corinthians-2-r2'), ('ephesians-douay-rheims', 'ebible-dra-ephesians'), ('philippians-douay-rheims', 'ebible-dra-philippians'), ('colossians-douay-rheims', 'ebible-dra-colossians'), ('thessalonians-1-douay-rheims', 'ebible-dra-thessalonians-1'), ('thessalonians-2-douay-rheims', 'ebible-dra-thessalonians-2'), ('timothy-2-douay-rheims', 'ebible-dra-timothy-2'), ('titus-douay-rheims', 'ebible-dra-titus'), ('hebrews-douay-rheims', 'ebible-dra-hebrews-r2'), ('james-douay-rheims', 'ebible-dra-james'), ('peter-1-douay-rheims', 'ebible-dra-peter-1'), ('john-1-douay-rheims', 'ebible-dra-john-1'), ('john-3-douay-rheims', 'ebible-dra-john-3'), ('jude-douay-rheims', 'ebible-dra-jude'), ('apocalypse-douay-rheims', 'ebible-dra-apocalypse-r2'),
                  ('book-of-genesis-douay-rheims', 'ebible-dra-genesis'), ('book-of-numbers-douay-rheims', 'ebible-dra-numbers-r2'), ('book-of-josue-douay-rheims', 'ebible-dra-josue-r2'), ('first-book-of-paralipomenon-douay-rheims', 'ebible-dra-paralipomenon-1-r2'), ('first-book-of-esdras-douay-rheims', 'ebible-dra-esdras-1-r2'), ('second-book-of-esdras-douay-rheims', 'ebible-dra-nehemias-r2'),
                  ('first-book-of-kings-douay-rheims', 'ebible-dra-kings-1-r2'), ('second-book-of-kings-douay-rheims', 'ebible-dra-kings-2-r2'), ('third-book-of-kings-douay-rheims', 'ebible-dra-kings-3-r2'), ('fourth-book-of-kings-douay-rheims', 'ebible-dra-kings-4-r2'), ('second-book-of-paralipomenon-douay-rheims', 'ebible-dra-paralipomenon-2-r2'), ('book-of-esther-douay-rheims', 'ebible-dra-esther-r2'), ('first-book-of-machabees-douay-rheims', 'ebible-dra-machabees-1'), ('second-book-of-machabees-douay-rheims', 'ebible-dra-machabees-2-r2'),
                  ('prophecy-of-isaias-douay-rheims', 'ebible-dra-isaias-r2'), ('prophecy-of-jeremias-douay-rheims', 'ebible-dra-jeremias-r2'), ('prophecy-of-baruch-douay-rheims', 'ebible-dra-baruch'),
                  ('prophecy-of-osee-douay-rheims', 'ebible-dra-osee-r2'), ('prophecy-of-jonas-douay-rheims', 'ebible-dra-jonas'), ('prophecy-of-micheas-douay-rheims', 'ebible-dra-micheas'), ('prophecy-of-aggeus-douay-rheims', 'ebible-dra-aggeus'), ('prophecy-of-zacharias-douay-rheims', 'ebible-dra-zacharias-r2'), ('lamentations-of-jeremias-douay-rheims', 'ebible-dra-lamentations'), ('prophecy-of-daniel-douay-rheims', 'ebible-dra-daniel-r2'),
                  ('prophecy-of-joel-douay-rheims', 'ebible-dra-joel'), ('prophecy-of-amos-douay-rheims', 'ebible-dra-amos'), ('prophecy-of-abdias-douay-rheims', 'ebible-dra-abdias'), ('prophecy-of-nahum-douay-rheims', 'ebible-dra-nahum'), ('prophecy-of-habacuc-douay-rheims', 'ebible-dra-habacuc'), ('prophecy-of-sophonias-douay-rheims', 'ebible-dra-sophonias'), ('prophecy-of-malachias-douay-rheims', 'ebible-dra-malachias'),
                  ('book-of-exodus-douay-rheims', 'ebible-dra-exodus-r2'), ('book-of-leviticus-douay-rheims', 'ebible-dra-leviticus-r2'), ('book-of-deuteronomy-douay-rheims', 'ebible-dra-deuteronomy-r2'), ('book-of-judges-douay-rheims', 'ebible-dra-judges-r2'),
                  # Douay-Rheims books (December 18, 2026)
                  ('book-of-ruth-douay-rheims', 'ebible-dra-ruth'), ('book-of-tobias-douay-rheims', 'ebible-dra-tobias'), ('book-of-judith-douay-rheims', 'ebible-dra-judith-r2'), ('book-of-job-douay-rheims', 'ebible-dra-job-r2'), ('book-of-proverbs-douay-rheims', 'ebible-dra-proverbs-r2'), ('ecclesiastes-douay-rheims', 'ebible-dra-ecclesiastes'), ('canticle-of-canticles-douay-rheims', 'ebible-dra-canticle'),
                  # Chesterton polish batch 6 (November 22, 2026)
                  ('robert-browning', 'pg-13342-r2'), ('superstition-divorce', 'pg-62680-r2'), ('the-defendant', 'pg-12245-r2'),
                  # Chesterton polish batch 7 (November 23, 2026)
                  ('twelve-types', 'pg-12491-r2'), ('george-bernard-shaw', 'pg-19535-r3'), ('varied-types', 'pg-14203-r2'),
                  # Chesterton polish batch 8 (November 23, 2026)
                  ('all-things-considered', 'pg-11505-r2'), ('alarms-discursions', 'pg-9656-r2'), ('miscellany-of-men', 'pg-2015-r2'),
                  # Chesterton polish batch 9 (November 23, 2026)
                  ('crimes-of-england', 'pg-11554-r2'), ('uses-of-diversity', 'pg-60057-r3'), ('fancies-versus-fads', 'pg-60164-r3'),
                  # Chesterton hand map: What I Saw in America (November 23, 2026)
                  ('what-i-saw-america', 'pg-27250-r2'),
                  # Chapter maps batch 1 (December 10, 2026)
                  ('callista', 'pg-30664-r2'), ('barbarism-of-berlin', 'pg-11560-r2'), ('jesuit-martyrs-of-canada', 'ia-jesuitmartyrsofc0000devi'),
                  # Chapter maps batch 2 (December 10, 2026)
                  ('footsteps-at-the-lock', 'fp-20090501'), ('fabiola', 'pg-62254-r2'), ('appetite-of-tyranny', 'pg-11605-r2'),
                  # Chapter maps batch 3 (December 10, 2026)
                  ('walsh-worlds-debt-catholic-church', 'pga-1100451'), ('utopia-usurers', 'pg-2134-r2'),
                  # Chapter maps batch 4 (December 11, 2026)
                  ('loss-and-gain', 'pg-24574-r2'), ('lord-world', 'pg-14021-r2'), ('come-rack', 'pg-15992-r2'), ('the-coward', 'ia-coward00bens-0'),
                  # Chapter maps batch 5: scan transcriptions that passed the read gate (December 11, 2026)
                  ('cassidy-molders-of-the-medieval-mind', 'ia-moldersofmedieva00cass-r2'), ('fichter-james-laynez', 'ia-jameslaynezjesui00fich'),
                  ('walsh-high-points-medieval-culture', 'ia-highpointsofmedi00wals-r2'),
                  ('furfey-mystery-of-iniquity', 'ia-mysteryofiniquit00furf'), ('outline-of-sanity', 'ia-outlineofsanity0000ches'),
                  # Percival, the first three councils (December 13, 2026)
                  ('seven-ecumenical-councils', 'ia-sevenecumenicalc00perc'),
                  # Schroeder, councils 8 to 18 (December 19, 2026)
                  ('disciplinary-decrees-of-the-general-councils', 'ia-disciplinarycouncils'),
                  ('disciplinary-decrees-with-history-and-commentary', 'ia-disciplinarycouncils-full'),
                  ('dogmatic-constitutions-of-the-first-vatican-council', 'ia-cu31924029359332-vatican-i-english'),
                  ('true-story-of-the-vatican-council', 'ia-a592027600mannuoft'),
                  ('dogmatic-canons-and-decrees', 'ia-dogmaticcanonsan00unknuoft-r3'),
                  # Chapter maps batch 6 (December 13, 2026)
                  ('sabatier-francis', 'pg-18787'), ('life-legends-francis', 'pg-6367-r2'),
                  # Chapter maps batch 7 (December 14, 2026)
                  ('legends-of-the-madonna', 'pg-12047-r2'), ('von-hugel-essays-addresses', 'ia-dli-ernet-476361-essays-r2'),
                  # Chapter maps batch 8 (December 17, 2026)
                  ('ayscough-faustula', 'ia-cu31924013588847'), ('catechism-of-the-council-of-trent', 'ia-thecatechismofth00donouoft-r3'),
                  ('irenaeus-against-heresies', 'ia-fivebooksofsiren42iren'), ('bernard-on-the-love-of-god', 'ia-saintbernardlove00bernuoft-r2'),
                  ('ascent-of-mount-carmel', 'ia-ascentofmountcar00johnuoft-ne'), ('dark-night-of-the-soul', 'ia-darknightofsoul00sain-ne'),
                  # Chapter maps batch 9 (December 17, 2026)
                  ('spiritual-exercises-adapted', 'pg-70790-r2'), ('sacred-legendary-art', 'pg-69581'), ('generally-speaking', 'ia-generallyspeakin00ches-r2-ocr2-r2'),
                  # Chapter maps batch 12 (December 18, 2026)
                  ('interior-castle', 'ia-interiorcastleor00tere'), ('catholic-church-history', 'pg-78085-r2'), ('ancient-lives-saint-patrick', 'pg-18482-r2'), ('child-book-of-saints', 'pg-22112-r2'), ('trial-of-john-jasper', 'pg-70690-r2'), ('anselm-proslogium-monologium-cur-deus-homo', 'ia-stanselmeproslog00anseuoft-r3'),
                  # Chapter maps batch 13 (December 18, 2026)
                  ('gkc-as-mc', 'ia-gkcasmcbeingcoll0000gkch'), ('grant-john-england', 'ia-johnenglandameri00gran'), ('meyer-ancient-irish-poetry', 'ia-selectancientiri00meye'), ('samuel-johnson-meynell', 'ia-samueljohnson00chesuoft'), ('simplicity-and-tolstoy', 'ia-simplicitytolsto00chesuoft'),
                  ('butler-eulalia-merida', 'ia-butler-1842-eulalia'),
                  # Chapter maps batch 14 (December 18, 2026)
                  ('servile-state', 'pg-64882-r2'), ('dickens-appreciations-criticisms', 'pg-22362-r2'), ('legends-of-saint-patrick', 'pg-7165-r2'), ('poems-1915', 'pg-31184-r2'), ('wild-knight', 'pg-12037-r2'), ('ballad-st-barbara', 'pg-32167-r2'), ('wine-water-song', 'pg-35115-r3'), ('greybeards-at-play', 'pg-14706-r2'), ('magic-fantastic-comedy', 'pg-19094'), ('lord-kitchener', 'pg-25795-r2'), ('divorce-versus-democracy', 'pg-62467-r2'), ('london-chesterton', 'pg-62048-r2'), ('do-we-agree', 'ia-doweagree0000gkch'),
                  # Chapter maps batch 16 (December 18, 2026)
                  ('catholic-encyclopedia-advent', 'ia-cathencyc-1907-advent'), ('catholic-encyclopedia-o-antiphons', 'ia-cathencyc-1911-o-antiphons'), ('chesterton-robert-louis-stevenson', 'ia-robertlouisstev00nicogoog'), ('william-blake', 'pg-67639'), ('g-f-watts', 'pg-64074-r2'),
                  ('butler-lives-january-march', 'pg-20450'), ('butler-lives-july', 'pg-49604'), ('on-christian-doctrine', 'ia-onchristiandoctr00augu-cd-ne'), ('baring-c', 'pga-0500731'),
                  # Chapter maps batch 15 (December 18, 2026)
                  ('charles-dickens-bookman', 'pg-61760'), ('thomas-carlyle-bookman', 'pg-71159'), ('leo-tolstoy-bookman', 'pg-62045'), ('thackeray-bookman', 'pg-62086'), ('tennyson-bookman', 'pg-61764'), ('chesterton-calendar', 'pg-45811'), ('superstitions-of-the-sceptic', 'ia-superstitionsofs0000unse-q9f6'),
                  # Chapter maps batch 17 (December 19, 2026)
                  ('queen-of-seven-swords', 'ia-queenofsevenswor0000ches'), ('sword-of-wood', 'pga-0900731'),
                  # Chapter maps batch 18 (December 19, 2026)
                  ('discourses-to-mixed-congregations', 'ia-discoursesaddres00newm-nb-r4'), ('friendship-of-christ', 'ia-friendshipofchri00bens-nb-r3'), ('of-the-love-of-god', 'ia-oftheloveofgod-nb-ocr2-r3'), ('spiritual-combat', 'ia-thespiritualcombat-nb-ocr2-r2'), ('mirror-of-perfection', 'ia-themirrorofperfection-nb-r3'), ('minor-works-of-st-teresa', 'ia-minorworksofstte00tere-nb-r4'), ('confessions-of-a-convert', 'ia-confessionsofaco00bensuoft-nb-r3'), ('fenelon-letters-to-women', 'ia-spiritualletters00fn-nb-r3'),
                  # Chapter maps batch 19 (December 19, 2026)
                  ('hopkins-poems', 'pg-22403-r2'), ('prudentius-eulalia', 'ia-thackeray-1890-eulalia'),
                  # Chapter maps batch 20 (December 19, 2026): second readings with the printed chapter headings placed (home PC)
                  ('the-thing', 'ia-thingwhyiamcatho00ches-0-r2-ocr2'), ('resurrection-of-rome', 'ia-resurrectionofro0000gilb-r2-ocr2'),
                  # batch 21 (Dec 19 2026): second readings with restored headings
                  ('introduction-to-the-devout-life', 'ia-introductiontodefran-ocr2-r4'), ('on-the-priesthood', 'ia-OnThePriesthood-ocr2-r4'), ('moore-prayer', 'ia-prayer00moor-ocr2'),
                  # batch 21, second part
                  ('way-of-perfection', 'ia-thewayofperfecti00tereuoft-ocr2-r3'), ('haas-rights-and-wrongs-in-industry', 'ia-rightswrongsinin00haas-ocr2'),
                  # batch 22 (Dec 19 2026)
                  ('dialogues-of-saint-gregory', 'ia-dialoguesofsaint00greg-ocr2-r4'),
                  # batch 23 (Dec 19 2026)
                  ('true-devotion-to-the-blessed-virgin', 'ia-atreatiseonthetruedevotion-ne'),
                  # batch 24 (Dec 19 2026)
                  ('divine-comedy', 'pg-1004-r2'),
                  # Batch 25 (December 19, 2026): The Dream of Gerontius, corrected edition pg-48927-r2 (seventeen characters restored).
                  ('dream-gerontius', 'pg-48927-r2'),
                  # Batch 26 (December 20, 2026): The Imitation of Christ (pg-1653-r2), 114 chapters under the four books.
                  ('imitation-of-christ', 'pg-1653-r2'),
                  # Batch 27 (December 20, 2026): The City of God, both volumes joined as one edition (tools/join_volumes.py), one page per book.
                  ('city-of-god', 'pg-45304-45305-r3'),
                  # Eusebius Ecclesiastical History (Cruse, Stanford 1856): map built from auto_map chapters with books and front/back matter by hand.
                  ('ecclesiastical-history-of-eusebius', 'ia-ecclesiasticalhi00euse-r2'),
                  # auto_map draft (December 21, 2026): The Great Encyclical Letters of Pope Leo XIII (ia-greatencyclicall00cath), 25 parts.
                  ('great-encyclical-letters-leo-xiii', 'ia-greatencyclicall00cath'),
                  # auto_map draft (December 21, 2026): The Life of Saint Francis (ia-lifesaintfranci02bonagoog), 17 parts.
                  ('life-of-saint-francis-bonaventure', 'ia-lifesaintfranci02bonagoog-r2'),
                  # auto_map draft (December 21, 2026): The Dialogue of St. Catherine of Siena (ia-dialogueofseraph00cath), 5 parts.
                  ('catherine-dialogue', 'ia-dialogueofseraph00cath'),
                  # auto_map draft (December 21, 2026): Parochial and Plain Sermons, Volume VII (ia-parochialplainse07newm), 17 parts.
                  ('parochial-plain-sermons-vii', 'ia-parochialplainse07newm'),
                  # auto_map draft (December 21, 2026): An Explanation of the Baltimore Catechism of Christian Doctrine (ia-explanationofbal00kink), 48 parts.
                  ('explanation-baltimore-catechism', 'ia-explanationofbal00kink-r4'),
                  # auto_map draft (December 21, 2026): The Decrees of the Vatican Council (ia-thedecreesofthe00unknuoft), 4 parts.
                  ('decrees-of-the-vatican-council', 'ia-thedecreesofthe00unknuoft-r2'),
                  # auto_map draft (December 21, 2026): How the Reformation Happened (ia-howreformationha0000bell), 9 parts.
                  ('how-the-reformation-happened', 'ia-howreformationha0000bell'),
                  # auto_map draft (December 21, 2026): Catena Aurea: Commentary on the Four Gospels (St. Luke, Part I) (ia-a6788682p103thomuoft), 10 parts.
                  ('catena-aurea-luke', 'ia-a6788682p103thomuoft-r2'),
                  # auto_map draft (December 21, 2026): Catena Aurea: Commentary on the Four Gospels (St. John, Part II) (ia-p2catenaaureacomme04thom), 6 parts.
                  ('catena-aurea-john-part-2', 'ia-p2catenaaureacomme04thom'),
                  # auto_map draft (December 21, 2026): Catena Aurea: Commentary on the Four Gospels (St. John, Part I) (ia-p1catenaaureacomme04thom), 10 parts.
                  ('catena-aurea-john-part-1', 'ia-p1catenaaureacomme04thom-r2'),
                  # auto_map draft (December 21, 2026): Catechism of the Summa Theologica (ia-catechismofsumma00pegu-nb3), 3 parts.
                  ('catechism-of-the-summa', 'ia-catechismofsumma00pegu-ne'),
                  # auto_map draft (December 21, 2026): The Wit and Wisdom of G. K. Chesterton (ia-witwisdomofgkche00ches-c1), 10 parts.
                  ('chesterton-wit-and-wisdom', 'ia-witwisdomofgkche00ches-c1'),
                  # auto_map draft (December 21, 2026): The Collected Poems of G. K. Chesterton (ia-collectedpoemsof0000ches-c1), 3 parts.
                  ('chesterton-collected-poems-1927', 'ia-collectedpoemsof0000ches-c1'),
                  # auto_map draft (December 21, 2026): The Enchiridion (ia-onchristiandoctr00augu), 3 parts.
                  ('enchiridion-augustine', 'ia-onchristiandoctr00augu-r3'),
                  # auto_map draft (December 21, 2026): On Holy Virginity (ia-onholyvirginity00ambr-nb3), 16 parts.
                  ('ambrose-on-holy-virginity', 'ia-onholyvirginity00ambr-nb3-r4'),
                  # auto_map draft (December 21, 2026): A Shilling for My Thoughts (ia-shilling191600chesuoft-c1), 26 parts.
                  ('chesterton-shilling-for-my-thoughts', 'ia-shilling191600chesuoft-c1'),
                  # auto_map draft (December 21, 2026): Catena Aurea: Commentary on the Four Gospels (St. Mark) (ia-catenaaureacomm02thom), 17 parts.
                  ('catena-aurea-mark', 'ia-catenaaureacomm02thom'),
                  # auto_map draft (December 21, 2026): On the Incarnation of the Word (ia-stathanasiusonth00athauoft), 58 parts.
                  ('athanasius-of-alexandria-on-the-incarnation-of-the-word', 'ia-stathanasiusonth00athauoft-r4'),
                  # auto_map draft (December 21, 2026): The Catholic Controversy (ia-libraryofstfranc03fran_0), 13 parts.
                  ('catholic-controversy-francis-de-sales', 'ia-libraryofstfranc03fran_0-r2'),
                  # auto_map draft (December 22, 2026): The Seven Words Spoken by Christ on the Cross (ia-sevenwordsspoken00bell), 33 parts.
                  ('seven-words-bellarmine', 'ia-sevenwordsspoken00bell-r3'),
                  # auto_map draft (December 22, 2026): Five Types (ia-30081003676057-c1), 6 parts.
                  ('chesterton-five-types', 'ia-30081003676057-c1'),
                  # auto_map draft (December 22, 2026): The Art of Thinking Well (ia-theartofthinking00balmuoft), 21 parts.
                  ('balmes-art-of-thinking-well', 'ia-theartofthinking00balmuoft-r2'),
                  # auto_map draft (December 22, 2026): The Divine Motherhood (ia-thedivinemotherh00voniuoft-nb3), 13 parts.
                  ('vonier-divine-motherhood', 'ia-thedivinemotherh00voniuoft-nb3'),
                  # auto_map draft (December 22, 2026): The Divine Eucharist: The Eucharist and Christian Perfection (ia-divineeuchariste00eyma), 15 parts.
                  ('divine-eucharist-eymard', 'ia-divineeuchariste00eyma-r3'),
                  # auto_map draft (December 22, 2026): The Collected Poems of Alice Meynell (ia-collectedpoemsof00meyniala-nb2), 9 parts.
                  ('meynell-collected-poems-1914', 'ia-collectedpoemsof00meyniala-nb2'),
                  # auto_map draft (December 22, 2026): The Book of the Lover and the Beloved (ia-bookofloverbelov00lluluoft-nb3), 2 parts.
                  ('llull-book-of-the-lover-and-the-beloved', 'ia-bookofloverbelov00lluluoft-nb3'),
                  # auto_map draft (December 22, 2026): The Scale of Perfection (ia-scaleorladderofp00hilt), 3 parts.
                  ('hilton-scale-of-perfection', 'ia-scaleorladderofp00hilt-r3'),
                  # auto_map draft (December 22, 2026): Meditations and Devotions of the Late Cardinal Newman (ia-theworksofcardinalnewmanmeditations-nb2), 60 parts.
                  ('newman-meditations-and-devotions', 'ia-theworksofcardinalnewmanmeditations-nb2-r2'),
                  # auto_map draft (December 22, 2026): On the Trinity (ia-worksofaureliusa07augu), 33 parts.
                  ('on-the-trinity-augustine', 'ia-worksofaureliusa07augu-r2'),
                  # auto_map draft (December 22, 2026): The Great Commentary of Cornelius a Lapide: S. Matthew's Gospel, Chapters X to XXI (ia-thegreatcomment02lapiuoft), 23 parts.
                  ('lapide-matthew-chapters-10-21', 'ia-thegreatcomment02lapiuoft-r2'),
                  # auto_map draft (December 22, 2026): The Great Commentary of Cornelius a Lapide: S. Luke's Gospel (ia-thegreatcommenta04lapiuoft), 24 parts.
                  ('lapide-luke', 'ia-thegreatcommenta04lapiuoft-r2'),
                  # auto_map draft (December 22, 2026): The Great Commentary of Cornelius a Lapide: S. John's Gospel, Chapters I to XI (ia-thegreatcommenta05lapiuoft), 11 parts.
                  ('lapide-john-chapters-1-11', 'ia-thegreatcommenta05lapiuoft-r2'),
                  ('lewis-life-of-st-john-of-the-cross', 'ia-lifeofstjohnofcr00lewi'),
                  ('plotinus-nature-of-the-soul-mackenna', 'ia-onnatureofsoulbe0003plot'),
                  ('hannay-wisdom-of-the-desert', 'ia-wisdomofdesert00birmrich'),
                  ('roper-life-of-sir-thomas-more', 'ia-lifeofsirthomasm00ropeuoft'),
                  ('faber-foot-of-the-cross', 'ia-a580635100fabeuoft-r2'),
                  ('knox-spiritual-aeneid', 'ia-spiritualaeneid00knoxuoft'),
                  ('maritain-prayer-and-intelligence', 'ia-prayerintelligen0000mari'),
                  ('taylor-shepherd-of-hermas', 'ia-shepherdhermas01taylgoog'),
                  ('belloc-path-to-rome', 'ia-pathtorome00bell'),
                  ('meynell-mary-mother-of-jesus', 'ia-marymotherofjes00meynuoft'),
                  ('jonas-life-of-st-columban', 'ia-lifeofstcolumban0207jona'),
                  ('wiseman-lectures-holy-week', 'ia-a615268500wiseuoft'),
                  ('paul-of-the-cross-flowers-of-the-passion', 'ia-flowersofthepassionthoughts'),
                  ('sienkiewicz-knights-of-the-cross', 'ia-theknightsofthecross'),
                  ('belloc-french-revolution', 'ia-frenchrevolution00bellrich'),
                  ('cyprian-on-the-lords-prayer', 'ia-stcyprianonlords00cypruoft'),
                  ('sheen-life-of-all-living', 'ia-lifeofalllivingp0000fult-r2'),
                  ('dante-new-life', 'ia-newlifelavitanuo00dantrich'),
                  ('oxford-conferences-on-prayer', 'ia-oxfordconference00mcna'),
                  ('meynell-rhythm-of-life', 'ia-rhythmoflifeando00meynuoft'),
                  ('knox-belief-of-catholics', 'ia-beliefofcatholic0000knox-r3'),
                  ('autobiography-ignatius-loyola', 'ia-stignatiusautobi00ignauoft-r2'),
                  # Hand-made map (December 22, 2026; -r4 December 24): La vie intellectuelle (ia-lavieintellectue00sert-ne-r4), 10 parts.
                  ('la-vie-intellectuelle-sertillanges', 'ia-lavieintellectue00sert-ne-r4'),
                  # Hand-made map (December 22, 2026): Regole della vita matrimoniale (ia-regoledellavitam00cheruoft-ne), 8 parts.
                  ('regole-della-vita-matrimoniale', 'ia-regoledellavitam00cheruoft-ne'),
                  # Hand-made map (December 23, 2026): Vie de saint Raymond de Pennafort (ia-viedesaintraymon0000cons-ne), 4 parts.
                  ('vie-de-saint-raymond-de-pennafort', 'ia-viedesaintraymon0000cons-ne'),
                  # Hand-made map (December 24, 2026): Le bienheureux Raymond de Capoue (ia-lebienheureuxray00corm-ne), 12 parts.
                  ('le-bienheureux-raymond-de-capoue', 'ia-lebienheureuxray00corm-ne'),
                  # Hand-made map (December 30, 2026): Lettere di Giovanni dalle Celle (ia-bub_gb_Y29JAAAAMAAJ-ne), 33 letters and the Osservazioni.
                  ('lettere-giovanni-dalle-celle', 'ia-bub_gb_Y29JAAAAMAAJ-ne'),
                  # Hand-made map (December 30, 2026): Cavalca's Disciplina degli spirituali (ia-disciplinadeglis00cava-ne), 88 parts.
                  ('disciplina-degli-spirituali', 'ia-disciplinadeglis00cava-ne'),
                  # auto_map draft (December 28, 2026): Letters to a Sceptic on Religious Matters (ia-letterstoascepti00balmuoft-ne), 25 parts.
                  ('balmes-letters-to-a-sceptic', 'ia-letterstoascepti00balmuoft-ne'),
                  # auto_map draft (December 28, 2026): The Glories of Divine Grace (ia-gloriesdivinegra00scheuoft), 64 parts.
                  ('glories-of-divine-grace', 'ia-gloriesdivinegra00scheuoft'),
                  ('manual-of-catholic-theology-vol-1', 'ia-manualofcatholic01scheiala'), ('manual-of-catholic-theology-vol-2', 'ia-manualofcatholic02scheiala'),
                  # Hand-made map (December 28, 2026): A Voyage to the World of Cartesius (ia-daniel-cartesius-1692-ne), 9 parts.
                  ('daniel-voyage-to-the-world-of-cartesius', 'ia-daniel-cartesius-1692-ne'),
                  # Hand-made map (December 29, 2026): Cornaeus, Ens rationis Luthero-Calvinicum (mdz-bsb11207929-ne), 11 parts.
                  ('cornaeus-ens-rationis', 'mdz-bsb11207929-ne'),
                  # Hand-made map (December 30, 2026): Cusa's De pace fidei (hab-413-theol-2f-de-pace-fidei-ne), 20 parts.
                  ('cusa-de-pace-fidei', 'hab-413-theol-2f-de-pace-fidei-ne'),
                  # auto_map draft (December 29, 2026): Treatise on Purgatory (ia-thetreatiseonpurgatory), 19 parts.
                  ('treatise-on-purgatory', 'ia-thetreatiseonpurgatory'),
                  # auto_map draft (December 29, 2026): Manual for Interior Souls (ia-manualforinterio00grouiala), 65 parts.
                  ('manual-for-interior-souls', 'ia-manualforinterio00grouiala'),
                  # auto_map draft (December 29, 2026): The Art of Dying Well (ia-theartofdyingwel00belluoft), 16 parts.
                  ('art-of-dying-well', 'ia-theartofdyingwel00belluoft'),
                  # auto_map draft (December 29, 2026): The Dolorous Passion of Our Lord Jesus Christ (ia-thedolorouspassion), 70 parts.
                  ('dolorous-passion-emmerich', 'ia-thedolorouspassion'),
                  # auto_map draft (December 29, 2026): The Sinner's Guide (ia-sinnersguide00luis), 49 parts.
                  ('sinners-guide', 'ia-sinnersguide00luis'),
                  # hand-made map (December 30, 2026): Vatican II (pl-mbuinga-vatican-ii), 12 parts.
                  ('vatican-ii-mbuinga', 'pl-mbuinga-vatican-ii'),
                  # hand-made map (December 30, 2026): Dante and Aquinas (up-ryan-dante-and-aquinas), 11 parts.
                  ('dante-and-aquinas-ryan', 'up-ryan-dante-and-aquinas'),
                  # auto_map draft (December 30, 2026): Meditations (pg-15877), 12 parts.
                  ('marcus-aurelius-meditations', 'pg-15877'),
                  ('plays-of-roswitha', 'pg-59770'),
                  # auto_map draft (December 30, 2026): Summa Contra Gentiles, Book I (ia-summacontragenti01thomuoft), 101 parts.
                  ('summa-contra-gentiles-book-1', 'ia-summacontragenti01thomuoft'),
                  # Hand-split map (December 30, 2026): Visits to the Most Holy Sacrament (ia-visitstothemosth00liguuoft), 90 parts, each of the 31 visits and 31 visits to the Blessed Virgin its own part.
                  ('visits-to-the-most-holy-sacrament', 'ia-visitstothemosth00liguuoft'),
                  # Hand-made map (December 30, 2026): The Crown of Sorrow (ia-thecrownofsorrow00gooduoft), the Harmony and 52 meditations.
                  ('crown-of-sorrow', 'ia-thecrownofsorrow00gooduoft'),
                  # auto_map draft (December 30, 2026): The Faith of Our Fathers (ia-thefaithofourfathers), 33 parts.
                  ('faith-of-our-fathers', 'ia-thefaithofourfathers'),
                  # auto_map draft (December 30, 2026): The Excellence of the Rosary (ia-theexcellenceoft00frinuoft), 11 parts.
                  ('excellence-of-the-rosary', 'ia-theexcellenceoft00frinuoft'),
                  # auto_map draft (December 30, 2026): The Sacrament of Friendship (ia-sacramentoffrien00schuuoft), 13 parts.
                  ('sacrament-of-friendship', 'ia-sacramentoffrien00schuuoft'),
                  # Hand-made map (December 30, 2026): Little Book of Eternal Wisdom (ia-littlebookofeter00seusiala-nb2).
                  ('little-book-of-eternal-wisdom', 'ia-littlebookofeter00seusiala-nb2'),
                  # auto_map draft (December 30, 2026): On Union with God (ia-onunionwithgod00albeuoft), 17 parts.
                  ('on-union-with-god-albert-the-great', 'ia-onunionwithgod00albeuoft-r2'),
                  # auto_map draft (December 30, 2026): Catechism on Modernism According to the Encyclical Pascendi Dominici Gregis (ia-catechismonmoder00lemiuoft), 7 parts.
                  ('lemius-catechism-on-modernism', 'ia-catechismonmoder00lemiuoft'),
                  # auto_map draft (December 30, 2026): Blessed Edmund Campion (ia-blessededmundcam00guin), 7 parts.
                  ('guiney-blessed-edmund-campion', 'ia-blessededmundcam00guin'),
                  # Temporarily withdrawn 2027-01-01 pending full scan proofreading repair (295 slips):
                  # ('manning-grounds-of-faith', 'ia-thegroundsoffait00edwauoft'),
                  # auto_map draft (December 30, 2026): The Mystical Knowledge of God (ia-mysticalknowledg00loui), 9 parts.
                  ('mystical-knowledge-of-god-louismet', 'ia-mysticalknowledg00loui'),
                  # auto_map draft (December 30, 2026): Ye Are Christ's: Eighty-four Considerations for Boys (ia-yearechrists00rickuoft), 84 parts.
                  ('ye-are-christs-rickaby', 'ia-yearechrists00rickuoft-r2'),
                  # auto_map draft (December 30, 2026): Sin and Its Consequences (ia-a591995600mannuoft), 8 parts.
                  ('manning-sin-and-its-consequences', 'ia-a591995600mannuoft-r2'),
                  # auto_map draft (December 30, 2026): The Four Great Evils of the Day (ia-a591664700mannuoft), 4 parts.
                  ('manning-four-great-evils-of-the-day', 'ia-a591664700mannuoft'),
                  # auto_map draft (December 30, 2026): The True and the False Infallibility of the Popes (ia-a581640200fessuoft), 5 parts.
                  ('true-and-false-infallibility-of-the-popes-fessler', 'ia-a581640200fessuoft'),
                  # auto_map draft (December 30, 2026): The Secret of Mary (ia-the_secret_of_mary_1926-louis_marie_grignon_de_montfort), 22 parts, set by hand from the printed headings.
                  ('the-secret-of-mary-montfort', 'ia-the_secret_of_mary_1926-louis_marie_grignon_de_montfort'),
                  # auto_map draft (December 31, 2026): Before the Most Holy (Coram Sanctissimo) (pg-76888), 41 parts.
                  ('before-the-most-holy', 'pg-76888'),
                  # auto_map draft (December 31, 2026): The Kiss to the Leper (pg-69443), 17 parts.
                  ('kiss-to-the-leper', 'pg-69443'),
                  # Pellico, My Ten Years' Imprisonment (pg-2792), 99 parts, notes after their chapters (January 2, 2027).
                  ('pellico-my-prisons', 'pg-2792'),
                  # auto_map draft (January 2, 2027): The Cathedral (pg-15067), 16 parts.
                  ('the-cathedral-huysmans', 'pg-15067'),
                  # Hand-made map (January 2, 2027): The Dialogues of Plato, vol. II (pg-76464), 23 parts.
                  ('plato-dialogues-jowett-vol-2', 'pg-76464'),
                  # Hand-made map (January 2, 2027): Quo Vadis (pg-2853), introductory, 73 chapters, epilogue.
                  ('quo-vadis', 'pg-2853'),
                  # Hand-made map (January 2, 2027): Moral Philosophy (pg-8103), two prefaces, 18 chapters in three parts, appendix.
                  ('moral-philosophy-rickaby', 'pg-8103'),
                  ('baring-gould-lives-january', 'pg-46947-r2'), ('baring-gould-lives-february', 'pg-45604-r2'), ('baring-gould-lives-march', 'pg-48395-r2')):
    EDITIONS[(_wid, _ed)] = {'mode': 'map', 'out': 'data/structured/%s-%s.json' % (_wid, _ed)}

# Summa mode (December 20, 2026): the Summa has five hosted editions, one per part, and its own index of questions and
# articles (tools/build_summa.py, data/summa.json) instead of a chapter map. Each part's structure comes from that index, so
# each part can be one EPUB and PDF: a chapter per question, the printed treatise headings as groups, an anchor per article.
import build_summa as _BS  # noqa: E402
for _p in _BS.PARTS:
    EDITIONS[(_BS.WORK, _p[4])] = {'mode': 'summa', 'out': 'data/structured/%s-%s.json' % (_BS.WORK, _p[4])}


def norm(s):
    s = unicodedata.normalize('NFC', html.unescape(s))
    return re.sub(r'\s+', ' ', s).strip()


# The only typographic difference the gate accepts between Gutenberg's HTML and its TXT: the HTML sets an em dash
# where the plain-text file has two hyphens. Each one is counted in the gate report; nothing else is folded.
TYPOGRAPHIC = (('\u2014', '--'),)


LIGATURES = {'æ': 'ae', 'Æ': 'AE', 'œ': 'oe', 'Œ': 'OE'}


def fold_accents(s):
    """Accent-insensitive form (owner decision for Story of a Soul, November 14, 2026): the pinned HTML drops accents
    and ligatures that the TXT keeps (Therese for Thérèse, anaemia for anæmia). Used only to match blocks; the
    displayed text always comes from the TXT."""
    s = ''.join(LIGATURES.get(c, c) for c in s)
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def match_key(s, fold=False):
    s = norm(s)
    for a, b in TYPOGRAPHIC:
        s = s.replace(a, b)
    # Story of a Soul: the TXT marks italics with _underscores_ where the HTML uses <i>; both are dropped for matching.
    # Spaces next to "--" are ignored too: the TXT's hard wraps can put a line break before "--" where the HTML has
    # none (two places in Story of a Soul; counted in the gate report).
    return re.sub(r'\s*--\s*', '--', re.sub(r'\s+', ' ', fold_accents(s).replace('_', ''))).strip() if fold else s


def txt_blocks(path):
    raw = (ROOT / path).read_text(encoding='utf-8-sig').replace('\r', '')
    return [p.strip() for p in re.split(r'\n\s*\n', raw) if p.strip()]


class Body(HTMLParser):
    """Collect block-level elements (headings and paragraphs) in document order, with their text and line breaks."""
    BLOCK = {'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'pre'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.cur, self.marks = [], None, {'i': 0, 'em': 0, 'b': 0, 'br': 0}

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOCK and self.cur is None:
            self.cur = {'tag': tag, 'id': dict(attrs).get('id'), 'text': '', 'br': 0, 'it': [], 'open': []}
        elif tag == 'br' and self.cur is not None:
            self.cur['br'] += 1
            self.cur['text'] += '\n'
        if tag in self.marks:
            self.marks[tag] += 1
        if tag in ('i', 'em') and self.cur is not None:
            self.cur['open'].append(len(self.cur['text']))

    def handle_endtag(self, tag):
        if tag in ('i', 'em') and self.cur is not None and self.cur['open']:
            a = self.cur['open'].pop()
            if not self.cur['open']:
                self.cur['it'].append([a, len(self.cur['text'])])
        if self.cur is not None and tag == self.cur['tag']:
            self.blocks.append(self.cur)
            self.cur = None

    def handle_data(self, data):
        if self.cur is not None:
            self.cur['text'] += data


def html_body(rec):
    data = gzip.decompress((ROOT / rec['file']).read_bytes())
    assert hashlib.sha256(data).hexdigest() == rec['sha256'], 'pinned HTML does not match its recorded checksum'
    doc = data.decode('utf-8')
    a, b = doc.find('*** START OF'), doc.find('*** END OF')
    assert a > 0 and b > a, 'Gutenberg markers not found in the HTML'
    doc = doc[doc.find('</', a):b]  # from the element closing the START marker line
    p = Body()
    p.feed(doc)
    return [x for x in p.blocks if norm(x['text'])], p.marks


ROMAN = re.compile(r'^(?P<num>[IVXLC]+)\.?\s+(?P<title>.+)$')


CHAPTER = re.compile(r'^CHAPTER (?P<num>[IVXL]+)\.? (?P<title>.+)$')


def classify(h, k, blocks, mode=None):
    """Role of one HTML block, from its own tag and position only (no inference about verse or emphasis)."""
    t, txt = h['tag'], norm(h['text'])
    if mode == 'headings':  # Story of a Soul: heading levels are inconsistent (h4 and h5), so only the tag family counts
        if t == 'h1':
            return {'role': 'title'}
        if t in ('h2', 'h3', 'h4', 'h5', 'h6'):
            m = CHAPTER.match(txt)
            if m:
                return {'role': 'chapter', 'num': m.group('num'), 'title': m.group('title').title()}
            return {'role': 'heading', 'level': 2}
        return {'role': 'paragraph'}
    if t == 'p' and h['br'] >= 3:
        return {'role': 'contents'}
    if t in ('h1', 'h2'):
        return {'role': 'heading', 'level': 1}
    if t == 'h3':
        m = ROMAN.match(txt)
        if m:
            return {'role': 'chapter', 'num': m.group('num'), 'title': m.group('title')}
        return {'role': 'title'}
    if t in ('h4', 'h5', 'h6'):
        return {'role': 'byline'}
    return {'role': 'paragraph'}


def _skeleton(text, skip):
    """(comparable characters, index of each in text): whitespace and characters in skip dropped, accents folded."""
    chars, idx = [], []
    for n, c in enumerate(text):
        if c.isspace() or c in skip:
            continue
        for f in fold_accents(c).replace('\u2014', '--'):
            chars.append(f)
            idx.append(n)
    return ''.join(chars), idx


def italic_spans(rows, H, B):
    """Map each HTML <i> span to [block, start, end] in the TXT block, character by character on a skeleton that
    ignores whitespace, underscores, accents, and the em-dash spelling. Spans the TXT already marks with paired
    underscores (auto_layout.underscore_spans) are left to that marking."""
    from auto_layout import underscore_spans
    out, report = [], {'htmlSpans': 0, 'mapped': 0, 'alreadyUnderscored': 0, 'unmapped': 0}
    for r in rows:
        if r.get('part') == 2:
            continue
        parts, it, at = H[r['k']:r['k'] + r['span']], [], 0
        for x in parts:
            it += [[a + at, b + at] for a, b in x['it']]
            at += len(x['text']) + 1
        if not it:
            continue
        htxt = ' '.join(x['text'] for x in parts)
        bl = [r['block']] + ([r['also']] if r.get('also') else [])
        hs, hidx = _skeleton(htxt, '_')  # underscores in the HTML are rules, not markers
        ts, tidx, tblk = '', [], []
        for b in bl:
            c, i = _skeleton(B[b], '_')
            ts, tidx, tblk = ts + c, tidx + i, tblk + [b] * len(i)
        under = {b: underscore_spans(B[b]) for b in bl}
        for a, b in it:
            report['htmlSpans'] += 1
            sa = next((n for n, i in enumerate(hidx) if i >= a), None)
            sb = next((n for n in range(len(hidx) - 1, -1, -1) if hidx[n] < b), None)
            if hs != ts or sa is None or sb is None or sb < sa:
                report['unmapped'] += 1
                continue
            if tblk[sa] != tblk[sb]:
                report['unmapped'] += 1
                continue
            blk, ta, tb = tblk[sa], tidx[sa], tidx[sb] + 1
            if any(ua <= ta and tb <= ub for ua, ub in under[blk]):
                report['alreadyUnderscored'] += 1
                continue
            if '_' in B[blk][ta:tb]:
                report['unmapped'] += 1
                continue
            if ta and tb < len(B[blk]) and B[blk][ta - 1] == '_' and B[blk][tb] == '_':
                out.append([blk, ta - 1, tb + 1, 1])  # the TXT's own underscores, which auto layout could not pair: kept, hidden on screen
            else:
                out.append([blk, ta, tb])
            report['mapped'] += 1
    return out, report


def build_map(work, edition, spec, write=True):
    import build_text_pages as BTP, text_pages as TP
    lib = json.loads((ROOT / 'data/library.json').read_text())
    w = next(x for x in lib['works'] if x['id'] == work)
    e = next(x for x in w['editions'] if x['id'] == edition)
    problems = []
    tb = (ROOT / e['text']).read_bytes()
    if hashlib.sha256(tb).hexdigest() != e['sha256']:
        problems.append('TXT checksum differs from data/library.json')
    B = txt_blocks(e['text'])
    tp = TP.WORKS[work]
    assert tp['edition'] == edition
    items = BTP.items_for(work, tp, BTP.split_text(tb.decode('utf-8')))
    start = next(i for i, b in enumerate(B) if re.search(r'\*\*\* ?START OF', b))
    end = next(i for i, b in enumerate(B) if re.search(r'\*\*\* ?END OF', b))
    for x in items:
        if not (start < x['heading'] < end):
            problems.append('heading %d is outside the text body' % x['heading'])
    out = {
        'note': 'Generated by tools/structure_text.py (map mode). Structure only, keyed to block indexes of the hosted TXT: '
                'the mapped heading blocks of tools/text_pages.py. No body text is stored here and renderers take every character from the TXT.',
        'work': work, 'edition': edition,
        'decision': 'Structure from the edition\'s chapter or story map; only the mapped headings get a role.',
        'txt': {'file': e['text'], 'sha256': e['sha256'], 'blocks': len(B), 'bodyStart': start + 1, 'bodyEnd': end - 1},
        'source': 'chapter map (tools/text_pages.py), %d %s' % (len(items), tp['nouns'].lower()),
        # the heading block is the chapter; a separate title line under it and a division heading between parts
        # ("PART II.") are headings; plate captions and rules between parts get no role
        'blocks': sorted([{'block': x['heading'], 'role': 'chapter'} for x in items]
                         + [{'block': i, 'role': 'heading'} for x in items for i in x.get('titleBlocks', [])]
                         + [{'block': i, 'role': 'heading'} for x in items for i in x.get('before', [])
                            if re.search(r'[A-Za-z]', B[i]) and not B[i].startswith('[')], key=lambda r: r['block']),
        'chapters': [dict({'num': x['num'], 'title': x['title'], 'heading': x['heading'], 'start': x['start'], 'end': x['end'], 'words': x['words']},
                          **({'before': x['before']} if x.get('before') else {})) for x in items],
        'presentation': None, 'formatting': None,
        'gate': {'mode': 'map', 'headings': len(items), 'wordChanges': 0, 'passed': not problems},
    }
    if write and not problems:
        (ROOT / spec['out']).write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    return out, problems


def build_summa(work, edition, spec, write=True):
    """One part of the Summa from the Summa index: a chapter per question (from its "QUESTION N" line to its last block),
    a treatise heading printed between two questions carried before the question it opens, and an anchor per article."""
    lib = json.loads((ROOT / 'data/library.json').read_text())
    w = next(x for x in lib['works'] if x['id'] == work)
    e = next(x for x in w['editions'] if x['id'] == edition)
    slug, token, name, latin, _ed, _na, count = next(p for p in _BS.PARTS if p[4] == edition)
    d, _known = _BS.parse(slug, token, e, count)  # checks the TXT checksum, the question sequence and the article totals
    B = txt_blocks(e['text'])
    problems = []
    marker = next((i for i, b in enumerate(B) if re.search(r'\*\*\* ?START OF', b)), None)
    lo = marker + 1 if marker is not None else d['start']  # the Supplement has no start marker: its body opens at its title block
    end = d['end']
    opens = {t['questions'][0]: t['title'] for t in d['treatises']}
    chapters, roles, prev = [], {}, None
    for q in d['questions']:
        before = list(range(prev + 1, q['heading'])) if prev is not None else []
        if not lo <= q['heading'] < end:
            problems.append('question %d is outside the text body' % q['n'])
        roles[q['heading']] = 'chapter'
        if Q_LINE.match(B[q['heading']]) and q['prologue'][0] == q['heading'] + 2:
            roles[q['heading'] + 1] = 'heading'  # the question's title, under its "QUESTION N" line
        for i in before:
            roles[i] = 'heading'
        arts = []
        for a in q['articles']:
            if a.get('untitled'):
                continue  # a one-article question printed without an article heading
            roles[a['heading']] = 'heading'
            if a['start'] == a['heading'] + 2:
                roles[a['heading'] + 1] = 'heading'
            arts.append({'block': a['heading'], 'id': 'a%d' % a['n'], 'title': 'Article %d. %s' % (a['n'], a['title'])})
        chapters.append(dict({'num': 'Question %d' % q['n'], 'title': q['title'], 'heading': q['heading'], 'start': q['heading'], 'end': q['end'],
                              'words': sum(len(B[i].split()) for i in range(q['heading'], q['end'] + 1))},
                             **({'before': before} if before else {}), **({'group': opens[q['n']]} if q['n'] in opens else {}),
                             **({'anchors': arts} if arts else {})))
        prev = q['end']
    if prev != end - 1:
        problems.append('blocks after the last question')
    out = {
        'note': 'Generated by tools/structure_text.py (Summa mode). Structure only, keyed to block indexes of the hosted TXT: '
                'the questions, treatise headings and articles of tools/build_summa.py. No body text is stored here and renderers take every character from the TXT.',
        'work': work, 'edition': edition, 'title': '%s: %s' % (w['title'], name), 'part': name,
        'decision': 'Structure from the Summa index: a chapter per question, grouped under the treatise headings printed in the text, with an anchor per article.',
        'txt': {'file': e['text'], 'sha256': e['sha256'], 'blocks': len(B), 'bodyStart': lo, 'bodyEnd': end - 1},
        'source': 'Summa index (tools/build_summa.py), %d questions, %d articles' % (len(chapters), sum(len(q['articles']) for q in d['questions'])),
        'blocks': [{'block': i, 'role': r} for i, r in sorted(roles.items())],
        'chapters': chapters,
        'presentation': None, 'formatting': None,
        'gate': {'mode': 'summa', 'headings': len(chapters), 'wordChanges': 0, 'passed': not problems},
    }
    if write and not problems:
        (ROOT / spec['out']).write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    return out, problems


def build(work, edition, spec, write=True):
    if spec.get('mode') == 'map':
        return build_map(work, edition, spec, write)
    if spec.get('mode') == 'summa':
        return build_summa(work, edition, spec, write)
    lib = json.loads((ROOT / 'data/library.json').read_text())
    w = next(x for x in lib['works'] if x['id'] == work)
    e = next(x for x in w['editions'] if x['id'] == edition)
    tb = (ROOT / e['text']).read_bytes()
    problems = []
    if hashlib.sha256(tb).hexdigest() != e['sha256']:
        problems.append('TXT checksum differs from data/library.json')
    B = txt_blocks(e['text'])
    start = next(i for i, b in enumerate(B) if re.search(r'\*\*\* ?START OF', b))
    end = next(i for i, b in enumerate(B) if re.search(r'\*\*\* ?END OF', b))
    rec = json.loads((ROOT / spec['html']).read_text())
    H, marks = html_body(rec)

    # Gate 2: in-order, word-for-word alignment of every HTML block to one TXT block.
    rows, cur, k, dashes, joined, split = [], start + 1, 0, 0, [], []
    fold = bool(spec.get('fold'))
    keys = {i: match_key(B[i], fold) for i in range(start + 1, end)}
    while k < len(H):
        h, hit = H[k], None
        # one HTML block, or up to three consecutive ones that the HTML splits where the TXT keeps one paragraph
        for span in (1, 2, 3):
            want = match_key(' '.join(x['text'] for x in H[k:k + span]), fold)
            j = next((i for i in range(cur, end) if keys[i] == want), None)
            if j is not None:
                hit = (j, span, want)
                break
        if hit is None and fold:
            # the TXT splits one HTML paragraph into two consecutive blocks (Story of a Soul has one such place)
            want = match_key(h['text'], fold)
            j = next((i for i in range(cur, end - 1) if keys[i] + ' ' + keys[i + 1] == want), None)
            if j is not None:
                split.append({'blocks': [j, j + 1], 'html': h['id'] or h['tag']})
                rows.append(dict(classify(h, k, H, spec.get('classify')), block=j, html=h['id'] or h['tag'], words=len(B[j].split()), k=k, span=1, also=j + 1))
                rows.append(dict(role='paragraph', block=j + 1, html=h['id'] or h['tag'], words=len(B[j + 1].split()), k=k, span=1, part=2))
                cur, k = j + 2, k + 1
                continue
        if hit is None:
            problems.append('HTML block %d (%s %s) has no TXT block with the same words after %d: %r' % (k, h['tag'], h['id'], cur, norm(h['text'])[:70]))
            k += 1
            continue
        j, span, want = hit
        dashes += sum(norm(x['text']).count('\u2014') for x in H[k:k + span])
        if span > 1:
            joined.append({'block': j, 'html': [x['id'] or x['tag'] for x in H[k:k + span]]})
        rows.append(dict(classify(h, k, H, spec.get('classify')), block=j, html=h['id'] or h['tag'], words=len(want.split()), k=k, span=span))
        cur, k = j + 1, k + span
    # Gate 3: coverage of the TXT body.
    covered = {r['block'] for r in rows}
    for i in range(start + 1, end):
        if i not in covered and str(i) not in spec['allowed_txt_only']:
            problems.append('TXT block %d is not in the HTML body: %r' % (i, B[i][:70]))
    # Gate 4: the Chapter IV pilot carried over unchanged and still valid.
    f = e.get('readerFormatting')
    try:
        validate_formatting(e, B)
    except AssertionError as err:
        problems.append('readerFormatting no longer validates: %s' % err)

    folded = sum(1 for r in rows if fold and match_key(B[r['block']]) != match_key(' '.join(x['text'] for x in H[r['k']:r['k'] + r['span']])))
    underscored = sum(1 for r in rows if fold and '_' in B[r['block']])
    dash_space = sum(1 for r in rows if fold and re.search(r'\s--|--\s', match_key(B[r['block']]).replace('_', '')) and not re.search(r'\s--|--\s', match_key(' '.join(x['text'] for x in H[r['k']:r['k'] + r['span']]))))
    em, em_report = (italic_spans(rows, H, B) if spec.get('italics') else ([], None))
    if em_report and em_report['unmapped']:
        problems.append('%d HTML italic spans could not be mapped to the TXT' % em_report['unmapped'])
    # Step 2b: presentation overrides, each checked against the exact TXT block.
    pres = spec.get('presentation') or {}
    overrides = []
    for b, (text, role) in sorted(pres.get('roles', {}).items()):
        r = next((x for x in rows if x['block'] == b), None)
        if r is None or B[b] != text:
            problems.append('presentation override for block %d does not match the TXT: %r' % (b, B[b][:40]))
            continue
        overrides.append({'block': b, 'role': role, 'was': r['role']})
        r['role'] = role
    front = []
    for b, prefix in sorted(pres.get('front', {}).items()):
        if not B[b].startswith(prefix) or not (start < b < end):
            problems.append('front-matter override for block %d does not match the TXT: %r' % (b, B[b][:40]))
            continue
        front.append(b)
    if front and front != list(range(start + 1, start + 1 + len(front))):
        problems.append('front-matter blocks must follow the START marker directly: %r' % front)
    chapters, ch = [], [r for r in rows if r['role'] == 'chapter']
    if spec.get('classify') == 'headings':
        # a chapter ends at the next chapter or heading (Story of a Soul: "END OF THE AUTOBIOGRAPHY" closes Chapter XI);
        # its label is taken from the TXT block, which keeps the accents the HTML drops
        small = {'a', 'an', 'and', 'of', 'the', 'to', 'in', 'on', 'for'}
        for r in ch:
            m = CHAPTER.match(norm(B[r['block']]))
            r['title'] = ' '.join(w.capitalize() if n == 0 or w.lower() not in small else w.lower() for n, w in enumerate(m.group('title').split()))
    stops = sorted(x['block'] for x in rows if x['role'] in ('chapter', 'heading')) if spec.get('classify') == 'headings' else None
    for n, r in enumerate(ch):
        last = (ch[n + 1]['block'] - 1) if n + 1 < len(ch) else max(x['block'] for x in rows)
        if stops:
            last = min([b - 1 for b in stops if b > r['block']] + [last])
        body = [x for x in rows if r['block'] < x['block'] <= last and x['role'] == 'paragraph']
        chapters.append({'num': r['num'], 'title': r['title'], 'heading': r['block'], 'start': body[0]['block'] if body else r['block'],
                         'end': last, 'paragraphs': len(body), 'words': sum(x['words'] for x in body)})
    out = {
        'note': 'Generated by tools/structure_text.py. Structure only, keyed to block indexes of the hosted TXT; '
                'no body text is stored here (only chapter labels) and renderers take every character from the TXT. Do not edit by hand.',
        'work': work, 'edition': edition,
        'decision': spec.get('decision', 'The hosted edition\'s own HTML (#130), structure only; nothing from #16769.'),
        'txt': {'file': e['text'], 'sha256': e['sha256'], 'blocks': len(B), 'bodyStart': start + 1, 'bodyEnd': end - 1},
        'html': {'file': rec['file'], 'sha256': rec['sha256'], 'url': rec['url'], 'retrieved': rec['retrieved'],
                 'markup': {'italics': marks['i'] + marks['em'], 'bold': marks['b'], 'lineBreaks': marks['br']}},
        'blocks': [{k: r[k] for k in ('block', 'role', 'num', 'title', 'level') if k in r} for r in rows],
        'emphasis': ({'source': 'the pinned HTML\'s <i> spans, as [block, start, end] offsets into the TXT block ([block, start, end, 1] when the span includes the TXT\'s own underscores, which stay in the text and are hidden on screen); spans auto layout already shows from paired underscores are left to it',
                      'spans': em, 'report': em_report} if spec.get('italics') else None),
        'chapters': chapters,
        'presentation': ({'decision': pres['decision'], 'roles': overrides, 'front': front} if pres else None),
        'formatting': ({'source': 'data/library.json readerFormatting (scan-verified Chapter IV pilot, unchanged)',
                        'evidence': f['evidence'], 'verse': f['verse'], 'emphasis': f.get('emphasis', [])} if f else None),
        'gate': {'htmlBlocks': len(H), 'matched': len(rows), 'txtBodyBlocks': end - start - 1, 'uncovered': [],
                 'wordChanges': 0, 'typographic': dict({'em dash in HTML = two hyphens in TXT': dashes}, **({'accents, ligatures, or TXT underscores folded (blocks)': folded, 'TXT blocks with underscores for the HTML italics': underscored, 'line break next to two hyphens in TXT (blocks)': dash_space} if fold else {})),
                 'joinedHtmlBlocks': joined, **({'splitTxtBlocks': split} if split else {}), 'passed': not problems},
    }
    if write and not problems:
        p = ROOT / spec['out']
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    return out, problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    bad = 0
    for (work, edition), spec in EDITIONS.items():
        out, problems = build(work, edition, spec, write=not a.check)
        g = out['gate']
        if g.get('mode') == 'map':
            print('%s/%s: map mode, %d headings from the chapter map' % (work, edition, g['headings']))
        elif g.get('mode') == 'summa':
            print('%s/%s: Summa mode, %d questions from the Summa index' % (work, edition, g['headings']))
        else:
            print('%s/%s: %d HTML blocks, %d matched to TXT blocks, %d TXT body blocks, %d chapters, italics in source HTML: %d'
                  % (work, edition, g['htmlBlocks'], g['matched'], g['txtBodyBlocks'], len(out['chapters']), out['html']['markup']['italics']))
        for p in problems:
            print('  GATE FAIL:', p)
        if a.check and not problems:
            stored = json.loads((ROOT / spec['out']).read_text())
            if stored != out:
                print('  GATE FAIL: %s is out of date; run tools/structure_text.py' % spec['out'])
                problems.append('stale')
        bad += bool(problems)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
