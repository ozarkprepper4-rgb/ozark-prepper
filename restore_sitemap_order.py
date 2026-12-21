#!/usr/bin/env python3
"""Put the sitemap back in its original order and drop the thank-you page.

Reasons:
  - thank-you.html is a transaction page, not for search; it was added to the
    sitemap by a later patch and should not be listed there.
  - the core pages (index, privacy, terms, refund, thank-you) had been moved
    around to the top by an earlier patch, which split the list apart. Restore
    the original order so the file matches what it was.
"""
import re
from pathlib import Path

SITE = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website")
p = SITE / "sitemap.xml"
base = "https://ozarkprepper4-rgb.github.io/ozark-prepper/"

# start from the committed version: that is the original order minus thank-you
import subprocess
orig = subprocess.run(["git", "show", "HEAD:sitemap.xml"], cwd=SITE,
                      capture_output=True, text=True).stdout
orig_urls = re.findall(r"<loc>(.*?)</loc>", orig)

# keep every page that still exists on disk, in the original order
keep = []
missing = []
for u in orig_urls:
    if u == base + "thank-you.html":
        continue
    if not (SITE / u[len(base):]).is_file():
        missing.append(u)
        continue
    keep.append(u)

# anything on disk that the original sitemap did not list (new pages) is added
seen = set(keep)
for f in sorted(SITE.rglob("*.html")):
    rel = f.relative_to(SITE).as_posix()
    url = base + rel
    if url in seen or rel.startswith("google") or rel == "thank-you.html":
        continue
    keep.append(url)

xml = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in keep:
    xml.append("  <url><loc>%s</loc><lastmod>2026-12-19</lastmod></url>" % u)
xml.append("</urlset>")
p.write_text("\n".join(xml) + "\n", encoding="utf-8")

print("urls written:", len(keep))
print("missing on disk (removed):", missing)