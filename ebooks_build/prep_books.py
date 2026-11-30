#!/usr/bin/env python3
"""Build clean customer-facing ebook copies from the vault books.
Vault originals are NOT touched. Strips internal status lines, adds honest
byline + affiliate disclosure. Output: clean .md files for PDF conversion."""
import os, re

SRC = "/home/destiny/Obsidian/Destiny/Ozark Prepper"
OUT = "/home/destiny/ozark_prepper/ebooks_build"
os.makedirs(OUT, exist_ok=True)

BYLINE = "*By Ozark Prepper — practical guides for self-reliance. Prepared and published by the Ozark Prepper team (Neil's AI assistant does the writing; the content is reviewed before it ships).*"

FOOTER = """
---

## About Ozark Prepper

Ozark Prepper publishes simple, honest guides for self-reliance: food, water,
power, and woods skills, written in plain language for beginners. Free guides
and more at our website. If a link in this book is an affiliate link, it is
labeled, and buying through it costs you the same and supports the project.

**Safety note:** these guides are for general information only. They are not
professional, medical, or legal advice. When a job involves electricity,
water systems, food safety, or the outdoors, use common sense, follow local
rules, and call a licensed professional when the job is beyond you.
"""

TITLES = {
    1: "The Simplest Backup Solar Setup for Beginners",
    2: "Starting Preps on a Tight Budget",
    3: "How to Preserve Eggs for a Year Without Refrigeration",
    4: "Arkansas Woodsman's Field Manual",
    5: "DIY 5-Gallon Water Filter",
}

for n in range(1, 6):
    with open(os.path.join(SRC, "Book_%d.md" % n), "r", encoding="utf-8") as f:
        text = f.read()
    # strip the "Book N: Restoring..." artifact line
    text = re.sub(r"^Book \d+: Restoring\.\.\.\s*\n", "", text)
    # replace internal author/status lines with the public byline
    text = re.sub(
        r"^\*Author: Ebook Author Agent \(Victoria's team\).*?$",
        BYLINE, text, flags=re.M)
    text = re.sub(r"^\*Status: COMPLETE.*?$", "", text, flags=re.M)
    # drop any existing trailing duplicate about/affiliate sections (keep book's own)
    lines = text.rstrip() + "\n"
    if n == 1:
        out = lines
    else:
        out = lines + FOOTER
    path = os.path.join(OUT, "Book_%d_clean.md" % n)
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print(path, len(out.split()), "words")
print("DONE")
