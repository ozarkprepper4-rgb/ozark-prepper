import os, re

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/"
PAT = re.compile(r"https://buy\.stripe\.com/[A-Za-z0-9]+")
reg = {x["url"]: x["product"] for x in __import__("json").load(open(BASE + "payment_links.json", encoding="utf-8"))}

rows = []
for root, dirs, fs in os.walk(BASE):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in fs:
        if f.endswith((".html", ".md")):
            p = os.path.join(root, f)
            t = open(p, encoding="utf-8", errors="replace").read()
            for u in set(PAT.findall(t)):
                rows.append((os.path.relpath(p, BASE), u, reg.get(u, "*** NOT IN REGISTRY ***")))

print("Links and the page they sit on:")
for rel, u, name in sorted(rows):
    print("  %-45s | %-45s | %s" % (rel, u, name))