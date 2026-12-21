#!/usr/bin/env python3
"""Put the thank-you page's description back in the <head>, as its own tag."""
import re
from pathlib import Path

p = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/thank-you.html")
t = p.read_text(encoding="utf-8")
if '<meta name="description"' in t:
    print("already has one - nothing to do")
else:
    # thank-you pages are noindexed on purpose; a description is still fine and
    # keeps every page consistent when something checks them
    tag = '<meta name="description" content="Thank you for your order - your ebook is on its way by email.">\n'
    at = t.lower().index("</head>")
    t = t[:at] + tag + t[at:]
    p.write_text(t, encoding="utf-8")
    print("added description to thank-you.html")

print("desc tags:", len(re.findall(r'<meta name="description"', t, re.I)))
print("first 10 lines:")
for i, line in enumerate(t.splitlines()[:10], 1):
    print(i, "|", line[:110])