#!/usr/bin/env python3
"""Build the explainers site.

    python3 tools/build.py

Reads src/taxonomy.json and every src/<slug>/explainer.json + page.html, then writes:

    <slug>/index.html          each explainer, with the site header and footer added
    index.html                 home
    topics/…/index.html        one page per category that has content
    tags/…/index.html          one page per tag in use
    series/…/index.html        one page per series
    browse/index.html          every explainer, filterable
    search.json                the search index used by assets/site.js
    404.html

Standard library only. Every link is relative, so the site works under /explainers/
on GitHub Pages and from a local server alike.
"""
import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
E = html.escape
WARN = []


def warn(msg):
    WARN.append(msg)
    print("WARNING:", msg, file=sys.stderr)


# ---------------------------------------------------------------- load
TAX = json.loads((SRC / "taxonomy.json").read_text())
SITE = TAX["site"]
TAGS = TAX.get("tags", {})
SERIES = TAX.get("series", {})


def flatten(tree, parent=None):
    out = {}
    for key, node in tree.items():
        path = f"{parent}/{key}" if parent else key
        kids = node.get("children", {})
        out[path] = {"name": node["name"], "blurb": node.get("blurb", ""), "parent": parent,
                     "children": [f"{path}/{k}" for k in kids]}
        out.update(flatten(kids, path))
    return out


CATS = flatten(TAX["categories"])
DOMAINS = list(TAX["categories"].keys())


def ancestors(path):
    parts = path.split("/")
    return ["/".join(parts[: i + 1]) for i in range(len(parts))]


def load_explainers():
    items, drafts = [], set()
    for meta_file in sorted(SRC.glob("*/explainer.json")):
        slug = meta_file.parent.name
        meta = json.loads(meta_file.read_text())
        if meta.get("draft"):
            print("skip draft:", slug)
            drafts.add(slug)
            continue
        page = meta_file.parent / "page.html"
        if not page.exists():
            warn(f"{slug}: missing page.html")
            continue
        meta["slug"] = slug
        meta.setdefault("also_in", [])
        meta.setdefault("related", [])
        meta.setdefault("tags", [])
        meta.setdefault("sequence", 0)
        for c in [meta["category"], *meta["also_in"]]:
            if c not in CATS:
                warn(f"{slug}: unknown category '{c}' (add it to src/taxonomy.json)")
        for t in meta["tags"]:
            if t not in TAGS:
                warn(f"{slug}: unknown tag '{t}' (add it to the tags list in src/taxonomy.json)")
        text = page.read_text()
        check_citations(slug, text)
        meta["_html"] = text
        meta["_stats"] = stats(text)
        meta["_headings"] = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h2[^>]*>(.*?)</h2>", text, re.S)]
        items.append(meta)
    known = {x["slug"] for x in items}
    for x in items:
        for r in x["related"]:
            if r not in known:
                warn(f"{x['slug']}: related '{r}' not found")
    # Drafts can sit in a series while under review; leave them out until published.
    for sid, s in SERIES.items():
        for r in s["items"]:
            if r not in known and r not in drafts:
                warn(f"series {sid}: '{r}' not found")
        s["items"] = [r for r in s["items"] if r in known]
    items.sort(key=lambda x: (x["date"], x["sequence"]), reverse=True)
    return items


def check_citations(slug, text):
    """Warn unless every [n] link resolves, every reference is cited, and references run 1..n."""
    defined = [int(n) for n in re.findall(r'<li id="ref-(\d+)"', text)]
    cited = {int(n) for n in re.findall(r'href="#ref-(\d+)"', text)}
    if not defined:
        warn(f"{slug}: no References list (<li id=\"ref-n\">)")
        return
    if defined != list(range(1, len(defined) + 1)):
        warn(f"{slug}: references are not numbered 1..{len(defined)}")
    for n in sorted(cited - set(defined)):
        warn(f"{slug}: citation [{n}] has no reference")
    for n in sorted(set(defined) - cited):
        warn(f"{slug}: reference [{n}] is never cited")


