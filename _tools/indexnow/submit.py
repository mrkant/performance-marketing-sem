"""Tell IndexNow search engines (Bing, Naver, Yandex and others) which pages changed.

Usage:
  python3 -I _tools/indexnow/submit.py <repo root> --before SHA --after SHA [--dry-run]
  python3 -I _tools/indexnow/submit.py <repo root> --urls "https://shashikant.jp/a/ https://shashikant.jp/b/" [--dry-run]

Run by .github/workflows/indexnow.yml after each push to main, once GitHub Pages has published it.
Standard library only.

Which addresses are sent:
  - HTML pages added or changed between the two commits, if the new sitemap.xml lists them
  - HTML pages deleted between the two commits, if the old sitemap.xml listed them
  - sitemap entries that were added, removed, or whose <lastmod> changed
Only https addresses on the configured host are sent. Pages outside the sitemap (drafts, tools,
folders that start with "_") are never sent. The whole site is never resubmitted.

The key file <key>.txt sits at the site root, as the IndexNow spec recommends (Option 1), so no
keyLocation is sent. The spec allows up to 10,000 addresses per request; this script sends in
batches of at most that size.

Google does not use IndexNow. Search Console stays the way to tell Google.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

MAX_PER_REQUEST = 10000  # IndexNow spec limit per POST
KEY_RE = re.compile(r"^[A-Za-z0-9-]{8,128}$")
LOC_RE = re.compile(r"<url>\s*<loc>\s*([^<\s]+)\s*</loc>(?:\s*<lastmod>\s*([^<\s]+)\s*</lastmod>)?", re.S)


def load_config(root):
    with open(os.path.join(root, "_tools", "indexnow", "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    if not KEY_RE.match(cfg["key"]):
        raise SystemExit("IndexNow key must be 8-128 characters: letters, digits or hyphens.")
    return cfg


def parse_sitemap(text):
    """Return {url: lastmod or ''} for every <url> entry."""
    return {loc: (lastmod or "") for loc, lastmod in LOC_RE.findall(text or "")}


def path_to_url(path, host):
    """Map a repository file path to the address GitHub Pages serves it at, or None."""
    path = path.replace("\\", "/")
    if not path.endswith(".html"):
        return None
    parts = path.split("/")
    if any(p.startswith((".", "_")) for p in parts):
        return None
    if parts[-1] == "index.html":
        rest = "/".join(parts[:-1])
        return "https://%s/%s" % (host, rest + "/" if rest else "")
    return "https://%s/%s" % (host, path)


def git(root, *args):
    return subprocess.run(["git", "-C", root] + list(args), check=True, capture_output=True,
                          text=True).stdout


def git_show(root, sha, path):
    try:
        return git(root, "show", "%s:%s" % (sha, path))
    except subprocess.CalledProcessError:
        return ""


def changed_files(root, before, after):
    """Return list of (status, path) between two commits. Renames count as delete + add."""
    out = git(root, "diff", "--name-status", "--no-renames", before, after)
    rows = []
    for line in out.splitlines():
        bits = line.split("\t")
        if len(bits) >= 2:
            rows.append((bits[0][0], bits[-1]))
    return rows


def select_urls(rows, old_sitemap, new_sitemap, host):
    """Pick the addresses to send. Pure function so it can be tested."""
    urls = set()
    for status, path in rows:
        url = path_to_url(path, host)
        if not url:
            continue
        if status == "D":
            if url in old_sitemap:
                urls.add(url)
        elif url in new_sitemap:
            urls.add(url)
    for url, lastmod in new_sitemap.items():
        if url not in old_sitemap or old_sitemap[url] != lastmod:
            urls.add(url)
    for url in old_sitemap:
        if url not in new_sitemap:
            urls.add(url)
    prefix = "https://%s/" % host
    return sorted(u for u in urls if u.startswith(prefix))


def post(endpoint, host, key, urls, tries=3):
    body = json.dumps({"host": host, "key": key, "urlList": urls}).encode("utf-8")
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(endpoint, data=body, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8",
                                              "User-Agent": "shashikant.jp-indexnow"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < tries:
                time.sleep(30 * attempt)
                continue
            return e.code
        except urllib.error.URLError as e:
            if attempt < tries:
                time.sleep(10)
                continue
            print("Network error: %s" % e.reason)
            return 0
    return 0


MEANING = {200: "received", 202: "received, key check pending", 400: "bad request format",
           403: "key not valid (key file missing or wrong)", 422: "addresses not on this host or key mismatch",
           429: "too many requests"}


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--before")
    ap.add_argument("--after")
    ap.add_argument("--urls", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    cfg = load_config(a.root)
    host, key = cfg["host"], cfg["key"]

    if a.urls.strip():
        prefix = "https://%s/" % host
        urls = sorted({u for u in a.urls.split() if u.startswith(prefix)})
    else:
        if not (a.before and a.after):
            raise SystemExit("Give --before and --after, or --urls.")
        if set(a.before) == {"0"}:  # first push of a branch: compare with the parent
            a.before = a.after + "~1"
        rows = changed_files(a.root, a.before, a.after)
        old_map = parse_sitemap(git_show(a.root, a.before, "sitemap.xml"))
        new_map = parse_sitemap(git_show(a.root, a.after, "sitemap.xml"))
        urls = select_urls(rows, old_map, new_map, host)

    if not urls:
        print("No sitemap pages changed. Nothing sent.")
        return 0
    print("%d address(es) to send:" % len(urls))
    for u in urls:
        print("  " + u)
    if a.dry_run:
        print("Dry run: nothing sent.")
        return 0
    failed = False
    for i in range(0, len(urls), MAX_PER_REQUEST):
        batch = urls[i:i + MAX_PER_REQUEST]
        code = post(cfg["endpoint"], host, key, batch)
        print("IndexNow answered %s (%s) for %d address(es)." % (code, MEANING.get(code, "unexpected"), len(batch)))
        if code not in (200, 202):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
