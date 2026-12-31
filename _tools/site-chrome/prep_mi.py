"""One-off preparation of the Marketing Intelligence pages before apply.py runs.
Usage: python3 -I _tools/site-chrome/prep_mi.py <repo root>
- Breadcrumbs become Home > Marketing Intelligence > page (the old "Home" pointed to the hub, not the site).
- Pages without breadcrumb data get a BreadcrumbList that matches what the page shows.
- The old mobile menu and search overlay go; the shared header has both.
Safe to run again: pages already done are left alone."""
import sys, os, re, json, html, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("chrome", os.path.join(here, "chrome.py")); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
root = sys.argv[1]; hub = os.path.join(root, "marketing-intelligence")
SITE = "https://shashikant.jp"; HUB = "/marketing-intelligence/"; HUBNAME = "Marketing Intelligence"

def ld(trail):
    d = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + u} for i, (t, u) in enumerate(trail)]}
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'

def ld_trail(h):
    for src in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        d = json.loads(src)
        for n in (d.get("@graph", [d]) if isinstance(d, dict) else d):
            if isinstance(n, dict) and n.get("@type") == "BreadcrumbList":
                return [(x["name"], x["item"][len(SITE):]) for x in n["itemListElement"]]
    return None

def prep(path, url):
    h = open(path, encoding="utf-8").read(); orig = h
    if 'class="sk-crumbs"' in h or "<!-- sk-header:start" in h:
        return False
    # old mobile menu and search overlay
    h = re.sub(r'\s*<nav class="mobile-nav"[^>]*>.*?</nav>', '', h, count=1, flags=re.S)
    h = re.sub(r'\s*(?:<!-- Search Overlay -->\s*)?<div class="search-overlay">.*?</div>\s*</div>', '', h, count=1, flags=re.S)
    m = re.search(r'<nav class="breadcrumb"[^>]*>.*?<span>([^<]*)</span>\s*</nav>', h, re.S)
    if m:                                    # small pages
        name = html.unescape(m.group(1)).strip()
        trail = [("Home", "/"), (HUBNAME, HUB), (name, url)]
        h = h.replace(m.group(0), C.crumbs("", trail), 1)
        if not ld_trail(h):
            h = h.replace("</head>", ld(trail) + "\n</head>", 1)
    elif '<nav class="crumb"' in h:          # long guides: keep their trail, shared style
        trail = ld_trail(h)
        if not trail: raise SystemExit("no breadcrumb data in " + path)
        h, n = re.subn(r'<nav class="crumb".*?</nav>', lambda _: C.crumbs("", trail), h, count=1, flags=re.S)
    elif url == HUB:                          # hub home: data only, the hero stays as it is
        if not ld_trail(h):
            h = h.replace("</head>", ld([("Home", "/"), (HUBNAME, HUB)]) + "\n</head>", 1)
    else:
        raise SystemExit("no breadcrumb found in " + path)
    if h != orig: open(path, "w", encoding="utf-8").write(h)
    return h != orig

done = total = 0
for d, _, fs in os.walk(hub):
    for f in sorted(fs):
        if not f.endswith(".html"): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, root).replace(os.sep, "/")
        url = "/" + rel
        if url.endswith("/index.html"): url = url[:-10]
        total += 1; done += prep(p, url)
print(f"{done} of {total} pages prepared")
