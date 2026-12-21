#!/usr/bin/env python3
"""Remove leftover duplicate/short meta description tags so each page has one real one.

For the thank-you page the first tag is the real short one (it is noindexed and
not for search), so it is left alone there.
"""
import re
from pathlib import Path

ROOT = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website")
FILES = ["privacy.html", "terms.html", "refund.html", "thank-you.html"]

for f in FILES:
    p = ROOT / f
    t = p.read_text(encoding="utf-8")
    tags = list(re.finditer(r'<meta name="description"[^>]*>', t, re.I))
    keep_first = f != "thank-you.html"
    # On thank-you.html keep the first tag and drop later duplicates only.
    for m in tags[1 if keep_first else 0:]:
        t = t[: m.start()] + t[m.end():]
    # repair any doubled newlines left behind
    t = re.sub(r"\n{3,}", "\n\n", t)
    p.write_text(t, encoding="utf-8")
    n = len(re.findall(r'<meta name="description"', t, re.I))
    print(f"{f}: description tags now {n}")