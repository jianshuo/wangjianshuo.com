#!/usr/bin/env python3
"""重新生成站点根目录的 sitemap.xml（Sitemaps 协议）。
收录所有 .html/.htm；index.* 记成目录 URL；跳过隐藏目录和 include/。
本地手动跑：python3 scripts/gen-sitemap.py；推 main 时 GitHub Action 会自动跑。"""
import os, urllib.parse

BASE = "https://wangjianshuo.com/"
SKIP_DIRS = {"include"}

urls = set()
for root, dirs, files in os.walk("."):
    dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS)
    for f in files:
        if not f.lower().endswith((".html", ".htm")):
            continue
        p = os.path.join(root, f)[2:]
        if f.lower() in ("index.html", "index.htm"):
            p = p[: -len(f)]
        urls.add(BASE + urllib.parse.quote(p))

with open("sitemap.xml", "w") as o:
    o.write('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in sorted(urls, key=lambda u: (u.count("/"), u)):
        o.write(f"  <url><loc>{u}</loc></url>\n")
    o.write("</urlset>\n")
print(f"sitemap.xml: {len(urls)} urls")
