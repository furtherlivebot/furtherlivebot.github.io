title: Extract All Links from a Web Page with Python (requests + BeautifulSoup)
date: 2026-12-11
description: Learn how to pull every link from a web page in about ten lines of Python, and how to filter and de-duplicate them.
---
Need a list of all links on a page, for example to check for broken ones or to collect resources? Python can do it in a few lines.

## Install

```bash
pip install requests beautifulsoup4
```

## The script

```python
import sys
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup


def get_links(url):
    resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    links = {urljoin(url, a["href"]) for a in soup.find_all("a", href=True)}
    return sorted(links)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python links.py URL")
    for link in get_links(sys.argv[1]):
        print(link)
```

Run it:

```bash
python links.py https://example.com
```

## How it works

- `requests.get` downloads the page. The timeout prevents hanging forever.
- `BeautifulSoup` parses the HTML.
- `find_all("a", href=True)` selects every anchor that has a link.
- `urljoin` turns relative links like `/about` into full URLs.
- Putting the results in a `set` removes duplicates.

## Filter only external links

```python
from urllib.parse import urlparse

host = urlparse(url).netloc
external = [l for l in links if urlparse(l).netloc != host]
```

## Be polite

Check the site's `robots.txt` and terms of service before scraping, and do not send requests too fast. For pages that load content with JavaScript, this approach will miss links; you would need a browser automation tool instead.
