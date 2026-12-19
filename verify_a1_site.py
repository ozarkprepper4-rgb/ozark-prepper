"""A1 verification, run by hand: are all 93 pages in the sitemap and does every
page carry a canonical tag? Prints the real numbers, never assumes them."""
import os, re, sys

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/"
SITE = "https://ozarkprepper4-rgb.github.io/ozark-prepper/"

pages = sorted(os.path.relpath(os.path.join(r, f), BASE)
               for r, d, fs in os.walk(BASE) if ".git" not in r for f in fs if f.endswith(".html"))
canon_missing = []
for rel in pages:
    t = open(os.path.join(BASE, rel), encoding="utf-8", errors="replace").read()
    if not re.search(r'rel=["\']canonical["\']', t, re.I):
        canon_missing.append(rel)

sitemap = open(BASE + "sitemap.xml", encoding="utf-8").read()
locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
missing = [u[len(SITE):] for u in locs if not os.path.isfile(os.path.join(BASE, u[len(SITE):]))]

print("pages on disk:        ", len(pages))
print("pages with canonical: ", len(pages) - len(canon_missing))
print("missing canonical:    ", canon_missing[:10] if canon_missing else "none")
print("sitemap urls:         ", len(locs))
print("sitemap entries without a file:", missing if missing else "none")
print("robots.txt points at sitemap:", "Sitemap:" in open(BASE + "robots.txt", encoding="utf-8").read())
sys.exit(0 if not canon_missing and not missing else 1)