def stats(text):
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.S)
    mermaid = len(re.findall(r'class="mermaid"', text))
    figures = len(re.findall(r"<svg\b", body)) - len(re.findall(r'aria-hidden="true"', body))
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    return {"mermaid": mermaid, "diagrams": mermaid + max(figures, 0), "minutes": max(1, round(words / 230))}


EXPL = load_explainers()
BY_SLUG = {x["slug"]: x for x in EXPL}


def series_of(slug):
    """Every (series id, series) this explainer belongs to, in taxonomy order."""
    return [(sid, s) for sid, s in SERIES.items() if slug in s["items"]]


def home_paths(x):
    return set(ancestors(x["category"]))


def listed_paths(x):
    """Every category page this explainer appears on (home branch plus cross-listings)."""
    out = set(ancestors(x["category"]))
    for c in x["also_in"]:
        out.update(ancestors(c))
    return out


def in_category(path, include_cross=True):
    return [x for x in EXPL if path in (listed_paths(x) if include_cross else home_paths(x))]


def count(path):
    return len(in_category(path))


def live(path):
    return count(path) > 0


TAGS_USED = sorted({t for x in EXPL for t in x["tags"]}, key=lambda t: (-sum(t in x["tags"] for x in EXPL), t))


# ---------------------------------------------------------------- shared markup
def up(depth):
    return "../" * depth


def long_date(s):
    d = date.fromisoformat(s)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def crumb_names(path):
    return [CATS[p]["name"] for p in ancestors(path)]


ICON = {
    "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>',
    "theme": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 0 0 16z" fill="currentColor"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    "github": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.5-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.4 1.1 2.9.8.1-.6.4-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.3.1-2.7 0 0 .8-.3 2.8 1a9.6 9.6 0 0 1 5 0c1.9-1.3 2.8-1 2.8-1 .5 1.4.2 2.4.1 2.7.6.7 1 1.6 1 2.7 0 3.9-2.3 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2Z"/></svg>',
}

THEME_BOOT = ("<script>try{var t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t}catch(e){}</script>")
# Explainer pages also restore a hidden contents sidebar, using the same "toc" key as the books site.
EXPLAINER_BOOT = ("<script>try{var d=document.documentElement,t=localStorage.getItem('theme');if(t)d.dataset.theme=t;"
                  "if(localStorage.getItem('toc')==='hidden')d.dataset.toc='hidden';"
                  "if(localStorage.getItem('width')==='wide')d.dataset.width='wide'}catch(e){}</script>")
ICON["menu"] = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
# Same icons and "width" setting as the books site's wide-layout toggle.
ICON["widen"] = '<svg class="i-widen" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h18M7 8l-4 4 4 4M17 8l4 4-4 4"/></svg>'
ICON["narrow"] = '<svg class="i-narrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12h7M14 12h7M7 8l4 4-4 4M17 8l-4 4 4 4"/></svg>'
ICON["close"] = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>'


def page_sections(text):
    """(id, heading text) for each <section id=...> whose first <h2> names it, in page order."""
    out = []
    starts = [m for m in re.finditer(r'<section\b[^>]*\bid="([^"]+)"[^>]*>', text)]
    for i, m in enumerate(starts):
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        h = re.search(r"<h2[^>]*>(.*?)</h2>", text[m.end():end], re.S)
        if h:
            out.append((m.group(1), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h.group(1))).strip()))
    return out


def contents_nav(title, sections):
    """The left contents sidebar for one explainer page."""
    items = "".join(f'<li><a href="#{E(sid)}">{E(head)}</a></li>' for sid, head in sections)
    return (f'<nav class="xtoc" id="xtoc" aria-label="On this page"><div class="xtoc-head"><a class="xtoc-title" href="#">{E(title)}</a>'
            f'<button class="xtoc-close" type="button" aria-controls="xtoc" aria-label="Close contents">{ICON["close"]}</button></div>'
            f'<ol>{items}</ol></nav>'
            '<button class="xtop" type="button">Back to top</button>')


