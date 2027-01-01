"""Fill the "Latest official updates" boxes on the hub pages from official news feeds.

Usage:
  python3 -I _tools/news-boxes/update_news.py <repo root>            fetch feeds, update pages and cache
  python3 -I _tools/news-boxes/update_news.py <repo root> --check    fetch feeds, print what each box would show, change nothing

Run daily by .github/workflows/news-boxes.yml. Standard library only.

What it publishes: the post title, date, source name and a link to the official post. Nothing else
from a feed is published or stored: topic keywords are matched against the title and the link's path only. Titles are HTML-escaped and
links must be https on the host the feed belongs to, so a feed cannot inject markup or send readers
to another site.

Each box sits between two comments on its page:
  <!-- sk-news:TOPIC:start ... -->  ...  <!-- sk-news:TOPIC:end -->
Only that part of the page is ever rewritten. A page is written only when its list of posts changes.
"""
import datetime as dt
import gzip
import io
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
JST = dt.timezone(dt.timedelta(hours=9))
UA = "Mozilla/5.0 (compatible; news-box-updater/1.0)"
MAX_BYTES = 5 * 1024 * 1024
ATOM = "{http://www.w3.org/2005/Atom}"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
CTRL = re.compile(r"[\x00-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


# ---------- reading feeds ----------

def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.5"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read(MAX_BYTES + 1)
        ctype = r.headers.get("Content-Type", "")
        final = r.geturl()
    if len(data) > MAX_BYTES:
        raise ValueError("feed larger than 5 MB")
    if data[:2] == b"\x1f\x8b":  # some servers send gzip even when not asked
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as gz:
            data = gz.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("feed larger than 5 MB")
    data = data.lstrip(b"\xef\xbb\xbf \t\r\n")
    if not data.startswith(b"<"):
        start = data[:40].decode("utf-8", "replace").encode("unicode_escape").decode()
        raise ValueError(f"not XML (type {ctype!r}, from {final}, starts {start!r})")
    if data[:200].lower().lstrip().startswith((b"<!doctype html", b"<html")):
        raise ValueError(f"got a web page, not a feed (type {ctype!r}, from {final})")
    return data


def parse_date(s):
    """Return an aware UTC datetime, or None. Handles RFC 822, ISO 8601 and 'December 10, 2026'."""
    if not s:
        return None
    s = " ".join(s.split())
    d = None
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError, IndexError):
        d = None
    if d is None:
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            d = None
    if d is None:
        for fmt in ("%B %d, %Y", "%b %d, %Y", "%a, %d %b %Y", "%d %B %Y", "%Y-%m-%d"):
            try:
                d = dt.datetime.strptime(s, fmt)
                break
            except ValueError:
                continue
    if d is None:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def _text(el):
    return "".join(el.itertext()).strip() if el is not None else ""


def parse_feed(data):
    """Return a list of dicts: title, link, date (datetime). Accepts RSS 2.0 and Atom."""
    root = ET.fromstring(data)
    items = []
    if root.tag == ATOM + "feed":
        for e in root.findall(ATOM + "entry"):
            link = ""
            for l in e.findall(ATOM + "link"):
                if l.get("rel", "alternate") == "alternate" and l.get("href"):
                    link = l.get("href")
                    break
            date = parse_date(_text(e.find(ATOM + "published")) or _text(e.find(ATOM + "updated")))
            items.append({"title": _text(e.find(ATOM + "title")), "link": link, "date": date})
    else:
        channel = root.find("channel")
        if channel is None:
            raise ValueError("not an RSS or Atom feed")
        for it in channel.findall("item"):
            date_el = it.find("pubDate")
            if date_el is None:
                date_el = it.find("{http://purl.org/dc/elements/1.1/}date")
            items.append({"title": _text(it.find("title")), "link": _text(it.find("link")),
                          "date": parse_date(_text(date_el))})
    return items


# ---------- cleaning ----------

def clean_title(t):
    t = html.unescape(t or "")
    t = re.sub(r"<[^>]*>", " ", t)          # a feed title should never carry markup
    t = CTRL.sub(" ", t)
    t = " ".join(t.split())
    if len(t) > 160:
        t = t[:157].rstrip() + "…"
    return t


