"""Unique on-page copy for work pages flagged as thin duplicates in Search Console."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAGGED = [
    "catholic-encyclopedia-advent",
    "catholic-encyclopedia-o-antiphons",
    "book-of-wisdom-douay-rheims",
    "ecclesiasticus-douay-rheims",
    "prophecy-of-ezechiel-douay-rheims",
    "galatians-douay-rheims",
    "timothy-1-douay-rheims",
    "philemon-douay-rheims",
    "peter-2-douay-rheims",
    "john-2-douay-rheims",
    "book-of-psalms-douay-rheims",
    "gospel-of-matthew-douay-rheims",
    "gospel-of-mark-douay-rheims",
    "gospel-of-luke-douay-rheims",
    "gospel-of-john-douay-rheims",
    "acts-douay-rheims",
    "romans-douay-rheims",
    "corinthians-1-douay-rheims",
    "corinthians-2-douay-rheims",
    "ephesians-douay-rheims",
    "philippians-douay-rheims",
    "colossians-douay-rheims",
    "thessalonians-1-douay-rheims",
    "thessalonians-2-douay-rheims",
    "timothy-2-douay-rheims",
    "titus-douay-rheims",
    "hebrews-douay-rheims",
    "james-douay-rheims",
    "peter-1-douay-rheims",
    "john-1-douay-rheims",
    "john-3-douay-rheims",
    "jude-douay-rheims",
    "apocalypse-douay-rheims",
    "book-of-genesis-douay-rheims",
    "book-of-numbers-douay-rheims",
    "book-of-josue-douay-rheims",
    "first-book-of-paralipomenon-douay-rheims",
    "first-book-of-esdras-douay-rheims",
    "second-book-of-esdras-douay-rheims",
    "first-book-of-kings-douay-rheims",
    "second-book-of-kings-douay-rheims",
    "third-book-of-kings-douay-rheims",
    "fourth-book-of-kings-douay-rheims",
    "second-book-of-paralipomenon-douay-rheims",
    "book-of-esther-douay-rheims",
    "first-book-of-machabees-douay-rheims",
    "second-book-of-machabees-douay-rheims",
    "prophecy-of-isaias-douay-rheims",
    "prophecy-of-jeremias-douay-rheims",
    "prophecy-of-baruch-douay-rheims",
    "prophecy-of-osee-douay-rheims",
    "prophecy-of-jonas-douay-rheims",
    "prophecy-of-micheas-douay-rheims",
    "prophecy-of-aggeus-douay-rheims",
    "prophecy-of-zacharias-douay-rheims",
    "lamentations-of-jeremias-douay-rheims",
    "prophecy-of-daniel-douay-rheims",
    "prophecy-of-joel-douay-rheims",
    "prophecy-of-amos-douay-rheims",
    "prophecy-of-abdias-douay-rheims",
    "prophecy-of-nahum-douay-rheims",
    "prophecy-of-habacuc-douay-rheims",
    "prophecy-of-sophonias-douay-rheims",
    "prophecy-of-malachias-douay-rheims",
    "book-of-exodus-douay-rheims",
    "book-of-leviticus-douay-rheims",
    "book-of-deuteronomy-douay-rheims",
    "book-of-judges-douay-rheims",
    "book-of-ruth-douay-rheims",
    "book-of-tobias-douay-rheims",
    "book-of-judith-douay-rheims",
    "book-of-job-douay-rheims",
    "book-of-proverbs-douay-rheims",
    "ecclesiastes-douay-rheims",
    "canticle-of-canticles-douay-rheims",
    "prudentius-eulalia",
    "jerome-isaiah-prologue",
    "walsh-worlds-debt-catholic-church",
    "butler-eulalia-merida",
    "walsh-saint-teresa",
    "cassidy-molders-of-the-medieval-mind",
    "walsh-high-points-medieval-culture",
    "furfey-mystery-of-iniquity",
    "huber-st-anthony-of-padua",
    "haas-rights-and-wrongs-in-industry",
    "fichter-james-laynez",
]


def words(s):
    return re.findall(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*", s)


class MainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main = 0
        self.in_skip = 0
        self.chunks = []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main += 1
        if tag in ("script", "style"):
            self.in_skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.in_skip:
            self.in_skip -= 1
        if tag == "main" and self.in_main:
            self.in_main -= 1

    def handle_data(self, data):
        if self.in_main and not self.in_skip:
            self.chunks.append(data)


class WorkAboutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lib = json.loads((ROOT / "data/library.json").read_text(encoding="utf-8"))
        cls.by_id = {w["id"]: w for w in cls.lib["works"]}

    def test_flagged_works_have_about_copy(self):
        for wid in FLAGGED:
            w = self.by_id[wid]
            self.assertTrue(w.get("about"), wid)
            about = " ".join(w["about"])
            self.assertGreaterEqual(len(words(about)), 140, wid)
            self.assertNotIn("\u2014", about, wid)

    def test_rendered_flagged_pages_are_no_longer_thin(self):
        for wid in FLAGGED:
            html = (ROOT / "work" / wid / "index.html").read_text(encoding="utf-8")
            p = MainText()
            p.feed(html)
            main = " ".join(p.chunks)
            self.assertIn("About this work", main, wid)
            self.assertIn(self.by_id[wid]["about"][0][:60], main, wid)
            self.assertGreaterEqual(len(words(main)), 300, (wid, len(words(main))))

    def test_excerpts_are_taken_from_the_hosted_file(self):
        for w in self.lib["works"]:
            ex = w.get("excerpt")
            if not ex:
                continue
            edition = next(e for e in w["editions"] if e["id"] == ex["editionId"])
            raw = re.sub(r"\s+", " ", (ROOT / edition["text"]).read_text(encoding="utf-8"))
            for para in re.split(r"\n\s*\n", ex["text"].strip()):
                self.assertIn(re.sub(r"\s+", " ", para), raw, w["id"])
            if "work-excerpt" in (ROOT / "work" / w["id"] / "index.html").read_text(encoding="utf-8"):
                page = (ROOT / "work" / w["id"] / "index.html").read_text(encoding="utf-8")
                self.assertIn("<blockquote", page, w["id"])


    def test_contents_lists_are_not_double_numbered(self):
        """Chapter numerals already live in the labels, so the list itself must not be an <ol>."""
        for w in self.lib["works"]:
            if not w.get("contents"):
                continue
            html = (ROOT / "work" / w["id"] / "index.html").read_text(encoding="utf-8")
            m = __import__("re").search(r'<section class="work-contents">.*?</section>', html, __import__("re").S)
            self.assertIsNotNone(m, w["id"])
            block = m.group(0)
            self.assertRegex(block, r"<ul( class=\"own-numbers\")?>", w["id"])
            self.assertNotIn("<ol>", block, w["id"])



if __name__ == "__main__":
    unittest.main()


class ContentsNumerals(unittest.TestCase):
    """QA low (#178): a contents list whose entries carry their own numerals shows no second marker."""

    def test_self_numbered_lists_drop_the_bullet(self):
        own = re.compile(r"^(?:[IVXLC]+|\d+)[.)]\s")
        lib = json.loads((ROOT / "data/library.json").read_text())
        css = (ROOT / "styles.css").read_text()
        self.assertIn(".work-contents ul.own-numbers{list-style:none", css)
        for w in lib["works"]:
            if not w.get("contents"):
                continue
            page = (ROOT / "work" / w["id"] / "index.html").read_text()
            numbered = any(own.match(c) for c in w["contents"])
            marked = '<section class="work-contents"><h2>Contents</h2><ul class="own-numbers">' in page
            self.assertEqual(numbered, marked, w["id"])
            self.assertNotIn('<section class="work-contents"><h2>Contents</h2><ol', page, w["id"])
