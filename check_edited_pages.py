#!/usr/bin/env python3
"""Quick structural check on the pages edited today."""
import re
from pathlib import Path

ROOT = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website")
FILES = ["privacy.html", "terms.html", "refund.html", "thank-you.html", "index.html",
         "google8d3d58dbd68cb0ed.html"]

for f in FILES:
    t = (ROOT / f).read_text(encoding="utf-8")
    print(
        f,
        "| style:", t.count("<style>"), "/", t.count("</style>"),
        "| desc:", len(re.findall(r'<meta name="description"', t, re.I)),
        "| canon:", len(re.findall(r"rel=['\"]canonical", t, re.I)),
        "| noindex:", "noindex" in t.lower(),
    )