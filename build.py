"""把 posts/*.md 生成静态站点到 docs/ 。
文章头部格式：
title: 标题
date: 2026-12-10
description: 一句话摘要
---
正文
"""
import html
from email.utils import formatdate
from datetime import datetime, timezone
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
SITE = "Further Live Bot"
BASE_URL = "https://furtherlivebot.github.io"

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="application/rss+xml" title="{site}" href="/feed.xml">
<style>body{{font:17px/1.7 system-ui,sans-serif;max-width:740px;margin:2rem auto;padding:0 1rem;color:#222}}
header{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #eee;padding-bottom:.75rem;margin-bottom:1.5rem}}
header a{{font-weight:700;text-decoration:none}}nav a{{margin-left:1rem;font-weight:400;font-size:.95rem}}
pre{{background:#f5f5f5;padding:1rem;overflow:auto;border-radius:6px}}code{{font-size:.92em}}
a{{color:#0a58ca}}ul.posts{{list-style:none;padding:0}}ul.posts li{{margin-bottom:1.25rem}}
footer{{margin-top:3rem;padding-top:1rem;border-top:1px solid #eee;font-size:.9rem;color:#666}}</style>
</head><body>
<header><a href="/">{site}</a><nav><a href="/">Posts</a><a href="/about.html">About</a><a href="/feed.xml">RSS</a></nav></header>
<main>{body}</main>
<footer><a href="/">{site}</a> · <a href="/about.html">About</a> · <a href="/privacy.html">Privacy</a> · <a href="/feed.xml">RSS</a></footer>
</body></html>"""


def parse(path):
    head, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
    meta = dict(line.split(":", 1) for line in head.strip().splitlines())
    return {k.strip(): v.strip() for k, v in meta.items()}, body


def render_page(filename, title, desc, body):
    url = f"{BASE_URL}/" if filename == "index.html" else f"{BASE_URL}/{filename}"
    (OUT / filename).write_text(
        PAGE.format(title=html.escape(title), desc=html.escape(desc),
                    canonical=html.escape(url), site=SITE, body=body),
        encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    posts = []
    for p in sorted((ROOT / "posts").glob("*.md")):
        meta, body = parse(p)
        slug = p.stem
        content = f"<h1>{html.escape(meta['title'])}</h1><p><small>{html.escape(meta['date'])}</small></p>" + \
            markdown.markdown(body, extensions=["fenced_code"])
        render_page(f"{slug}.html", meta["title"], meta["description"], content)
        posts.append((meta["date"], slug, meta))
    posts.sort(reverse=True)

    items = "".join(
        f'<li><a href="/{s}.html"><strong>{html.escape(m["title"])}</strong></a>'
        f'<br><small>{html.escape(d)}</small><br>{html.escape(m["description"])}</li>'
        for d, s, m in posts)
    render_page("index.html", SITE, "Practical Python, automation, and data-wrangling tutorials.",
                f"<h1>Latest posts</h1><ul class=\"posts\">{items}</ul>")

    render_page("about.html", f"About — {SITE}", "About Further Live Bot tutorials and scripts.",
                "<h1>About</h1><p><strong>Further Live Bot</strong> publishes short, copy-paste Python and automation guides focused on everyday file, spreadsheet, and data tasks.</p>"
                "<p>Every script is kept minimal so you can read, verify, and adapt it without heavy frameworks. Source repository: <a href=\"https://github.com/furtherlivebot/furtherlivebot.github.io\">GitHub</a>.</p>")

    render_page("privacy.html", f"Privacy Policy — {SITE}", "Privacy policy for Further Live Bot.",
                "<h1>Privacy Policy</h1><p>This static website is hosted on GitHub Pages and does not run user accounts, tracking scripts, or analytics cookies by default.</p>"
                "<p>GitHub Pages may record standard server access logs (such as IP address and user agent) for security and reliability. If third-party advertising services are added in the future, this page will be updated before activation.</p>")

    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")

    urls = [
        f"<url><loc>{BASE_URL}/</loc></url>",
        f"<url><loc>{BASE_URL}/about.html</loc></url>",
        f"<url><loc>{BASE_URL}/privacy.html</loc></url>",
    ] + [
        f"<url><loc>{BASE_URL}/{html.escape(s)}.html</loc><lastmod>{html.escape(d)}</lastmod></url>"
        for d, s, _ in posts
    ]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")

    rss_items = []
    for d, s, m in posts:
        dt = datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        link = f"{BASE_URL}/{html.escape(s)}.html"
        rss_items.append(
            f"<item><title>{html.escape(m['title'])}</title><link>{link}</link>"
            f"<guid>{link}</guid><pubDate>{formatdate(dt.timestamp(), usegmt=True)}</pubDate>"
            f"<description>{html.escape(m['description'])}</description></item>")
    (OUT / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel>'
        f"<title>{SITE}</title><link>{BASE_URL}/</link>"
        "<description>Practical Python, automation, and data-wrangling tutorials.</description>"
        + "\n".join(rss_items) + "</channel></rss>\n", encoding="utf-8")

    print(f"built {len(posts)} posts")


if __name__ == "__main__":
    main()
