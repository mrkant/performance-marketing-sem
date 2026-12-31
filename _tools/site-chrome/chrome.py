"""Shared header, footer and hub bar for shashikant.jp. Generated HTML; edit menu.py, then run apply.py."""
import os, html, importlib.util
_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("menu", os.path.join(_here, "menu.py"))
M = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(M)
e = html.escape

def header(base="", current=None, skip="main-content"):
    L = lambda p: base + p
    items = []
    for g in M.GROUPS:
        cols = []
        for c in g["cols"]:
            lis = "".join(f'<li><a href="{L(h)}">{e(t)}</a></li>' for t, h in c["links"])
            cols.append(f'<div class="sk-mega__col"><p class="sk-mega__coltitle"><a href="{L(c["href"])}">{e(c["title"])}</a></p>'
                        f'<p class="sk-desc">{e(c["desc"])}</p><ul>{lis}</ul></div>')
        cur = ' data-current=""' if current == g["id"] else ""
        items.append(
            f'<li class="sk-nav__item"{cur}><details><summary>{e(g["label"])}</summary>'
            f'<div class="sk-mega"><div class="sk-mega__inner">'
            f'<div class="sk-mega__intro"><p class="sk-mega__title">{e(g["label"])}</p><p>{e(g["blurb"])}</p>'
            f'<a class="sk-mega__all" href="{L(M.ALL_GUIDES[1])}">{e(M.ALL_GUIDES[0])} →</a></div>'
            + "".join(cols) + '</div></div></details></li>')
    cur = ' data-current=""' if current == "tools" else ""
    items.append(f'<li class="sk-nav__item"{cur}><a class="sk-nav__link" href="{L(M.TOOLS[1])}">{e(M.TOOLS[0])}</a></li>')
    about = "".join(f'<li><a href="{L(h)}">{e(t)}</a></li>' for t, h in M.ABOUT)
    items.append(f'<li class="sk-nav__item sk-nav__item--about"><details><summary>About</summary><ul class="sk-small">{about}</ul></details></li>')
    langs = "".join(f'<li><a href="{L(h)}" hreflang="{c}" lang="{c}">{e(t)}</a></li>' for t, h, c in M.LANGS)
    search_svg = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
    globe = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg>'
    return ('<!-- sk-header:start (generated: do not edit by hand) -->\n'
        f'<a class="sk-skip" href="#{skip}">Skip to content</a>\n'
        '<div class="sk-topstrip"></div>\n'
        '<header class="sk-header"><div class="sk-wrap sk-header__row">'
        f'<a class="sk-brand" href="{L("/")}" aria-label="shashikant.jp home"><span class="sk-mono" aria-hidden="true">SK</span><span class="sk-word">shashikant<span>.jp</span></span></a>'
        f'<nav class="sk-nav" id="sk-nav" aria-label="Main"><ul class="sk-nav__list">{"".join(items)}</ul></nav>'
        f'<div class="sk-tools"><a class="sk-iconbtn" href="{L("/search.html")}" aria-label="Search the site">{search_svg}</a>'
        f'<details class="sk-lang"><summary aria-label="Language">{globe}<span class="sk-hide-sm">EN</span></summary><ul class="sk-small">{langs}'
        '<li class="sk-note">日本語, 한국어 and हिंदी cover the profile pages. The guides are in English for now.</li></ul></details>'
        '<button class="sk-burger" type="button" aria-expanded="false" aria-controls="sk-nav"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>Menu</span></button>'
        '</div></div></header>\n<!-- sk-header:end -->')

def footer(base=""):
    L = lambda p: base + p
    cols = []
    for g in M.GROUPS:
        lis = "".join(f'<li><a href="{L(c["href"])}">{e(c["title"])}</a></li>' for c in g["cols"])
        cols.append(f'<div><p class="sk-footer__h">{e(g["label"])}</p><ul>{lis}</ul></div>')
    site = "".join(f'<li><a href="{L(h)}">{e(t)}</a></li>' for t, h in [M.TOOLS, M.ALL_GUIDES, ("About", "/about.html")] + M.FOOTER_SITE)
    langs = " ".join(f'<a href="{L(h)}" hreflang="{c}" lang="{c}">{e(t)}</a>' for t, h, c in M.LANGS)
    return ('<!-- sk-footer:start (generated: do not edit by hand) -->\n'
        '<footer class="sk-footer"><div class="sk-wrap sk-footer__top">'
        f'<div class="sk-footer__brand"><a class="sk-brand" href="{L("/")}"><span class="sk-mono" aria-hidden="true">SK</span><span class="sk-word">shashikant<span>.jp</span></span></a>'
        '<p>Independent guides to marketing in Japan: costs, search, social, e-commerce and the rules. Educational material, not an offer of services.</p></div>'
        + "".join(cols) +
        f'<div><p class="sk-footer__h">This site</p><ul>{site}</ul></div>'
        '</div><div class="sk-wrap sk-footer__bottom">'
        '<span>© 2026 shashikant.jp</span>'
        f'<span class="sk-footer__langs">{langs}</span>'
        '</div></footer>\n<!-- sk-footer:end -->')

def hubbar(base, name, href, links, here):
    L = lambda p: base + p
    out = [f'<nav class="sk-hubbar" aria-label="In this hub"><div class="sk-wrap sk-hubbar__row"><a class="sk-hubbar__name" href="{L(href)}">{e(name)}</a>']
    for t, h in links:
        cur = ' aria-current="page"' if h == here else ""
        out.append(f'<a class="sk-hubbar__link" href="{L(h)}"{cur}>{e(t)}</a>')
    out.append('</div></nav>')
    return "".join(out)

def crumbs(base, items):
    lis = []
    for i, (t, h) in enumerate(items):
        if i == len(items) - 1: lis.append(f'<li aria-current="page">{e(t)}</li>')
        else: lis.append(f'<li><a href="{base + h}">{e(t)}</a></li>')
    return f'<nav class="sk-crumbs" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'

