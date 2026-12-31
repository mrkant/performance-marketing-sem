"""One-off preparation of the Marketing costs pages before apply.py runs.
Usage: python3 -I _tools/site-chrome/prep_costs.py <repo root>
- Breadcrumbs become Home > Marketing costs in Japan > page, on the page and in the structured data.
- Two pages with their own layout get a header and footer placeholder that apply.py fills.
Safe to run again: pages already done are left alone."""
import sys, os, re, json, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("chrome", os.path.join(here, "chrome.py")); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
root = sys.argv[1]; hubdir = os.path.join(root, "marketing-costs-japan")
SITE = "https://shashikant.jp"; HUB = "/marketing-costs-japan/"; HUBNAME = "Marketing costs in Japan"

def fix_ld(h):
    """Rewrite BreadcrumbList: Home, hub, then whatever came after the hub. Returns (html, trail)."""
    trail = None
    def one(m):
        nonlocal trail
        src = m.group(1); d = json.loads(src)
        fmt = next(((i, a) for i in (1, None) for a in (False, True) if json.dumps(d, indent=i, ensure_ascii=a) == src), (1, False))
        nodes = d.get("@graph", [d]) if isinstance(d, dict) else d
        for n in nodes:
            if isinstance(n, dict) and n.get("@type") == "BreadcrumbList":
                items = n["itemListElement"]
                k = next(i for i, x in enumerate(items) if x.get("item") == SITE + HUB)
                rest = [(x["name"], x["item"]) for x in items[k + 1:]]
                trail = [("Home", SITE + "/"), (HUBNAME, SITE + HUB)] + rest
                n["itemListElement"] = [{"@type": "ListItem", "position": i + 1, "name": t, "item": u} for i, (t, u) in enumerate(trail)]
        return m.group(0).replace(src, json.dumps(d, indent=fmt[0], ensure_ascii=fmt[1]))
    h = re.sub(r'<script type="application/ld\+json">(.*?)</script>', one, h, flags=re.S)
    return h, trail

def crumbs_html(trail):
    return C.crumbs("", [(t, u[len(SITE):]) for t, u in trail])

def prep(path):
    h = open(path, encoding="utf-8").read(); orig = h
    if 'class="sk-crumbs"' in h:
        return False
    h, trail = fix_ld(h)
    if not trail: raise SystemExit("no breadcrumb data in " + path)
    nav = crumbs_html(trail)
    if '<nav class="crumb">' in h:                       # the usual cost page
        h, n = re.subn(r'<nav class="crumb">.*?</nav>', lambda _: nav, h, count=1, flags=re.S)
    elif '<div class="top">' in h:                        # train-station measurement page
        h, n = re.subn(r'<div class="top">.*?</div></div>\s*<div class="wrap">', lambda _: '<header></header>\n<div class="wrap" id="main-content" role="main">', h, count=1, flags=re.S)
        h = re.sub(r'<div class="crumb">.*?</div>', lambda _: nav, h, count=1, flags=re.S)
        i = h.find('<div class="disc">'); j = h.find('</div>', i) + 6; j = h.find('</div>', j) + 6
        h = h[:j] + "\n<footer></footer>" + h[j:]
    else:                                                 # decision frame: second header holds the breadcrumb
        h, n = re.subn(r'</header>\s*<header>.*?</header>', '</header>', h, count=1, flags=re.S)
        h = re.sub(r'(<main\b[^>]*>)', lambda m: m.group(1) + '\n' + nav, h, count=1)
    if n != 1: raise SystemExit("breadcrumb not found in " + path)
    if h != orig: open(path, "w", encoding="utf-8").write(h)
    return h != orig

done = 0; total = 0
for d, _, fs in os.walk(hubdir):
    for f in sorted(fs):
        if f.endswith(".html"):
            total += 1; done += prep(os.path.join(d, f))
print(f"{done} of {total} pages prepared")