def header(d, active=""):
    r = up(d)
    links = [("Topics", "topics/"), ("Series", "series/"), ("Tags", "tags/"), ("Browse all", "browse/")]
    nav = "".join(f'<a href="{r}{h}"{" aria-current=page" if active == h else ""}>{n}</a>' for n, h in links)
    return f'''<header class="xh" data-root="{r}"><div class="xh-in">
<a class="xh-brand" href="{r}"><img src="{r}assets/favicon.svg" alt="" width="28" height="28"><span>{E(SITE["short"])}</span></a>
<nav class="xh-nav" aria-label="Site">{nav}<a href="{E(SITE["books"])}">Books ↗</a></nav>
<div class="xh-tools"><div class="xs" role="search"><label class="xs-box">{ICON["search"]}<input type="search" placeholder="Search explainers" aria-label="Search explainers" autocomplete="off"><kbd>/</kbd></label><div class="xs-res" hidden></div></div>
<button class="xh-btn theme-toggle" type="button" aria-label="Toggle dark mode">{ICON["theme"]}</button>
<a class="xh-btn" href="{E(SITE["repo"])}" aria-label="GitHub repository">{ICON["github"]}</a></div>
</div></header>'''


def writers_text():
    counts = {}
    for x in EXPL:
        w = x.get("written_with", "").strip()
        if w:
            counts[w] = counts.get(w, 0) + 1
    names = sorted(counts, key=lambda w: (-counts[w], w))
    if not names:
        return "Claude"
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def footer(d):
    r = up(d)
    return f'''<footer class="xf"><div class="wrap">
<p>{E(SITE["title"])}. Written by {E(writers_text())}. Orchestrated by Shayne Meyer. Built with a small Python script and hosted on GitHub Pages.</p>
<p>Content <a href="{E(SITE["repo"])}/blob/main/LICENSE-content">CC BY 4.0</a> · Code <a href="{E(SITE["repo"])}/blob/main/LICENSE">MIT</a> ·
<a href="{E(SITE["repo"])}/issues">Report a mistake</a> · <a href="{E(SITE["books"])}">Books</a> · <a href="{r}browse/">Browse all</a></p>
</div></footer>'''


def page(d, title, body, active="", desc=""):
    r = up(d)
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc or SITE["tagline"])}">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{r}assets/site.css">{THEME_BOOT}
</head><body>{header(d, active)}<main>{body}</main>{footer(d)}<script src="{r}assets/site.js"></script></body></html>
'''


def chip_tags(tags, d):
    r = up(d)
    return '<ul class="chips">' + "".join(f'<li><a href="{r}tags/{t}/">{E(t)}</a></li>' for t in tags) + "</ul>"


def card(x, d, note=""):
    r = up(d)
    st = x["_stats"]
    badge = "".join(f'<span class="badge">{E(s["title"])} · part {s["items"].index(x["slug"]) + 1} of {len(s["items"])}</span>'
                    for _, s in series_of(x["slug"]))
    cats = sorted(listed_paths(x))
    return f'''<article class="xc" data-cats="{E(" ".join(cats))}" data-tags="{E(" ".join(x["tags"]))}" data-date="{x["date"]}{x["sequence"]:03d}" data-title="{E(x["title"].lower())}">
<p class="xc-path">{" › ".join(E(n) for n in crumb_names(x["category"]))}{f' <em>{E(note)}</em>' if note else ""}</p>
<h3><a href="{r}{x["slug"]}/">{E(x["title"])}</a></h3>{badge}
<p class="xc-sum">{E(x["summary"])}</p>
<p class="xc-meta">{st["diagrams"]} diagrams · {st["minutes"]} min · {long_date(x["date"])}</p>
{chip_tags(x["tags"], d)}</article>'''


def cat_card(path, d):
    r = up(d)
    c = CATS[path]
    kids = [k for k in c["children"] if live(k)]
    sub = f'<p class="tc-kids">{" · ".join(E(CATS[k]["name"]) for k in kids)}</p>' if kids else ""
    n = count(path)
    return f'''<a class="tc" href="{r}topics/{path}/"><span class="tc-ico" aria-hidden="true"></span>