def clean_link(link, hosts):
    """Return the link if it is https on one of the feed's own hosts, else None. Drops utm_ tags."""
    link = (link or "").strip()
    if not link or any(c.isspace() for c in link):
        return None
    try:
        u = urllib.parse.urlsplit(link)
    except ValueError:
        return None
    if u.scheme == "http":
        u = u._replace(scheme="https")
    if u.scheme != "https" or u.username or u.password or u.port not in (None, 443):
        return None
    host = (u.hostname or "").lower()
    if not any(host == h or host.endswith("." + h) for h in hosts):
        return None
    q = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
    return urllib.parse.urlunsplit(("https", host, u.path or "/", urllib.parse.urlencode(q), ""))


def normalise(items, hosts):
    out = []
    for it in items:
        title, link, date = clean_title(it.get("title")), clean_link(it.get("link"), hosts), it.get("date")
        if not title or not link or date is None:
            continue
        out.append({"title": title, "link": link, "date": date.strftime("%Y-%m-%dT%H:%M:%SZ")})
    return out


# ---------- choosing items for a box ----------

def matches(src, it):
    """True if a post fits a topic source's keywords (title plus the words in the link's path)."""
    hay = it["title"] + " " + urllib.parse.urlsplit(it["link"]).path.replace("-", " ").replace("/", " ")
    if src.get("include") and not re.search(src["include"], hay, re.I):
        return False
    if src.get("exclude") and re.search(src["exclude"], hay, re.I):
        return False
    return True


