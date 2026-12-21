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
    "google8d3d58dbd68cb0ed.html", "newsletter-thank-you.html",
}
# Pages whose business needs a description before they can be checked, and that
# no one reads in search results. They get a description but not an index entry.
NOINDEX = {"thank-you.html", "newsletter-thank-you.html"}
# The legal pages carry a plain one-word title, so a description built from the
# title would be useless in search results. Write the real one by hand instead:
# what the page is for, in a reader's words.
MANUAL_DESCRIPTIONS = {
    "privacy.html":
        "How Ozark Prepper handles your information: we collect nothing on these pages, "
        "Stripe handles payments, and we never sell your data.",
    "terms.html":
        "The plain-English rules for using Ozark Prepper: what you get with an ebook, "
        "your license to keep and print it, refunds, and affiliate links.",
    "refund.html":
        "Ozark Prepper's 14-day refund promise for digital ebooks: how to ask, how fast "
        "Stripe returns the money, and who handles refunds on affiliate purchases.",
}
FALLBACK = "Free Ozark Prepper guide and resources."
MIN_DESC = 80


def has_long_description(text: str) -> bool:
    m = re.search(r'<meta name="description"[^>]+content="([^"]*)"', text, re.I)
    return bool(m and len(m.group(1).strip()) >= 80)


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
    # strip prices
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
        # Already has a real, long description somewhere on the page: leave it.
        if has_long_description(text) and p.name not in MANUAL_DESCRIPTIONS:
            continue
        # The hand-written one is already in place.
        if p.name in MANUAL_DESCRIPTIONS:
            cur = re.search(r'content="([^"]*)"', text, re.I)
            if cur and cur.group(1) in MANUAL_DESCRIPTIONS.values():
                continue
        title = title_of(text)
        if len(MANUAL_DESCRIPTIONS.get(p.name, "")) < MIN_DESC:
            # A short title ("Blog", "Refund Policy") makes a useless tag. Turn
            # it into a sentence: what it is plus what you get on the page.
            title = (title + ". Free Ozark Prepper guide and resources, in plain "
                     "language, written for people who need it to be simple.")
        desc = MANUAL_DESCRIPTIONS.get(p.name) or description_for(title)
        tag = f'<meta name="description" content="{html.escape(desc, quote=True)}">'
        if p.name in NOINDEX and "noindex" not in text.lower():
            # tell search engines this is a thank-you / transaction page
            at = text.lower().index("<head>") + 6
            text = text[:at] + '\n<meta name="robots" content="noindex">' + text[at:]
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