<h3>{E(c["name"])}</h3><p>{E(c["blurb"])}</p>{sub}<span class="tc-n">{n} explainer{"s" if n != 1 else ""}</span></a>'''


def breadcrumbs(path, d, tail=None):
    r = up(d)
    parts = [f'<a href="{r}">Home</a>', f'<a href="{r}topics/">Topics</a>']
    for p in ancestors(path) if path else []:
        parts.append(f'<a href="{r}topics/{p}/">{E(CATS[p]["name"])}</a>')
    if tail:
        parts.append(f"<span>{E(tail)}</span>")
    return '<nav class="bc" aria-label="Breadcrumb">' + '<i aria-hidden="true">›</i>'.join(parts) + "</nav>"


def write(rel, text):
    f = ROOT / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)


# ---------------------------------------------------------------- explainer pages
BAR_CSS = '<link rel="stylesheet" href="{r}assets/explainer-chrome.css">'


def explainer_pages():
    for x in EXPL:
        d = 1
        r = up(d)
        memberships = series_of(x["slug"])
        crumbs = "".join(f'<a href="{r}topics/{p}/">{E(CATS[p]["name"])}</a><i aria-hidden="true">›</i>' for p in ancestors(x["category"]))
        top = f'''<!-- site:top -->{BAR_CSS.format(r=r)}<div class="xb" data-root="{r}"><div class="xb-in">
<button class="xb-btn xtoc-open" type="button" aria-controls="xtoc" aria-expanded="false" aria-label="Contents"><span class="i-open">{ICON["menu"]}</span><span class="i-close">{ICON["close"]}</span></button>
<a class="xb-brand" href="{r}"><img src="{r}assets/favicon.svg" alt="" width="24" height="24"><span>{E(SITE["short"])}</span></a>
<div class="xb-tools"><div class="xs" role="search"><label class="xs-box">{ICON["search"]}<input type="search" placeholder="Search" aria-label="Search explainers" autocomplete="off"><kbd>/</kbd></label><div class="xs-res" hidden></div></div>
<button class="xb-btn width-toggle" type="button" aria-label="Use wide layout" aria-pressed="false">{ICON["widen"]}{ICON["narrow"]}</button>
<button class="xb-btn theme-toggle" type="button" data-reload aria-label="Toggle dark mode">{ICON["theme"]}</button></div>
</div></div><div class="xbc"><nav class="xb-bc" aria-label="Breadcrumb">{crumbs}<span aria-current="page">{E(x["title"])}</span></nav></div>{contents_nav(x["title"], page_sections(x["_html"]))}<!-- /site:top -->'''
        # Footer: series, related, more in this topic.
        blocks = []
        for sid, s in memberships:
            i = s["items"].index(x["slug"])
            steps = "".join(
                f'<li{" aria-current=step" if it == x["slug"] else ""}><a href="{r}{it}/"><b>{n + 1}</b>{E(BY_SLUG[it]["title"]) if it in BY_SLUG else E(it)}</a></li>'
                for n, it in enumerate(s["items"]))
            prev_ = f'<a class="xp-btn" href="{r}{s["items"][i - 1]}/">← {E(BY_SLUG[s["items"][i - 1]]["title"])}</a>' if i > 0 else "<span></span>"
            next_ = f'<a class="xp-btn next" href="{r}{s["items"][i + 1]}/">{E(BY_SLUG[s["items"][i + 1]]["title"])} →</a>' if i + 1 < len(s["items"]) else f'<a class="xp-btn" href="{r}series/">More series →</a>'
            blocks.append(f'<section class="xp-series"><h2>Part {i + 1} of {len(s["items"])} in <a href="{r}series/{sid}/">{E(s["title"])}</a></h2><ol>{steps}</ol><div class="xp-pn">{prev_}{next_}</div></section>')
        seen = {x["slug"], *(it for _, s in memberships for it in s["items"])}
        rel = [BY_SLUG[k] for k in x["related"] if k in BY_SLUG and k not in seen]
        seen.update(k["slug"] for k in rel)
        # Fill with explainers sharing the most tags.
        scored = sorted((y for y in EXPL if y["slug"] not in seen), key=lambda y: -len(set(y["tags"]) & set(x["tags"])))
        rel += [y for y in scored if set(y["tags"]) & set(x["tags"])][: max(0, 3 - len(rel))]
        if rel:
            cards = "".join(f'<a class="xp-card" href="{r}{y["slug"]}/"><small>{" › ".join(E(n) for n in crumb_names(y["category"]))}</small><b>{E(y["title"])}</b><span>{E(y["summary"])}</span></a>' for y in rel)
            blocks.append(f'<section><h2>Related</h2><div class="xp-cards">{cards}</div></section>')
        tags = "".join(f'<a href="{r}tags/{t}/">{E(t)}</a>' for t in x["tags"])
        also = "".join(f'<a href="{r}topics/{c}/">{" › ".join(E(n) for n in crumb_names(c))}</a>' for c in x["also_in"])
        blocks.append(f'''<section class="xp-meta"><div><h2>Filed under</h2><p class="xp-links"><a href="{r}topics/{x["category"]}/">{" › ".join(E(n) for n in crumb_names(x["category"]))}</a>{also}</p></div>
