"""把 sitemap.xml 里的全部网址通过 IndexNow 通知搜索引擎（Bing/Yandex 等）。
用法：python indexnow.py          （先确认密钥文件已在线上可访问）
"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build import BASE_URL, INDEXNOW_KEY, OUT  # noqa: E402

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def main():
    urls = [e.text for e in ET.parse(OUT / "sitemap.xml").getroot().findall("s:url/s:loc", NS)]
    # 先确认密钥文件在线上可访问，否则提交会被拒绝
    key_url = f"{BASE_URL}/{INDEXNOW_KEY}.txt"
    with urllib.request.urlopen(key_url, timeout=15) as r:
        if r.read().decode().strip() != INDEXNOW_KEY:
            sys.exit("线上密钥文件内容不匹配，先不提交")
    body = json.dumps({
        "host": BASE_URL.split("//")[1], "key": INDEXNOW_KEY,
        "keyLocation": key_url, "urlList": urls,
    }).encode()
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow", data=body,
        headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"提交 {len(urls)} 个网址，HTTP {r.status}")
    except urllib.error.HTTPError as e:
        print(f"提交失败 HTTP {e.code}: {e.read().decode(errors='replace')[:200]}")
        sys.exit(1)


if __name__ == "__main__":
    main()
