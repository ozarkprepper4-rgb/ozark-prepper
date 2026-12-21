#!/usr/bin/env python3
"""Make every page have exactly one description, kept: the longest (realest) one.

Old runs stacked several tags on the same page. Browsers read the first, so a
short one was being shown even when a full one was there. This keeps the longest
and drops the rest, and reports what it did.
"""
import re
from pathlib import Path

ROOT = Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website")
TAG = re.compile(r'<meta name="description"[^>]*>', re.I)


def main():
    changed = 0
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("ebooks_build/", "web/")):
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        tags = list(TAG.finditer(t))
        if len(tags) < 2:
            continue
        # the longest content= value is the real description; the rest are copies
        def content(m):
            mm = re.search(r'content="([^"]*)"', m.group(0), re.I)
            return mm.group(1) if mm else ""
        best = max(tags, key=lambda m: len(content(m)))
        out = []
        last = 0
        for m in tags:
            out.append(t[last: m.start()])
            if m is best:
                out.append(m.group(0))
            last = m.end()
        out.append(t[last:])
        new = "".join(out)
        if new != t:
            p.write_text(new, encoding="utf-8")
            changed += 1
            print("cleaned", rel, "- kept", len(content(best)), "chars")
    print("pages changed:", changed)


if __name__ == "__main__":
    main()