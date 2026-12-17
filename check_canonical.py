import os, re

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website"
missing = []
for root, dirs, files in os.walk(BASE):
    if ".git" in root:
        continue
    for f in sorted(files):
        if not f.endswith(".html"):
            continue
        p = os.path.join(root, f)
        t = open(p, encoding="utf-8", errors="replace").read()
        if not re.search(r'rel=["\']canonical["\']', t, re.I):
            missing.append(os.path.relpath(p, BASE))

print("pages with NO canonical tag:", len(missing))
for m in missing:
    print("  ", m)

s = open(os.path.join(BASE, "sitemap.xml"), encoding="utf-8").read()
print()
print("thank-you listed in sitemap:", "thank-you" in s)
print("sitemap url count:", s.count("<url>"))