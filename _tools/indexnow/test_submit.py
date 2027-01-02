"""Tests for submit.py. Run: python3 -I _tools/indexnow/test_submit.py"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import submit  # noqa: E402

H = "shashikant.jp"


class PathTests(unittest.TestCase):
    def test_index_pages(self):
        self.assertEqual(submit.path_to_url("index.html", H), "https://shashikant.jp/")
        self.assertEqual(submit.path_to_url("seo-japan/index.html", H), "https://shashikant.jp/seo-japan/")

    def test_plain_html(self):
        self.assertEqual(submit.path_to_url("about.html", H), "https://shashikant.jp/about.html")

    def test_skipped(self):
        for p in ("_tools/x/index.html", ".github/a.html", "style.css", "sitemap.xml", "a/_draft.html"):
            self.assertIsNone(submit.path_to_url(p, H), p)


class SelectTests(unittest.TestCase):
    def test_only_sitemap_pages_and_changes(self):
        old = {"https://shashikant.jp/a/": "2026-12-31", "https://shashikant.jp/gone/": "2026-12-01",
               "https://shashikant.jp/same/": "2026-12-01"}
        new = {"https://shashikant.jp/a/": "2027-01-02", "https://shashikant.jp/new/": "2027-01-02",
               "https://shashikant.jp/same/": "2026-12-01", "https://shashikant.jp/b/": "2026-12-01"}
        rows = [("M", "b/index.html"), ("M", "draft/index.html"), ("D", "old/index.html"),
                ("M", "_tools/indexnow/submit.py")]
        got = submit.select_urls(rows, old, new, H)
        self.assertEqual(got, ["https://shashikant.jp/a/", "https://shashikant.jp/b/",
                               "https://shashikant.jp/gone/", "https://shashikant.jp/new/"])

    def test_deleted_page_in_old_sitemap(self):
        old = {"https://shashikant.jp/x/": "1"}
        got = submit.select_urls([("D", "x/index.html")], old, old, H)
        self.assertEqual(got, ["https://shashikant.jp/x/"])

    def test_other_hosts_dropped(self):
        new = {"https://evil.example/": "1"}
        self.assertEqual(submit.select_urls([], {}, new, H), [])


class SitemapTests(unittest.TestCase):
    def test_parse(self):
        xml = ("<urlset><url>\n<loc>https://shashikant.jp/a/</loc>\n<lastmod>2027-01-02</lastmod>\n</url>"
               "<url><loc>https://shashikant.jp/b/</loc></url></urlset>")
        self.assertEqual(submit.parse_sitemap(xml), {"https://shashikant.jp/a/": "2027-01-02",
                                                     "https://shashikant.jp/b/": ""})

    def test_real_sitemap_parses(self):
        root = os.path.dirname(os.path.dirname(HERE))
        with open(os.path.join(root, "sitemap.xml"), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(len(submit.parse_sitemap(text)), text.count("<loc>"))


class KeyTests(unittest.TestCase):
    def test_key_file_matches_config(self):
        root = os.path.dirname(os.path.dirname(HERE))
        cfg = submit.load_config(root)
        with open(os.path.join(root, cfg["key"] + ".txt"), encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), cfg["key"])
        self.assertEqual(cfg["host"], "shashikant.jp")
        with open(os.path.join(root, "CNAME"), encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), cfg["host"])


if __name__ == "__main__":
    unittest.main()
