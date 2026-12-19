#!/usr/bin/env python3
"""
add_descriptions.py - add a <meta name="description"> to pages missing one.

For each real content page without a description, derives a safe one from the
page title (no invented claims, no invented numbers). Skips:
  - verification file (must stay as-is for Search Console)
  - thank-you / form pages (not for indexing)
  - ebooks_build/, web/, content/websites/ (build artifacts / copies)

Dry run by default; pass --write to apply.
"""
import re
import sys
import pathlib
import html

ROOT = pathlib.Path("/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website")
SKIP_PREFIXES = ("ebooks_build/", "web/", "content/websites/")
SKIP_NAMES = {
    "google8d3d58dbd68cb0ed.html", "thank-you.html", "newsletter-thank-you.html",
    "privacy.html", "terms.html", "refund.html",
}
FALLBACK = "Free Ozark Prepper guide and resources."


def title_of(text: str) -> str:
    m = re.search(r"<title>(.*?)</title>", text, re.S | re.I)
    if not m:
        return ""
    t = re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()
    # drop the site suffix if present
    t = re.sub(r"\s*[-\u2014|]\s*Ozark Prepper\s*$", "", t, flags=re.I)
    return t.strip()


def description_for(title: str) -> str:
    if not title:
        return FALLBACK
    # strip prices and " - Ozark Prepper Store" style suffixes so descriptions
    # do not quote prices that may change, and do not mislabel a page
    t = re.sub(r"\s*[-\u2014|]\s*\$\d+(?:\.\d{2})?\s*$", "", title)
    t = re.sub(r"\s*-\s*Ozark Prepper Store$", "", t, flags=re.I)
    t = re.sub(r"\s*\|\s*Ozark Prepper\s*$", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t).strip()
    if not t:
        return FALLBACK
    base = t if len(t) <= 150 else t[:147].rsplit(" ", 1)[0] + "..."
    return base[:155]


def main(write: bool) -> int:
    changed = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(SKIP_PREFIXES) or p.name in SKIP_NAMES:
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if re.search(r'<meta name="description"[^>]+content="[^"]+"', text, re.I):
            continue
        title = title_of(text)
        desc = description_for(title)
        tag = f'<meta name="description" content="{html.escape(desc, quote=True)}">'
        # insert after the <title>...</title> if present, else after <meta name="viewport">
        m = re.search(r"</title>", text, re.I)
        if m:
            text = text[: m.end()] + "\n" + tag + text[m.end():]
        else:
            m2 = re.search(r"<meta name=\"viewport\"[^>]*>", text, re.I)
            if m2:
                text = text[: m2.end()] + "\n" + tag + text[m2.end():]
            else:
                m3 = re.search(r"<head>", text, re.I)
                if m3:
                    text = text[: m3.end()] + "\n" + tag + text[m3.end():]
                else:
                    print("SKIP (no head):", rel)
                    continue
        changed.append((rel, desc))
        if write:
            p.write_text(text, encoding="utf-8")
    print(("WROTE" if write else "WOULD WRITE") + f": {len(changed)} pages")
    for rel, desc in changed:
        print(f"  {rel}  ->  {desc[:80]}")
    return 0


if __name__ == "__main__":
    sys.exit(main("--write" in sys.argv))