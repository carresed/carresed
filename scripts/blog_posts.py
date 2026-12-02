#!/usr/bin/env python3
"""Refresh the latest blog posts in README.md from the Embedded Notes RSS feed."""
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://blog.carrese.eu/feed.xml"
N = 3
START, END = "<!-- BLOG:START -->", "<!-- BLOG:END -->"

req = urllib.request.Request(FEED, headers={"User-Agent": "carresed-readme-bot"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
lines = []
for item in root.iter("item"):
    title = item.findtext("title", "").strip().replace("|", "-").replace("[", "(").replace("]", ")")
    link = item.findtext("link", "").strip()
    date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y-%m-%d")
    lines.append(f"- `{date}` [{title}]({link})")
    if len(lines) == N:
        break
if not lines:
    raise SystemExit("feed has no items: README left as it is")

readme = open("README.md", encoding="utf-8").read()
block = START + "\n" + "\n".join(lines) + "\n" + END
new = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: block, readme, flags=re.S)
if new != readme:
    open("README.md", "w", encoding="utf-8").write(new)
    print("README updated")
else:
    print("no change")
