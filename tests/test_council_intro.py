import sys, unittest, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'tools'))
import council_intro as CI


def part(title, slug):
    return {'title': title, 'slug': slug}


class CouncilIntro(unittest.TestCase):
    def test_percival_parts_map_by_title_prefix(self):
        items = [part('Ephesus: Introduction', '23-ephesus-introduction'), part('First Nicaea: The Creed', '02-x')]
        self.assertEqual(CI.council_of(CI.PERCIVAL, items, items[0]), 3)
        self.assertEqual(CI.council_of(CI.PERCIVAL, items, items[1]), 1)

    def test_schroeder_sections_are_councils_8_to_18_in_order(self):
        items = [part('s%d' % i, 'sec-%d' % i) for i in range(11)]
        self.assertEqual([CI.council_of(CI.SCHROEDER[0], items, x) for x in (items[0], items[10])], [8, 18])

    def test_box_links_only_hosted_parts_and_not_the_page_itself(self):
        P = {'items': [part('Ephesus: Introduction', '23-ephesus-introduction'), part('Ephesus: The Canons', '28-c')], 'kind': 'ch'}
        TPD = {CI.PERCIVAL: P}
        html_ = CI.box(CI.PERCIVAL, P['items'], P['items'][1], TPD, 'work/x/ch/28-c')
        self.assertIn('Council of Ephesus (431)', html_)
        self.assertIn('/work/seven-ecumenical-councils/ch/23-ephesus-introduction', html_)
        html2 = CI.box(CI.PERCIVAL, P['items'], P['items'][0], TPD, 'work/seven-ecumenical-councils/ch/23-ephesus-introduction')
        self.assertNotIn('Percival', html2)

    def test_unknown_work_has_no_box(self):
        self.assertEqual(CI.box('some-other-book', [part('A', 'a')], part('A', 'a'), {}, 'x'), '')


if __name__ == '__main__':
    unittest.main()
