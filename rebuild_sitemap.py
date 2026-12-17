import os, datetime

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website"
SITE = "https://ozarkprepper4-rgb.github.io/ozark-prepper/"
ROOT_PAGES = ["index.html", "privacy.html", "terms.html", "refund.html",
              "thank-you.html", "burn-ban-status.html", "Emergency_Meeting_Spot.html"]

pages = list(ROOT_PAGES)
for root, dirs, files in os.walk(BASE):
    if ".git" in root:
        continue
    for f in files:
        if f.endswith(".html"):
            rel = os.path.relpath(os.path.join(root, f), BASE)
            if rel not in pages:
                pages.append(rel)
pages.sort()

entries = []
for rel in pages:
    mt = datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(BASE, rel)),
                                        datetime.timezone.utc).date().isoformat()
    entries.append("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>" % (SITE, rel, mt))

with open(os.path.join(BASE, "sitemap.xml"), "w", encoding="utf-8") as fh:
    fh.write('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
             + "\n".join(entries) + "\n</urlset>\n")

missing = []
for u in (e.split("<loc>")[1].split("</loc>")[0][len(SITE):] for e in entries):
    if not os.path.isfile(os.path.join(BASE, u)):
        missing.append(u)

print("pages in sitemap:", len(entries))
print("missing files on disk:", missing)
print("robots.txt still points at sitemap:",
      "Sitemap:" in open(os.path.join(BASE, "robots.txt"), encoding="utf-8").read())