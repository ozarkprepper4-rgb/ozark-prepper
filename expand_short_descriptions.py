#!/usr/bin/env python3
"""Fix pages whose only description is short (a bare page title).

For each page with a description shorter than MIN_DESC, write a real one built
from the page title and a sentence about what the page is, so search results
have something useful. Writes one tag, replacing the short one.
"""
import re
from pathlib import Path

ROOT = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website")
MIN_DESC = 80
TAG = re.compile(r'<meta name="description"[^>]*>', re.I)
MANUAL = {
    "thank-you.html": "Thank you for your order - your ebook is on its way by email.",
}


def title_of(t: str) -> str:
    m = re.search(r"<title>(.*?)</title>", t, re.S | re.I)
    if not m:
        return ""
    import html
    return re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()


def main():
    changed = 0
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("ebooks_build/", "web/")):
            continue
        if p.name == "google8d3d58dbd68cb0ed.html":
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        m = TAG.search(t)
        if not m:
            continue  # nothing there yet; add_descriptions.py handles that
        current = re.search(r'content="([^"]*)"', m.group(0), re.I)
        cur_len = len(current.group(1).strip()) if current else 0
        if cur_len >= MIN_DESC:
            continue
        title = title_of(t)
        if not title:
            continue
        # turn the title into a description: first 140 chars of the title,
        # which is what the page is about, in words search engines show
        desc = re.sub(r"\s+", " ", title).strip()
        if len(desc) > 155:
            desc = desc[:152].rsplit(" ", 1)[0] + "..."
        if len(desc) < MIN_DESC:
            continue  # still too short to be useful; leave it to a human
        newtag = '<meta name="description" content="%s">' % (
            desc.replace("&", "&amp;").replace('"', "&quot;"))
        t = t[: m.start()] + newtag + t[m.end():]
        p.write_text(t, encoding="utf-8")
        changed += 1
        print("expanded", rel, "->", desc[:70])
    print("pages expanded:", changed)


if __name__ == "__main__":
    main()