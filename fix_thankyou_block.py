#!/usr/bin/env python3
"""Fix the thank-you page: remove the meta tag that landed inside the <style> block."""
from pathlib import Path

p = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/thank-you.html")
t = p.read_text(encoding="utf-8")
bad = '<meta name="description" content="Thank You — Your Ozark Prepper Ebooks">a; --card:#fff; --line:#ddd; }'
good = 'a; --card:#fff; --line:#ddd; }'
if bad in t:
    t = t.replace(bad, good)
    p.write_text(t, encoding="utf-8")
    print("fixed thank-you.html")
else:
    print("pattern not found - checking")

import re
print("style block opens:", t.count("<style>"), "closes:", t.count("</style>"))
print("description tags:", len(re.findall(r'<meta name="description"', t, re.I)))
print("noindex present:", 'noindex' in t.lower())
print("first 12 lines:")
for i, line in enumerate(t.splitlines()[:12], 1):
    print(i, "|", line[:100])