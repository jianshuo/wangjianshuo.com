#!/usr/bin/env python3
"""Regenerate the category timeline on index.html from the Hugo sources of
home.wangjianshuo.com (content/en, content/cn, content/cats).
Usage: python3 scripts/gen-categories.py [path-to-home.wangjianshuo.com]"""
import re, sys, os, glob, html, collections
HOME = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/code/home.wangjianshuo.com")
INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")
Y0, Y1 = 2002, 2026

def front(path):
    s = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---", s, re.S)
    return m.group(1) if m else ""

def field(fm, k):
    m = re.search(rf'^{k}:\s*"?(.*?)"?\s*$', fm, re.M)
    return m.group(1) if m else None

def collect(sec):
    titles, urls = {}, {}
    for f in glob.glob(f"{HOME}/content/cats/{sec}-*.md"):
        fm = front(f)
        slug = field(fm, "catslug")
        if slug:
            titles[slug] = field(fm, "title"); urls[slug] = field(fm, "url")
    years = collections.defaultdict(collections.Counter)
    for f in glob.glob(f"{HOME}/content/{sec}/*.md"):
        fm = front(f)
        y = int(field(fm, "date")[:4])
        m = re.search(r"^catslugs:\s*\[(.*?)\]", fm, re.M)
        for slug in re.findall(r'"([^"]+)"', m.group(1) if m else ""):
            years[slug][y] += 1
    rows = []
    for slug, c in years.items():
        if slug not in urls:
            continue
        ys = sorted(c)
        rows.append(dict(slug=slug, title=titles[slug], url=urls[slug], n=sum(c.values()),
                         first=ys[0], last=ys[-1], c=c))
    rows.sort(key=lambda r: (r["slug"] == "uncategorized", r["first"], -r["n"]))
    return rows

def collect_tags(sec):
    years = collections.defaultdict(collections.Counter)
    for f in glob.glob(f"{HOME}/content/{sec}/*.md"):
        fm = front(f)
        y = int(field(fm, "date")[:4])
        m = re.search(r"^tags:\s*\[(.*?)\]", fm, re.M)
        for t in re.findall(r'"([^"]+)"', m.group(1) if m else ""):
            years[t][y] += 1
    rows = []
    for t, c in years.items():
        ys = sorted(c)
        slug = re.sub(r"\s+", "-", t.strip().lower())
        rows.append(dict(slug=slug, title=t, url=f"/tags/{slug}/", n=sum(c.values()),
                         first=ys[0], last=ys[-1], c=c))
    rows.sort(key=lambda r: (r["first"], -r["n"]))
    return rows

def level(n):
    return 0 if n == 0 else 1 if n <= 2 else 2 if n <= 6 else 3 if n <= 15 else 4

def render(sec, rows):
    base = "https://home.wangjianshuo.com"
    out = []
    for r in rows:
        span = str(r["first"]) if r["first"] == r["last"] else f'{r["first"]}&ndash;{r["last"]}'
        cells = "".join(f'<i class="l{level(r["c"].get(y, 0))}"></i>' for y in range(Y0, Y1 + 1))
        tip = ", ".join(f"{y}: {r['c'][y]}" for y in sorted(r["c"]))
        out.append(f'<li><a href="{base}{r["url"]}">{html.escape(r["title"])}</a>'
                   f'<span class="strip" title="{tip}" aria-hidden="true">{cells}</span>'
                   f'<span class="cmeta">{r["n"]} &nbsp;{span}</span></li>')
    return "\n".join(out)

s = open(INDEX, encoding="utf-8").read()
for sec in ("en", "cn"):
    rows = collect(sec)
    s = re.sub(rf"(<!-- cats:{sec} -->).*?(<!-- /cats:{sec} -->)",
               lambda m: m.group(1) + "\n" + render(sec, rows) + "\n" + m.group(2), s, flags=re.S)
    s = re.sub(rf'(<span class="ccount" data-sec="{sec}">)\d*(</span>)', rf"\g<1>{len(rows)}\g<2>", s)
    print(sec, len(rows), "categories")
rows = collect_tags("cn")
s = re.sub(r"(<!-- tags:cn -->).*?(<!-- /tags:cn -->)",
           lambda m: m.group(1) + "\n" + render("cn", rows) + "\n" + m.group(2), s, flags=re.S)
s = re.sub(r'(<span class="ccount" data-sec="cn-tags">)\d*(</span>)', rf"\g<1>{len(rows)}\g<2>", s)
print("cn tags", len(rows))
open(INDEX, "w", encoding="utf-8").write(s)
