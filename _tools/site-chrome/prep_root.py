"""One-off preparation of the home and profile pages before apply.py runs.
Usage: python3 -I _tools/site-chrome/prep_root.py <repo root>
Adds a Home > page breadcrumb (dark style, these pages are dark) and matching
BreadcrumbList data. The home page and the Writing page (which already has one) are left alone.
Safe to run again."""
import sys, os, re, json, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("chrome", os.path.join(here, "chrome.py")); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
root = sys.argv[1]; SITE = "https://shashikant.jp"
PAGES = {"about.html": "About", "journey.html": "Career journey", "search-media-ecommerce.html": "What I do",
         "selected-work.html": "Selected work", "services.html": "Services", "japan-apac.html": "Japan and APAC",
         "contact.html": "Contact", "professional-boundaries.html": "Professional note",
         "privacy.html": "Privacy", "search.html": "Site search"}
done = 0
for f, name in PAGES.items():
    p = os.path.join(root, f); h = open(p, encoding="utf-8").read(); orig = h
    if 'class="sk-crumbs' in h: continue
    trail = [("Home", "/"), (name, "/" + f)]
    nav = C.crumbs("", trail).replace('class="sk-crumbs"', 'class="sk-crumbs sk-crumbs--dark"')
    h, n = re.subn(r'(<main\b[^>]*>)', lambda m: m.group(1) + '\n<div class="sk-wrap">' + nav + '</div>', h, count=1)
    if n != 1: raise SystemExit("no <main> in " + f)
    if "BreadcrumbList" not in h:
        d = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + u} for i, (t, u) in enumerate(trail)]}
        h = h.replace("</head>", '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>\n</head>", 1)
    if h != orig: open(p, "w", encoding="utf-8").write(h); done += 1
print(f"{done} of {len(PAGES)} pages prepared")