<div><h2>Tags</h2><p class="xp-links">{tags}</p></div>
<div><h2>About</h2><p>Writer: {E(x.get("written_with", "Claude"))} · Editor: {E(x.get("author", "Shayne Meyer"))} · Updated {long_date(x["date"])}. <a href="{E(SITE["repo"])}/issues">Report a mistake</a>.</p></div></section>''')
        bottom = f'<!-- site:bottom --><aside class="xp" aria-label="More explainers"><div class="xp-in">{"".join(blocks)}</div></aside><script src="{r}assets/site.js"></script><!-- /site:bottom -->'

        text = x["_html"]
        # The sidebar replaces the page's own horizontal section nav, which ran off narrow screens.
        text = re.sub(r'<nav class="nav"[^>]*>.*?</nav>', "", text, count=1, flags=re.S)
        text = text.replace("<head>", "<head>\n" + EXPLAINER_BOOT + f'\n<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">', 1)
        text = text.replace("<body>", "<body>\n" + top, 1)
        # Put the footer before the page's own <script> tags so it renders even if they fail.
        idx = text.rfind("</body>")
        text = text[:idx] + bottom + "\n" + text[idx:]
        write(f'{x["slug"]}/index.html', text)


# ---------------------------------------------------------------- index pages
def home():
    d = 0
    domains = "".join(cat_card(p, d) for p in DOMAINS if live(p))
    latest = "".join(card(x, d) for x in EXPL[:6])
    ser = "".join(series_card(sid, d) for sid in SERIES if any(i in BY_SLUG for i in SERIES[sid]["items"]))
    tagc = "".join(f'<a href="tags/{t}/">{E(t)}<b>{sum(t in x["tags"] for x in EXPL)}</b></a>' for t in TAGS_USED)
    total_d = sum(x["_stats"]["diagrams"] for x in EXPL)
    topics_n = sum(1 for p in CATS if live(p) and not [k for k in CATS[p]["children"] if live(k)])
    body = f'''<section class="hero"><div class="wrap">
