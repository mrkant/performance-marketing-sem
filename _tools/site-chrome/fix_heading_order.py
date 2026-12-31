"""One-off fix: on the Marketing costs pages, later sections were inserted one element at a
time at the same spot, so each block came out in reverse (content first, its heading after).
This script puts each listed block back in reading order. Indices are top-level children of <main>.
Usage: python3 -I _tools/site-chrome/fix_heading_order.py <repo root>"""
import sys, os, re
from html.parser import HTMLParser
VOID = ('br', 'img', 'meta', 'link', 'input', 'hr', 'source', 'wbr')

class Top(HTMLParser):
    def __init__(s, src):
        super().__init__(convert_charrefs=True); s.src = src; s.depth = 0; s.inmain = False
        s.items = []; s.cur = None; s.lines = [0] + [m.end() for m in re.finditer("\n", src)]
    def off(s):
        l, c = s.getpos(); return s.lines[l - 1] + c
    def handle_starttag(s, t, a):
        if t == "main" and not s.inmain: s.inmain = True; s.md = s.depth
        elif s.inmain and s.depth == s.md + 1: s.cur = [s.off(), None, t, dict(a).get("id") or ""]
        if t not in VOID: s.depth += 1
    def handle_endtag(s, t):
        if t in VOID: return
        s.depth -= 1
        if s.inmain and s.depth == s.md + 1 and s.cur:
            s.cur[1] = s.src.index(">", s.off()) + 1; s.items.append(s.cur); s.cur = None
        if s.inmain and s.depth == s.md: s.inmain = False

# page: list of operations, ("rev", a, b) reverses items a..b; ("move", i, j) puts item i just before item j;
# ("drop", a, b) removes items a..b (a duplicate draft of the same section)
OPS = {
 "ad-creative-video-cost-japan": [("rev", 13, 22)],
 "advertising-brand-customer-experience-japan": [("rev", 18, 22)],
 "advertising-glossary-japan": [("rev", 8, 24)],
 "advertising-results-measurement-japan": [("rev", 21, 36)],
 "advertising-scenarios-japan": [("drop", 13, 39), ("rev", 66, 67)],
 "agency-types-japan": [("rev", 15, 22)],
 "choosing-an-agency-japan": [("rev", 11, 21)],
 "combining-advertising-media-japan": [("rev", 8, 21)],
 "marketing-decision-frame": [("rev", 12, 16)],
 "ecommerce-marketplace-cost-japan": [("rev", 15, 24)],
 "how-agencies-charge-japan": [("rev", 20, 27)],
 "": [("rev", 16, 24), ("rev", 42, 45)],
 "influencer-marketing-cost-japan": [("rev", 17, 24)],
 "line-official-account-cost-japan": [("rev", 13, 22)],
 "marketing-cost-faq-japan": [("rev", 19, 26)],
 "marketing-rules-japan": [("rev", 21, 23)],
 "official-sources-japan-advertising": [("rev", 19, 20), ("rev", 22, 25)],
 "paid-ads-japan": [("rev", 15, 30)],
 "sample-marketing-budgets-japan": [("rev", 11, 23)],
 "seo-cost-japan": [("rev", 15, 22)],
 "social-media-management-cost-japan": [("rev", 15, 22)],
 "website-landing-page-cost-japan": [("rev", 16, 23)],
 "newspaper-magazine-radio-advertising-japan": [("rev", 6, 13), ("move", 14, 17)],
 "train-station-advertising-japan": [("rev", 22, 29), ("move", 30, 33)],
 "tv-advertising-japan": [("rev", 12, 19), ("move", 20, 23)],
}
MARK = "<!-- heading-order: fixed -->"

def fix(path, ops):
    src = open(path, encoding="utf-8").read()
    if MARK in src: return False
    p = Top(src); p.feed(src); it = p.items
    edits = []  # (start, end, replacement)
    for op in ops:
        if op[0] == "rev":
            a, b = op[1], op[2]
            for k in range(a, b):  # only whitespace between the elements
                gap = src[it[k][1]:it[k + 1][0]]
                if gap.strip(): raise SystemExit(f"text between elements in {path}: {gap[:40]!r}")
            parts = [src[it[k][0]:it[k][1]] for k in range(a, b + 1)]
            edits.append((it[a][0], it[b][1], "\n".join(reversed(parts))))
        elif op[0] == "drop":
            a, b = op[1], op[2]
            edits.append((it[a][0], it[b + 1][0], ""))
        elif op[0] == "move":
            i, j = op[1], op[2]
            el = src[it[i][0]:it[i][1]]
            edits.append((it[i][0], it[i + 1][0], ""))
            edits.append((it[j][0], it[j][0], el + "\n"))
    for s, e, r in sorted(edits, key=lambda x: (x[0], x[1]), reverse=True):
        src = src[:s] + r + src[e:]
    src = src.replace("</main>", MARK + "\n</main>", 1)
    open(path, "w", encoding="utf-8").write(src)
    return True

root = sys.argv[1]; n = 0
for d, ops in OPS.items():
    n += fix(os.path.join(root, "marketing-costs-japan", d, "index.html"), ops)
print(f"{n} of {len(OPS)} pages fixed")
