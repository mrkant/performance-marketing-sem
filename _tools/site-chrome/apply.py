"""Put the shared header, hub bar and footer on pages.
Usage: python3 -I _tools/site-chrome/apply.py <repo root> <folder or page.html> [...]
Run again any time: it only replaces what sits between the sk-header / sk-footer markers.
First run on a page: replaces the page's old <header> (and the skip link before it) and its old <footer>."""
import sys, os, re, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
def load(n):
    s = importlib.util.spec_from_file_location(n, os.path.join(here, n + ".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
C = load("chrome"); H = load("hubs").HUBS
root = sys.argv[1]; folders = sys.argv[2:]
HEAD = ('<!-- sk-head:start --><link rel="stylesheet" href="/assets/css/site-chrome.css">'
        '<script>document.documentElement.classList.add("sk-js")</script>'
        '<script src="/assets/js/site-chrome.js" defer></script><!-- sk-head:end -->')

def url_of(rel):
    u = "/" + rel.replace(os.sep, "/")
    return u[:-10] if u.endswith("/index.html") else u

def block(url, skip):
    hub = next((h for h in H if url.startswith(h)), None)
    group = H[hub]["group"] if hub else None
    out = C.header("", group, skip)
    if hub:
        bar = C.hubbar("", H[hub]["name"], hub, H[hub]["links"], url)
        out = out.replace("\n<!-- sk-header:end -->", "\n" + bar + "\n<!-- sk-header:end -->")
    return out

def apply(path, url):
    h = open(path, encoding="utf-8").read(); orig = h
    m = re.search(r'<main\b[^>]*\bid="([^"]+)"', h)
    skip = m.group(1) if m else "main-content"
    if not m:
        h = h.replace("<main", '<main id="main-content"', 1)
    # head
    if "<!-- sk-head:start -->" in h:
        h = re.sub(r"<!-- sk-head:start -->.*?<!-- sk-head:end -->", HEAD, h, flags=re.S)
    else:
        h = h.replace("</head>", HEAD + "\n</head>", 1)
    # header
    hb = block(url, skip)
    if "<!-- sk-header:start" in h:
        h = re.sub(r"<!-- sk-header:start.*?<!-- sk-header:end -->", lambda _: hb, h, flags=re.S)
    else:
        h, n = re.subn(r'<a class="skip(?:-link)?" href="#[^"]+">\s*Skip to content\s*</a>\s*<header\b.*?</header>', lambda _: hb, h, count=1, flags=re.S)
        if n != 1:  # header with no skip link in front of it
            h, n = re.subn(r'(?:<!-- Header -->\s*)?<header\b.*?</header>', lambda _: hb, h, count=1, flags=re.S)
        if n != 1: raise SystemExit("no old header found in " + path)
    # footer
    fb = C.footer("")
    if "<!-- sk-footer:start" in h:
        h = re.sub(r"<!-- sk-footer:start.*?<!-- sk-footer:end -->", lambda _: fb, h, flags=re.S)
    else:
        h, n = re.subn(r"<footer\b.*?</footer>", lambda _: fb, h, count=1, flags=re.S)
        if n != 1:  # page had no footer: add one after </main>
            i = h.rfind("</main>")
            if i < 0: raise SystemExit("no footer and no </main> in " + path)
            h = h[:i + 7] + "\n" + fb + h[i + 7:]
    # old page CSS written for a bare <header>/<footer> must not style the shared ones
    def scope(css):
        css = re.sub(r'(?<![\w.#:-])header(?!:not\(\.sk-)(?=[\s,{:>+~\[])', 'header:not(.sk-header)', css)
        return re.sub(r'(?<![\w.#:-])footer(?!:not\(\.sk-)(?=[\s,{:>+~\[])', 'footer:not(.sk-footer)', css)
    h = re.sub(r'(<style\b[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + scope(m.group(2)) + m.group(3), h, flags=re.S)
    if h != orig:
        open(path, "w", encoding="utf-8").write(h)
    return h != orig

# Full-screen app pages that keep their own layout for now
EXCLUDE = {"free-tools/marketing-incrementality/index.html"}
changed = 0; total = 0
for f in folders:
    if f.endswith(".html"):  # a single page, such as a root page
        p = os.path.join(root, f); rel = os.path.relpath(p, root)
        total += 1; changed += apply(p, url_of(rel)); continue
    for d, _, fs in os.walk(os.path.join(root, f)):
        for name in sorted(fs):
            if not name.endswith(".html"): continue
            p = os.path.join(d, name); rel = os.path.relpath(p, root)
            if rel.replace(os.sep, '/') in EXCLUDE: continue
            total += 1; changed += apply(p, url_of(rel))
print(f"{changed} of {total} pages updated")