<h1>{E(SITE["tagline"])}</h1><p class="lead">{E(SITE["lead"])}</p>
<div class="hero-search xs" role="search"><label class="xs-box big">{ICON["search"]}<input type="search" placeholder="Search: podman, wsl, ports, compose…" aria-label="Search explainers" autocomplete="off"><kbd>/</kbd></label><div class="xs-res" hidden></div></div>
<ul class="stats"><li><b>{len(EXPL)}</b> explainers</li><li><b>{total_d}</b> diagrams</li><li><b>{topics_n}</b> topics</li><li><b>{len(TAGS_USED)}</b> tags</li></ul>
</div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Browse by topic</h2><a href="topics/">All topics {ICON["arrow"]}</a></div><div class="grid">{domains}</div></div></section>
{f'<section class="band tint"><div class="wrap"><div class="head"><h2>Series</h2><a href="series/">All series {ICON["arrow"]}</a></div><div class="grid">{ser}</div></div></section>' if ser else ""}
<section class="band"><div class="wrap"><div class="head"><h2>Latest</h2><a href="browse/">Browse all {ICON["arrow"]}</a></div><div class="grid">{latest}</div></div></section>
<section class="band tint"><div class="wrap"><div class="head"><h2>Tags</h2><a href="tags/">All tags {ICON["arrow"]}</a></div><div class="cloud">{tagc}</div></div></section>'''
    write("index.html", page(d, SITE["title"], body))


def series_card(sid, d):
    r = up(d)
    s = SERIES[sid]
    steps = "".join(f'<li>{E(BY_SLUG[i]["title"])}</li>' for i in s["items"] if i in BY_SLUG)
    return f'<a class="sc" href="{r}series/{sid}/"><h3>{E(s["title"])}</h3><p>{E(s["blurb"])}</p><ol>{steps}</ol></a>'


def tree_html(paths, d):
    r = up(d)
    out = "<ul>"
    for p in paths:
        if not live(p):
            continue
        kids = [k for k in CATS[p]["children"] if live(k)]
        out += f'<li><a href="{r}topics/{p}/">{E(CATS[p]["name"])}</a> <span class="n">{count(p)}</span>{tree_html(kids, d) if kids else ""}</li>'
    return out + "</ul>"


def topics():
    d = 1
    planned = [p for p in CATS if not live(p) and CATS[p]["parent"] is None]
    body = f'''<section class="phead"><div class="wrap"><nav class="bc"><a href="../">Home</a><i>›</i><span>Topics</span></nav>
<h1>Topics</h1><p class="lead">Every explainer has one home topic. Some are cross-listed where they also belong.</p></div></section>
<section class="band"><div class="wrap two"><div><h2>All topics</h2><div class="tree">{tree_html(DOMAINS, d)}</div></div>
<div><h2>Domains</h2><div class="grid one">{"".join(cat_card(p, d) for p in DOMAINS if live(p))}</div>
{f'<p class="muted">Coming later: {", ".join(E(CATS[p]["name"]) for p in planned)}.</p>' if planned else ""}</div></div></section>'''
    write("topics/index.html", page(d, f'Topics · {SITE["short"]}', body, "topics/"))
    for path, c in CATS.items():
        if not live(path):
            continue
        d = 2 + path.count("/")
        kids = [k for k in c["children"] if live(k)]
        home_here = in_category(path, include_cross=False)
        cross = [x for x in in_category(path) if x not in home_here]
        sids = [sid for sid, s in SERIES.items() if any(i in BY_SLUG and path in home_paths(BY_SLUG[i]) for i in s["items"])]
        parts = []
        if kids:
            parts.append(f'<section class="band"><div class="wrap"><h2>Topics in {E(c["name"])}</h2><div class="grid">{"".join(cat_card(k, d) for k in kids)}</div></div></section>')
        if sids:
            parts.append(f'<section class="band tint"><div class="wrap"><h2>Series</h2><div class="grid">{"".join(series_card(s, d) for s in sids)}</div></div></section>')
        if home_here:
            parts.append(f'<section class="band"><div class="wrap"><h2>Explainers</h2><div class="grid">{"".join(card(x, d) for x in home_here)}</div></div></section>')
        if cross:
            parts.append(f'<section class="band tint"><div class="wrap"><h2>Also relevant here</h2><p class="muted">Filed under another topic, cross-listed because they cover {E(c["name"])} too.</p><div class="grid">{"".join(card(x, d, "cross-listed") for x in cross)}</div></div></section>')
        body = f'''<section class="phead"><div class="wrap">{breadcrumbs(c["parent"], d, c["name"]) if c["parent"] else breadcrumbs("", d, c["name"])}