def pick(topic, pool, feeds, settings, now):
    """pool: feed id -> list of normalised items. Returns the items for one box, newest first."""
    chosen, seen_links, seen_titles, limit = [], set(), set(), {}
    for src in topic["sources"]:
        fid = src["feed"]
        limit[feeds[fid]["name"]] = min(src.get("max", settings["max_per_source"]), settings["max_per_source"])
        for it in pool.get(fid, []):
            if matches(src, it):
                chosen.append(dict(it, source=feeds[fid]["name"]))
    chosen.sort(key=lambda x: x["date"], reverse=True)

    def window(days):
        cut = (now - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        out, per = [], {}
        seen_links.clear(); seen_titles.clear()
        for it in chosen:
            if it["date"] < cut or it["date"] > (now + dt.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ"):
                continue
            key_t = it["title"].casefold()
            if it["link"] in seen_links or key_t in seen_titles:
                continue
            if per.get(it["source"], 0) >= limit.get(it["source"], settings["max_per_source"]):
                continue
            seen_links.add(it["link"]); seen_titles.add(key_t)
            per[it["source"]] = per.get(it["source"], 0) + 1
            out.append(it)
            if len(out) >= settings["max_items"]:
                break
        return out

    box = window(settings["days"])
    if len(box) < settings["min_items"]:
        box = window(settings["fallback_days"])
    return box


# ---------- rendering ----------

def fmt_date(iso):
    # UTC date, so it matches the date most sources print on the post itself
    d = dt.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")
    return d.strftime("%Y-%m-%d"), f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def render_list(items):
    rows = []
    for it in items:
        iso, shown = fmt_date(it["date"])
        lang = ' lang="ja"' if CJK.search(it["title"]) else ""
        rows.append(f'<li><time datetime="{iso}">{shown}</time><a href="{html.escape(it["link"], quote=True)}" rel="noopener"{lang}>'
                    f'{html.escape(it["title"], quote=False)}</a><span class="sk-news__src">{html.escape(it["source"], quote=False)}</span></li>')
    return '<ol class="sk-news__list">\n' + "\n".join(rows) + "\n</ol>"


def render_box(key, topic, items, changed_on):
    d = changed_on
    changed = f"{d.day} {MONTHS_LONG[d.month - 1]} {d.year}"
    return (f'<section class="sk-news" id="latest-updates" aria-labelledby="latest-updates-h">\n'
            f'<h2 id="latest-updates-h">Latest official updates</h2>\n'
            f'<p class="sk-news__intro">{html.escape(topic["intro"], quote=False)} Titles link to the original post. '
            f'The list is checked automatically every day; it last changed on <time datetime="{d.isoformat()}">{changed}</time>.</p>\n'
            f'{render_list(items)}\n'
            f'<p class="sk-news__note">These are announcements by other companies, listed by title only. '
            f'A change can reach Japan later or not at all, so check the post itself before you act on it.</p>\n'
            f'</section>')


def markers(key):
    start = re.compile(r"<!-- sk-news:" + re.escape(key) + r":start\b[^>]*-->")
    end = "<!-- sk-news:" + key + ":end -->"
    return start, end


START_COMMENT = "<!-- sk-news:{key}:start (generated daily by _tools/news-boxes/update_news.py: do not edit by hand) -->"


def update_page(path, key, topic, items, today):
    """Rewrite the box on one page. Returns True if the page changed."""
    with open(path, encoding="utf-8") as fh:
        page = fh.read()
    start_re, end = markers(key)
    m = start_re.search(page)
    if not m or end not in page[m.end():]:
        raise ValueError(f"{path}: markers for '{key}' not found")
    e = page.index(end, m.end())
    current = page[m.end():e]
    new_list = render_list(items)
    old_list = re.search(r'<ol class="sk-news__list">.*?</ol>', current, re.S)
    if old_list and old_list.group(0) == new_list:
        return False
    if not items:
        return False  # never replace a filled box with an empty one
    body = "\n" + render_box(key, topic, items, today) + "\n"
    page = page[:m.start()] + START_COMMENT.format(key=key) + body + page[e:]
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return True


# ---------- main ----------

def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    root, check = argv[1], "--check" in argv[2:]
    cfg = json.load(open(os.path.join(HERE, "feeds.json"), encoding="utf-8"))
    feeds, topics, settings = cfg["feeds"], cfg["topics"], cfg["settings"]
    cache_path = os.path.join(HERE, "cache.json")
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    now = dt.datetime.now(dt.timezone.utc)
    today = now.astimezone(JST).date()

    pool, report, failed = {}, [], []
    for fid, f in feeds.items():
        fresh = []
        try:
            fresh = normalise(parse_feed(fetch(f["url"])), f["hosts"])
            newest = max((i["date"] for i in fresh), default="none")
            report.append(f"{fid}: OK, {len(fresh)} dated posts, newest {newest[:10]}")
        except Exception as e:  # one broken feed must not stop the others
            failed.append(fid)
            report.append(f"{fid}: FAILED ({type(e).__name__}: {str(e)[:120]}) - using {len(cache.get(fid, []))} cached posts")
        merged = {i["link"]: i for i in cache.get(fid, [])}
        merged.update({i["link"]: i for i in fresh})
        pool[fid] = sorted(merged.values(), key=lambda x: x["date"], reverse=True)

    # Keep in the cache only recent posts that some box could use, so it stays small.
    cut = (now - dt.timedelta(days=settings["fallback_days"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    srcs = [src for t in topics.values() for src in t["sources"]]
    new_cache = {fid: [i for i in items if i["date"] >= cut and any(s["feed"] == fid and matches(s, i) for s in srcs)][:settings["cache_per_feed"]]
                 for fid, items in pool.items()}

    print("Feeds:\n  " + "\n  ".join(report))
    changed_pages = []
    for key, topic in topics.items():
        items = pick(topic, pool, feeds, settings, now)
        print(f"\nBox '{key}' ({topic['page']}): {len(items)} posts")
        for it in items:
            print(f"  {it['date'][:10]}  {it['source']}: {it['title']}")
        if check and os.environ.get("GITHUB_ACTIONS"):
            lines = "%0A".join(f"{it['date'][:10]} {it['source']}: {it['title']}".replace("%", "%25").replace("\r", " ").replace("\n", " ") for it in items)
            print(f"::notice title=Box {key} ({len(items)} posts)::{lines or 'no posts'}")
        if not check:
            if update_page(os.path.join(root, topic["page"]), key, topic, items, today):
                changed_pages.append(topic["page"])

    if os.environ.get("GITHUB_ACTIONS"):
        summary = "%0A".join(report)
        level = "error" if (check and failed) else ("warning" if failed else "notice")
        print(f"::{level} title=News feeds ({len(feeds) - len(failed)} of {len(feeds)} OK)::{summary}")

    if not check:
        if new_cache != cache:
            with open(cache_path, "w", encoding="utf-8") as fh:
                json.dump(new_cache, fh, ensure_ascii=False, indent=1, sort_keys=True)
                fh.write("\n")
        print("\nPages changed: " + (", ".join(changed_pages) or "none"))
    if len(failed) == len(feeds):
        return 1
    return 1 if (check and failed) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
