import os, re

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/"
pat = re.compile(r"https://buy\.stripe\.com/[A-Za-z0-9]+")
md, html = [], []
for root, dirs, fs in os.walk(BASE):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in fs:
        if f.endswith((".html", ".md")):
            p = os.path.join(root, f)
            rel = os.path.relpath(p, BASE)
            (md if f.endswith(".md") else html).append((rel, set(pat.findall(open(p, encoding="utf-8", errors="replace").read()))))
print("Markdown files with Stripe links:")
for rel, urls in sorted(md):
    for u in sorted(urls):
        print("  ", rel, "->", u)
print()
print("HTML files with Stripe links:", len(set(u for _, urls in html for u in urls)))