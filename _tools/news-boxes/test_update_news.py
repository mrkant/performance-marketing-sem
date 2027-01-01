"""Offline tests for update_news.py. Run: python3 -I _tools/news-boxes/test_update_news.py"""
import datetime as dt
import importlib.util
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("update_news", os.path.join(HERE, "update_news.py"))
U = importlib.util.module_from_spec(spec)
spec.loader.exec_module(U)

RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>T</title><link>https://blog.google/</link><description>d</description>
<item><title>Demand Gen &amp; AI Max update</title><link>https://blog.google/products/ads-commerce/demand-gen/?utm_source=rss&amp;x=1</link><pubDate>Thu, 10 Dec 2026 17:00:00 +0000</pubDate><description>summary text</description></item>
<item><title><![CDATA[<script>alert(1)</script>Bad markup]]></title><link>https://blog.google/products/ads-commerce/bad/</link><pubDate>Wed, 09 Dec 2026 10:00:00 +0000</pubDate></item>
<item><title>Off-site link</title><link>https://evil.example.com/blog.google/</link><pubDate>Wed, 09 Dec 2026 10:00:00 +0000</pubDate></item>
<item><title>No date</title><link>https://blog.google/products/ads-commerce/nodate/</link></item>
<item><title>Resolutions with Search</title><link>https://blog.google/products-and-platforms/products/search/new-year/</link><pubDate>Mon, 28 Dec 2026 16:00:00 +0000</pubDate></item>
<item><title>Monetize highlights</title><link>http://blog.google/x/</link><pubDate>December 10, 2026</pubDate></item>
</channel></rss>"""

ATOMF = b"""<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom"><title>Status</title><id>x</id><updated>2026-12-18T10:10:19+00:00</updated>
<entry><title>RESOLVED: December 2026 core update</title><id>y</id><updated>2026-12-18T10:10:19+00:00</updated><link rel="alternate" href="https://status.search.google.com/incidents/abc"/></entry>
</feed>"""

PAGE = """<html><body><main><article>x</article>
<!-- sk-news:paid-search:start (generated) -->
<!-- sk-news:paid-search:end -->
<aside>keep</aside></main></body></html>"""


class T(unittest.TestCase):
    def test_rss(self):
        items = U.normalise(U.parse_feed(RSS), ["blog.google"])
        titles = [i["title"] for i in items]
        self.assertIn("Demand Gen & AI Max update", titles)
        self.assertNotIn("Off-site link", titles)          # wrong host dropped
        self.assertNotIn("No date", titles)                # undated dropped
        self.assertIn("Bad markup", [t.strip() for t in titles][1])  # tags stripped
        first = [i for i in items if i["title"].startswith("Demand")][0]
        self.assertEqual(first["link"], "https://blog.google/products/ads-commerce/demand-gen/?x=1")  # utm removed
        mon = [i for i in items if i["title"] == "Monetize highlights"][0]
        self.assertTrue(mon["link"].startswith("https://"))  # http upgraded
        self.assertEqual(mon["date"][:10], "2026-12-10")
        self.assertEqual(set(items[0]), {"title", "link", "date"})  # no summaries kept

    def test_atom(self):
        items = U.normalise(U.parse_feed(ATOMF), ["status.search.google.com"])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["date"], "2026-12-18T10:10:19Z")

    def test_dates(self):
        for s, want in [("Tue, 13 Oct 2026 15:16:06 Z", "2026-10-13"), ("2026-12-09T08:00:00Z", "2026-12-09"),
                        ("Tue, 29 Dec 2026", "2026-12-29"), ("December 09, 2026", "2026-12-09"), ("nonsense", None)]:
            d = U.parse_date(s)
            self.assertEqual(d.strftime("%Y-%m-%d") if d else None, want, s)

    def test_gzip(self):
        import gzip, unittest.mock as m
        class R:
            headers = {"Content-Type": "application/xml"}
            def __init__(s, b): s.b = b
            def read(s, n): return s.b
            def geturl(s): return "https://x/"
            def __enter__(s): return s
            def __exit__(s, *a): return False
        with m.patch.object(U.urllib.request, "urlopen", lambda req, timeout: R(gzip.compress(ATOMF))):
            self.assertEqual(len(U.parse_feed(U.fetch("https://x/"))), 1)
        with m.patch.object(U.urllib.request, "urlopen", lambda req, timeout: R(b"<!DOCTYPE html><html>")):
            self.assertRaises(ValueError, U.fetch, "https://x/")

    def test_links(self):
        h = ["openai.com"]
        self.assertEqual(U.clean_link("https://openai.com/index/x", h), "https://openai.com/index/x")
        self.assertIsNone(U.clean_link("javascript:alert(1)", h))
        self.assertIsNone(U.clean_link("https://openai.com.evil.io/x", h))
        self.assertIsNone(U.clean_link("https://user:pw@openai.com/x", h))
        self.assertIsNone(U.clean_link("https://openai.com/a b", h))

    def test_pick_and_render(self):
        feeds = {"g": {"name": "Google Ads & Commerce Blog"}}
        topic = {"sources": [{"feed": "g", "include": r"\bads?\b|Demand Gen"}], "intro": "Intro."}
        settings = {"max_items": 6, "max_per_source": 3, "days": 180, "fallback_days": 365, "min_items": 3, "cache_per_feed": 25}
        pool = {"g": U.normalise(U.parse_feed(RSS), ["blog.google"])}
        now = dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc)
        items = U.pick(topic, pool, feeds, settings, now)
        self.assertLessEqual(len(items), 3)
        self.assertNotIn("Resolutions with Search", [i["title"] for i in items])  # no keyword in title or link
        box = U.render_box("paid-search", topic, items, dt.date(2027, 1, 1))
        self.assertNotIn("<script>", box)
        self.assertIn('<time datetime="2026-12-10">10 Dec 2026</time>', box)  # UTC date, as the source prints it
        self.assertIn("Google Ads &amp; Commerce Blog", box)

    def test_update_page(self):
        feeds = {"g": {"name": "G"}}
        topic = {"sources": [{"feed": "g"}], "intro": "Intro."}
        items = [{"title": "Post", "link": "https://blog.google/p/", "date": "2026-12-20T00:00:00Z", "source": "G"}]
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "index.html")
            with open(p, "w") as fh:
                fh.write(PAGE)
            self.assertTrue(U.update_page(p, "paid-search", topic, items, dt.date(2027, 1, 1)))
            self.assertFalse(U.update_page(p, "paid-search", topic, items, dt.date(2027, 1, 2)))  # same list: no rewrite
            self.assertFalse(U.update_page(p, "paid-search", topic, [], dt.date(2027, 1, 2)))     # never emptied
            with open(p) as fh:
                html = fh.read()
            self.assertIn("<aside>keep</aside>", html)
            self.assertIn("1 January 2027", html)
            self.assertEqual(html.count("sk-news:paid-search:start"), 1)


if __name__ == "__main__":
    unittest.main()