<h1>{E(c["name"])}</h1><p class="lead">{E(c["blurb"])}</p><p class="muted">{count(path)} explainers · <a href="{up(d)}browse/?topic={path}">Filter these</a></p></div></section>{"".join(parts)}'''
        write(f"topics/{path}/index.html", page(d, f'{c["name"]} · {SITE["short"]}', body, "topics/", c["blurb"]))


def tags():
    d = 1
    rows = "".join(f'<tr><td><a href="{t}/">{E(t)}</a></td><td>{E(TAGS.get(t, ""))}</td><td class="num">{sum(t in x["tags"] for x in EXPL)}</td></tr>' for t in TAGS_USED)
    body = f'''<section class="phead"><div class="wrap"><nav class="bc"><a href="../">Home</a><i>›</i><span>Tags</span></nav>
<h1>Tags</h1><p class="lead">Tags cut across topics: an explainer has one topic but many tags.</p></div></section>
<section class="band"><div class="wrap"><table class="tt"><thead><tr><th>Tag</th><th>Meaning</th><th class="num">Explainers</th></tr></thead><tbody>{rows}</tbody></table></div></section>'''
    write("tags/index.html", page(d, f'Tags · {SITE["short"]}', body, "tags/"))
    for t in TAGS_USED:
        d = 2
        hits = [x for x in EXPL if t in x["tags"]]
        body = f'''<section class="phead"><div class="wrap"><nav class="bc"><a href="../../">Home</a><i>›</i><a href="../">Tags</a><i>›</i><span>{E(t)}</span></nav>
<h1>{E(t)}</h1><p class="lead">{E(TAGS.get(t, ""))}</p><p class="muted">{len(hits)} explainer{"s" if len(hits) != 1 else ""} · <a href="../../browse/?tag={t}">Combine with other filters</a></p></div></section>
<section class="band"><div class="wrap"><div class="grid">{"".join(card(x, d) for x in hits)}</div></div></section>'''
        write(f"tags/{t}/index.html", page(d, f'{t} · {SITE["short"]}', body, "tags/"))


def series_pages():
    """Write the series index and one page per series, skipping series with no published items."""
    d = 1
    live_series = {sid: s for sid, s in SERIES.items() if s["items"]}
    cards = "".join(series_card(sid, d) for sid in live_series)
    body = f'''<section class="phead"><div class="wrap"><nav class="bc"><a href="../">Home</a><i>›</i><span>Series</span></nav>
<h1>Series</h1><p class="lead">Explainers meant to be read in order.</p></div></section>
<section class="band"><div class="wrap"><div class="grid">{cards}</div></div></section>'''
    write("series/index.html", page(d, f'Series · {SITE["short"]}', body, "series/"))
    for sid, s in live_series.items():
        d = 2
        items = [BY_SLUG[i] for i in s["items"] if i in BY_SLUG]
        steps = "".join(f'<li><span class="step">{n + 1}</span>{card(x, d)}</li>' for n, x in enumerate(items))
        body = f'''<section class="phead"><div class="wrap"><nav class="bc"><a href="../../">Home</a><i>›</i><a href="../">Series</a><i>›</i><span>{E(s["title"])}</span></nav>
<h1>{E(s["title"])}</h1><p class="lead">{E(s["blurb"])}</p>{f'<p><a class="btn" href="../../{items[0]["slug"]}/">Start with part 1 {ICON["arrow"]}</a></p>' if items else ""}</div></section>
<section class="band"><div class="wrap"><ol class="path">{steps}</ol></div></section>'''
        write(f"series/{sid}/index.html", page(d, f'{s["title"]} · {SITE["short"]}', body, "series/", s["blurb"]))


def browse():
    d = 1
    def opt_tree(paths, depth=0):
        out = ""
        for p in paths:
            if live(p):
                out += f'<option value="{p}">{"  " * depth}{"— " if depth else ""}{E(CATS[p]["name"])} ({count(p)})</option>'
                out += opt_tree(CATS[p]["children"], depth + 1)
        return out
    tagbtns = "".join(f'<button type="button" class="tagf" data-tag="{t}" aria-pressed="false">{E(t)}</button>' for t in TAGS_USED)
    body = f'''<section class="phead"><div class="wrap"><nav class="bc"><a href="../">Home</a><i>›</i><span>Browse all</span></nav>
