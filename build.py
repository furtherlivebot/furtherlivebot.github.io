"""把 posts/*.md 生成静态站点到 docs/ 。
文章头部格式：
title: 标题
date: 2026-12-10
description: 一句话摘要
---
正文
"""
import html
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
SITE = "Further Live Bot"
BASE_URL = "https://furtherlivebot.github.io"

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<style>body{{font:17px/1.7 system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem;color:#222}}
pre{{background:#f5f5f5;padding:1rem;overflow:auto;border-radius:6px}}a{{color:#0a58ca}}header a{{font-weight:700;text-decoration:none}}</style>
</head><body><header><a href="/">{site}</a></header><main>{body}</main></body></html>"""


def parse(path):
    head, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
    meta = dict(line.split(":", 1) for line in head.strip().splitlines())
    return {k.strip(): v.strip() for k, v in meta.items()}, body


def main():
    OUT.mkdir(exist_ok=True)
    posts = []
    for p in sorted((ROOT / "posts").glob("*.md")):
        meta, body = parse(p)
        slug = p.stem
        content = f"<h1>{html.escape(meta['title'])}</h1><p><small>{meta['date']}</small></p>" + \
            markdown.markdown(body, extensions=["fenced_code"])
        (OUT / f"{slug}.html").write_text(
            PAGE.format(title=html.escape(meta["title"]), desc=html.escape(meta["description"]),
                        site=SITE, body=content), encoding="utf-8")
        posts.append((meta["date"], slug, meta))
    posts.sort(reverse=True)
    items = "".join(
        f'<li><a href="/{s}.html">{html.escape(m["title"])}</a><br><small>{d}</small></li>'
        for d, s, m in posts)
    (OUT / "index.html").write_text(
        PAGE.format(title=SITE, desc="Practical Python and AI tutorials", site=SITE,
                    body=f"<h1>Latest posts</h1><ul>{items}</ul>"), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    urls = [f"<url><loc>{BASE_URL}/</loc></url>"] + [
        f"<url><loc>{BASE_URL}/{html.escape(s)}.html</loc><lastmod>{html.escape(d)}</lastmod></url>"
        for d, s, _ in posts
    ]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
    print(f"built {len(posts)} posts")


if __name__ == "__main__":
    main()
