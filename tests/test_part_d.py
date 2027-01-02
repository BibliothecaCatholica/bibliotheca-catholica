"""Part D, beautiful editions (Orthodoxy pilot): title-page work page, chapter openers and endings, book paragraphs.
On chapter pages the chapter opener replaces what was above the text. Covers: design C (tests/test_covers.py)."""
import json, re, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_static as BS  # noqa: E402
import build_text_pages as BTP  # noqa: E402

TP = json.loads((ROOT / 'data/text-pages.json').read_text())['works']


def main(p):
    s = (ROOT / p).read_text()
    return s[s.index('<main'):s.index('</main>')]


class PartD(unittest.TestCase):
    def test_designed_editions(self):
        # Orthodoxy pilot, batch 1 (Story of a Soul, the four Father Brown collections), and batch 2 (ten editions), November 15, 2026
        self.assertEqual(set(BTP.PART_D), {'seven-ecumenical-councils',  # December 13, 2026
                                           'disciplinary-decrees-of-the-general-councils',  # December 19, 2026
                                           'disciplinary-decrees-with-history-and-commentary',  # December 21, 2026
                                           'dogmatic-constitutions-of-the-first-vatican-council',  # December 19, 2026
                                           'true-story-of-the-vatican-council', 'dogmatic-canons-and-decrees',  # December 21, 2026
                                           'orthodoxy', 'story-of-a-soul', 'innocence-father-brown', 'wisdom-father-brown',
                                           'secret-father-brown', 'incredulity-father-brown', 'heretics', 'ball-and-cross',
                                           'man-thursday', 'chesterton-francis', 'grammar-assent', 'development-doctrine',
                                           'paradoxes-catholicism', 'life-of-teresa', 'apologia', 'virgin-saints-and-martyrs',
                                           # Chesterton editions, November 15, 2026
                                           'catholic-church-conversion', 'ballad-white-horse',
                                           'whats-wrong-world', 'short-history-england', 'man-who-knew-too-much', 'flying-inn',
                                           'trees-of-pride', 'manalive', 'club-queer-trades',
                                           # Orthodoxy flow batch 1, November 19, 2026
                                           'confessions', 'betrothed', 'revelations-divine-love',
                                           # Orthodoxy flow batch 2, November 19, 2026
                                           'bede-ecclesiastical-history', 'consolation-philosophy', 'abandonment',
                                           # Orthodoxy flow batch 3, November 20, 2026
                                           'catherine-letters', 'apostolic-fathers', 'europe-faith',
                                           # Orthodoxy flow batch 4, November 20, 2026
                                           'idea-university', 'aquinas-prayer-contemplative', 'glories-of-mary',
                                           # Councils Part 3, November 20, 2026
                                           'council-of-trent',
                                           # Chesterton polish batch 1 (November 21, 2026)
                                           'everlasting-man', 'tremendous-trifles', 'new-jerusalem',
                                           # Chesterton polish batch 2 (November 21, 2026)
                                           'charles-dickens-critical-study', 'poet-and-lunatics', 'return-don-quixote',
                                           # Chesterton polish batch 3 (November 21, 2026)
                                           'william-cobbett', 'robert-louis-stevenson-1927', 'irish-impressions',
                                           # Chesterton polish batch 4 (November 21, 2026)
                                           'napoleon-notting-hill', 'victorian-age-literature', 'four-faultless-felons',
                                           # Chesterton polish batch 5 (November 21, 2026)
                                           'eugenics-other-evils', 'tales-long-bow',
                                           # Douay-Rheims Wisdom and Ecclesiasticus (November 21, 2026)
                                           'book-of-wisdom-douay-rheims', 'ecclesiasticus-douay-rheims',
                                           'prophecy-of-ezechiel-douay-rheims', 'galatians-douay-rheims', 'timothy-1-douay-rheims', 'philemon-douay-rheims', 'peter-2-douay-rheims', 'john-2-douay-rheims', 'book-of-psalms-douay-rheims',
                                           'gospel-of-matthew-douay-rheims', 'gospel-of-mark-douay-rheims', 'gospel-of-luke-douay-rheims', 'gospel-of-john-douay-rheims', 'acts-douay-rheims', 'romans-douay-rheims', 'corinthians-1-douay-rheims', 'corinthians-2-douay-rheims', 'ephesians-douay-rheims', 'philippians-douay-rheims', 'colossians-douay-rheims', 'thessalonians-1-douay-rheims', 'thessalonians-2-douay-rheims', 'timothy-2-douay-rheims', 'titus-douay-rheims', 'hebrews-douay-rheims', 'james-douay-rheims', 'peter-1-douay-rheims', 'john-1-douay-rheims', 'john-3-douay-rheims', 'jude-douay-rheims', 'apocalypse-douay-rheims',
                                           'book-of-genesis-douay-rheims', 'book-of-numbers-douay-rheims', 'book-of-josue-douay-rheims', 'first-book-of-paralipomenon-douay-rheims', 'first-book-of-esdras-douay-rheims', 'second-book-of-esdras-douay-rheims',
                                           'first-book-of-kings-douay-rheims', 'second-book-of-kings-douay-rheims', 'third-book-of-kings-douay-rheims', 'fourth-book-of-kings-douay-rheims', 'second-book-of-paralipomenon-douay-rheims', 'book-of-esther-douay-rheims', 'first-book-of-machabees-douay-rheims', 'second-book-of-machabees-douay-rheims',
                                           'prophecy-of-isaias-douay-rheims', 'prophecy-of-jeremias-douay-rheims', 'prophecy-of-baruch-douay-rheims',
                                           'prophecy-of-osee-douay-rheims', 'prophecy-of-jonas-douay-rheims', 'prophecy-of-micheas-douay-rheims', 'prophecy-of-aggeus-douay-rheims', 'prophecy-of-zacharias-douay-rheims', 'lamentations-of-jeremias-douay-rheims', 'prophecy-of-daniel-douay-rheims',
                                           'prophecy-of-joel-douay-rheims', 'prophecy-of-amos-douay-rheims', 'prophecy-of-abdias-douay-rheims', 'prophecy-of-nahum-douay-rheims', 'prophecy-of-habacuc-douay-rheims', 'prophecy-of-sophonias-douay-rheims', 'prophecy-of-malachias-douay-rheims',
                                           'book-of-exodus-douay-rheims', 'book-of-leviticus-douay-rheims', 'book-of-deuteronomy-douay-rheims', 'book-of-judges-douay-rheims',
                                           'book-of-ruth-douay-rheims', 'book-of-tobias-douay-rheims', 'book-of-judith-douay-rheims', 'book-of-job-douay-rheims', 'book-of-proverbs-douay-rheims', 'ecclesiastes-douay-rheims', 'canticle-of-canticles-douay-rheims',
                                           # Chesterton polish batch 6 (November 22, 2026)
                                           'robert-browning', 'superstition-divorce', 'the-defendant',
                                           # Chesterton polish batch 7 (November 23, 2026)
                                           'twelve-types', 'george-bernard-shaw', 'varied-types',
                                           # Chesterton polish batch 8 (November 23, 2026)
                                           'all-things-considered', 'alarms-discursions', 'miscellany-of-men',
                                           # Chesterton polish batch 9 (November 23, 2026)
                                           'crimes-of-england', 'uses-of-diversity', 'fancies-versus-fads',
                                           # Chesterton hand map: What I Saw in America (November 23, 2026)
                                           'what-i-saw-america',
                                           # Chapter maps batch 1 (December 10, 2026)
                                           'callista', 'barbarism-of-berlin', 'jesuit-martyrs-of-canada',
                                           # Chapter maps batch 2 (December 10, 2026)
                                           'footsteps-at-the-lock', 'fabiola', 'appetite-of-tyranny',
                                           # Chapter maps batch 3 (December 10, 2026)
                                           'walsh-worlds-debt-catholic-church', 'utopia-usurers',
                                           # Chapter maps batch 4 (December 11, 2026)
                                           'loss-and-gain', 'lord-world', 'come-rack', 'the-coward',
                                           # Chapter maps batch 5 (December 11, 2026)
                                           'cassidy-molders-of-the-medieval-mind', 'fichter-james-laynez', 'walsh-high-points-medieval-culture',
                                           'furfey-mystery-of-iniquity', 'outline-of-sanity',
                                           # Chapter maps batch 6 (December 13, 2026)
                                           'sabatier-francis', 'life-legends-francis',
                                           # Chapter maps batch 7 (December 14, 2026)
                                           'legends-of-the-madonna', 'von-hugel-essays-addresses',
                                           # Chapter maps batch 8 (December 17, 2026)
                                           'ayscough-faustula', 'catechism-of-the-council-of-trent', 'irenaeus-against-heresies',
                                           'bernard-on-the-love-of-god', 'ascent-of-mount-carmel', 'dark-night-of-the-soul',
                                           # Chapter maps batch 9 (December 17, 2026)
                                           'spiritual-exercises-adapted', 'sacred-legendary-art',
                                           'baring-gould-lives-january', 'baring-gould-lives-february', 'baring-gould-lives-march',
                                           'generally-speaking', 'vie-de-saint-raymond-de-pennafort', 'le-bienheureux-raymond-de-capoue', 'interior-castle', 'catholic-church-history', 'ancient-lives-saint-patrick', 'child-book-of-saints', 'trial-of-john-jasper', 'anselm-proslogium-monologium-cur-deus-homo', 'gkc-as-mc', 'grant-john-england', 'meyer-ancient-irish-poetry', 'samuel-johnson-meynell', 'simplicity-and-tolstoy', 'butler-eulalia-merida', 'servile-state', 'dickens-appreciations-criticisms', 'legends-of-saint-patrick', 'poems-1915', 'wild-knight', 'ballad-st-barbara', 'wine-water-song', 'greybeards-at-play', 'magic-fantastic-comedy', 'lord-kitchener', 'divorce-versus-democracy', 'london-chesterton', 'do-we-agree', 'charles-dickens-bookman', 'thomas-carlyle-bookman', 'leo-tolstoy-bookman', 'thackeray-bookman', 'tennyson-bookman', 'chesterton-calendar', 'superstitions-of-the-sceptic', 'baring-c', 'butler-lives-january-march', 'butler-lives-july', 'catholic-encyclopedia-advent', 'catholic-encyclopedia-o-antiphons', 'chesterton-robert-louis-stevenson', 'g-f-watts', 'on-christian-doctrine', 'william-blake', 'queen-of-seven-swords', 'sword-of-wood', 'discourses-to-mixed-congregations', 'friendship-of-christ', 'of-the-love-of-god', 'mirror-of-perfection', 'minor-works-of-st-teresa', 'confessions-of-a-convert', 'fenelon-letters-to-women', 'hopkins-poems', 'prudentius-eulalia', 'spiritual-combat', 'the-thing', 'resurrection-of-rome', 'introduction-to-the-devout-life', 'on-the-priesthood', 'moore-prayer', 'way-of-perfection', 'haas-rights-and-wrongs-in-industry', 'dialogues-of-saint-gregory', 'true-devotion-to-the-blessed-virgin', 'divine-comedy', 'dream-gerontius', 'imitation-of-christ', 'city-of-god', 'ecclesiastical-history-of-eusebius', 'great-encyclical-letters-leo-xiii', 'life-of-saint-francis-bonaventure', 'catherine-dialogue', 'parochial-plain-sermons-vii', 'explanation-baltimore-catechism', 'decrees-of-the-vatican-council', 'how-the-reformation-happened', 'catena-aurea-luke', 'catena-aurea-john-part-2', 'catena-aurea-john-part-1', 'catechism-of-the-summa', 'chesterton-wit-and-wisdom', 'chesterton-collected-poems-1927', 'enchiridion-augustine', 'ambrose-on-holy-virginity', 'chesterton-shilling-for-my-thoughts', 'catena-aurea-mark', 'athanasius-of-alexandria-on-the-incarnation-of-the-word', 'catholic-controversy-francis-de-sales', 'la-vie-intellectuelle-sertillanges', 'seven-words-bellarmine', 'chesterton-five-types', 'balmes-art-of-thinking-well', 'vonier-divine-motherhood', 'divine-eucharist-eymard', 'meynell-collected-poems-1914', 'llull-book-of-the-lover-and-the-beloved', 'hilton-scale-of-perfection', 'newman-meditations-and-devotions', 'regole-della-vita-matrimoniale', 'on-the-trinity-augustine', 'lapide-matthew-chapters-10-21', 'lapide-luke', 'lapide-john-chapters-1-11', 'sheen-life-of-all-living', 'dante-new-life', 'oxford-conferences-on-prayer', 'meynell-rhythm-of-life', 'knox-belief-of-catholics', 'autobiography-ignatius-loyola', 'lewis-life-of-st-john-of-the-cross', 'hannay-wisdom-of-the-desert', 'roper-life-of-sir-thomas-more', 'faber-foot-of-the-cross', 'knox-spiritual-aeneid', 'maritain-prayer-and-intelligence', 'taylor-shepherd-of-hermas', 'belloc-path-to-rome', 'meynell-mary-mother-of-jesus', 'jonas-life-of-st-columban', 'wiseman-lectures-holy-week', 'paul-of-the-cross-flowers-of-the-passion', 'sienkiewicz-knights-of-the-cross', 'belloc-french-revolution', 'cyprian-on-the-lords-prayer', 'balmes-letters-to-a-sceptic', 'daniel-voyage-to-the-world-of-cartesius', 'glories-of-divine-grace', 'treatise-on-purgatory', 'manual-for-interior-souls', 'art-of-dying-well','cornaeus-ens-rationis', 'manual-of-catholic-theology-vol-1', 'manual-of-catholic-theology-vol-2', 'dolorous-passion-emmerich', 'sinners-guide', 'summa-contra-gentiles-book-1', 'visits-to-the-most-holy-sacrament', 'crown-of-sorrow', 'faith-of-our-fathers', 'excellence-of-the-rosary', 'sacrament-of-friendship', 'little-book-of-eternal-wisdom', 'plotinus-nature-of-the-soul-mackenna', 'lettere-giovanni-dalle-celle', 'marcus-aurelius-meditations', 'plays-of-roswitha', 'on-union-with-god-albert-the-great', 'lemius-catechism-on-modernism', 'guiney-blessed-edmund-campion', 'mystical-knowledge-of-god-louismet', 'ye-are-christs-rickaby', 'manning-sin-and-its-consequences', 'manning-four-great-evils-of-the-day', 'disciplina-degli-spirituali', 'cusa-de-pace-fidei', 'vatican-ii-mbuinga', 'dante-and-aquinas-ryan', 'pellico-my-prisons', 'moral-philosophy-rickaby', 'quo-vadis', 'plato-dialogues-jowett-vol-2', 'true-and-false-infallibility-of-the-popes-fessler', 'the-secret-of-mary-montfort', 'before-the-most-holy', 'kiss-to-the-leper', 'the-cathedral-huysmans'})
        for wid, d in TP.items():
            self.assertIn('partD', d, wid)
            self.assertEqual(d['partD']['words'], sum(x['words'] for x in d['items']))
            self.assertEqual(d['partD']['minutes'], round(d['partD']['words'] / 230))
            x = d['items'][0]
            m = main('work/%s/%s/%s/index.html' % (wid, d['kind'], x['slug']))
            # a chapter with no title of its own ("Book I") is said once, by the heading (December 28, 2026)
            self.assertIn('<header class="ch-opener">', m)
            self.assertTrue('<header class="ch-opener"><p class="ch-label">' in m or '<header class="ch-opener"><h1>' in m)
            self.assertIn('<p>End of %s</p>' % BS.part_label(d, x).replace('&', '&amp;'), m)
            self.assertNotIn('<div class="page-head">', m[:m.index('<article')])

    def test_chapter_pages_open_and_end_like_a_book(self):
        items = TP['orthodoxy']['items']
        for k, x in enumerate(items):
            m = main('work/orthodoxy/ch/%s/index.html' % x['slug'])
            before = m[:m.index('<article')]
            self.assertIn('<header class="ch-opener"><p class="ch-label">Chapter</p><p class="ch-num">%s</p><h1>' % x['num'], before)
            self.assertNotIn('page-head', before)
            self.assertNotIn('dl-row', before)
            self.assertIn('<article class="reading-text edition-designed"', m)
            end = m[m.index('</article>'):]
            self.assertIn('<p>End of Chapter %s</p>' % x['num'], end)
            self.assertIn('Continue in the reading room', end)
            if k + 1 < len(items):
                self.assertIn('Next: %s. ' % items[k + 1]['num'], end)

    def test_reading_pages_contents_continue_and_colophon(self):
        # design refresh (owner's pick, November 17, 2026): contents at the start only, Continue reading, Finis and a colophon
        import html as H, re
        for wid, d in TP.items():
            items = d['items']
            for k, x in enumerate(items):
                m = main('work/%s/%s/%s/index.html' % (wid, d['kind'], x['slug']))
                toc = m[m.index('<nav class="ch-toc"'):m.index('</nav>', m.index('<nav class="ch-toc"'))]
                self.assertLess(m.index('<nav class="ch-toc"'), m.index('<article'))
                self.assertEqual(toc.count('aria-current="page"'), 1)
                self.assertIn('href="/work/%s/%s/%s/" aria-current="page"' % (wid, d['kind'], x['slug']), toc)
                self.assertEqual(m.count('<ol class="text-parts'), 0)  # the contents list is not repeated after the pager
                end = m[m.index('</article>'):]
                if k + 1 < len(items):
                    self.assertIn('class="ch-next" rel="next"', end)
                    f = re.search(r'class="ch-next-f">([^<]*)</span>', end)
                    if f:
                        nm = main('work/%s/%s/%s/index.html' % (wid, d['kind'], items[k + 1]['slug']))
                        art = nm[nm.index('<article'):nm.index('</article>')]
                        plain = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]*>', '', art))).replace('_', '')
                        self.assertIn(H.unescape(f.group(1)).rstrip(' …'), plain, (wid, x['slug']))
                    self.assertNotIn('class="end-colophon"', m)
                else:
                    self.assertIn('<p class="ch-fin">Finis</p>', end)
                    self.assertIn('<section class="end-colophon"', end)
                    self.assertNotIn('rights-badge', end)
                    self.assertLess(end.index('class="end-colophon"'), end.index('pg-notice'))

    def test_work_page_title_page_facts_agree(self):
        m = main('work/orthodoxy/index.html')
        d = TP['orthodoxy']['partD']
        self.assertIn('<p class="work-facts">%s · %s</p>' % (BS.facts_words(d['words']), BS.facts_time(d['minutes'])), m)
        self.assertIn('<h2>About this edition</h2>', m)
        js = (ROOT / 'scripts/library.js').read_text()
        a, b = js.index('function factsWords('), js.index('\n', js.index('function factsTime('))
        out = subprocess.run(['node', '-e', js[a:b] + ';process.stdout.write(JSON.stringify([factsWords(%d),factsTime(%d),factsTime(60),factsTime(25)]))' % (d['words'], d['minutes'])],
                             capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(out.stdout), [BS.facts_words(d['words']), BS.facts_time(d['minutes']), BS.facts_time(60), BS.facts_time(25)])
        self.assertIn("'<a class=\"btn\" href=\"#/read/'+w.id+'/'+hosted.id+'\">Read</a>'", js)

    def test_reader_endings_and_print(self):
        js = (ROOT / 'scripts/library.js').read_text()
        self.assertIn('End of Chapter', js)
        self.assertIn("if(ENDS[i])body+=ENDS[i]", js)
        self.assertIn("d.className='edition-designed'", (ROOT / 'scripts/reader.js').read_text())
        css = (ROOT / 'styles.css').read_text()
        for rule in ('.edition-designed p.reading-chapter::before{content:"Chapter"', '::first-letter', 'text-indent:1.5em', 'break-before:page'):
            self.assertIn(rule, css)

    def test_cover_design_chosen(self):
        import covers
        self.assertEqual(set(covers.DESIGNS), {'A', 'B', 'C'})
        self.assertEqual(covers.CHOSEN, 'C')  # tests/test_covers.py checks the files

if __name__ == '__main__':
    unittest.main()