<h1>Browse all explainers</h1><p class="lead">Narrow by topic, combine tags, or type to filter.</p></div></section>
<section class="band"><div class="wrap browse">
<form class="filters" id="filters" role="search" onsubmit="return false">
<label>Filter<input id="f-q" type="search" placeholder="Words in title or summary" autocomplete="off"></label>
<label>Topic<select id="f-topic"><option value="">All topics</option>{opt_tree(DOMAINS)}</select></label>
<label>Sort<select id="f-sort"><option value="new">Newest first</option><option value="title">Title A–Z</option></select></label>
<fieldset><legend>Tags (all must match)</legend><div class="tagfs">{tagbtns}</div></fieldset>
<button type="button" class="btn ghost" id="f-clear">Clear filters</button>
</form>
<div><p class="muted" id="f-count" aria-live="polite">{len(EXPL)} explainers</p><div class="grid" id="f-list">{"".join(card(x, d) for x in EXPL)}</div>
<p class="empty" id="f-empty" hidden>Nothing matches. Try removing a tag.</p></div>
</div></section>'''
    write("browse/index.html", page(d, f'Browse · {SITE["short"]}', body, "browse/"))


def search_index():
    idx = [{
        "s": x["slug"], "t": x["title"], "d": x["summary"],
        "p": " › ".join(crumb_names(x["category"])),
        "k": x["tags"], "h": x["_headings"],
        "c": sorted(listed_paths(x)),
    } for x in EXPL]
    idx += [{"s": f"topics/{p}", "t": c["name"], "d": c["blurb"], "p": "Topic" + (" in " + " › ".join(crumb_names(c["parent"])) if c["parent"] else ""), "k": [], "h": [], "c": [], "kind": "topic"}
            for p, c in CATS.items() if live(p)]
    write("search.json", json.dumps(idx, separators=(",", ":"), ensure_ascii=False))


def not_found():
    body = '''<section class="phead"><div class="wrap"><h1>Page not found</h1><p class="lead">That explainer may have moved. Search for it, or browse everything.</p>
<p><a class="btn" href="/explainers/browse/">Browse all explainers</a></p></div></section>'''
    # 404.html is served from any depth, so use absolute links for its assets.
    text = page(0, f'Not found · {SITE["short"]}', body).replace('href="assets/', 'href="/explainers/assets/').replace('src="assets/', 'src="/explainers/assets/').replace('data-root=""', 'data-root="/explainers/"').replace('href="topics/', 'href="/explainers/topics/').replace('href="series/', 'href="/explainers/series/').replace('href="tags/', 'href="/explainers/tags/').replace('href="browse/', 'href="/explainers/browse/').replace('<a class="xh-brand" href="">', '<a class="xh-brand" href="/explainers/">')
    write("404.html", text)


def clean():
    """Remove generated output so renamed or deleted explainers leave nothing behind."""
    keep = {"src", "tools", "assets", ".git", ".github"}
    for p in ROOT.iterdir():
        if p.is_dir() and p.name not in keep and not p.name.startswith(".") and (p / "index.html").exists():
            shutil.rmtree(p)
    for name in ("topics", "tags", "series", "browse"):
        shutil.rmtree(ROOT / name, ignore_errors=True)


if __name__ == "__main__":
    clean()
    explainer_pages()
    home()
    topics()
    tags()
    series_pages()
    browse()
    search_index()
    not_found()
    print(f"built {len(EXPL)} explainers, {sum(1 for p in CATS if live(p))} topics, {len(TAGS_USED)} tags, {len(SERIES)} series")
    if WARN:
        print(f"{len(WARN)} warning(s)")
        sys.exit(1 if "--strict" in sys.argv else 0)
