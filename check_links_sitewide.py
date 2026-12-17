import os, re

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website"
bad_total = 0
for root, dirs, files in os.walk(BASE):
    if ".git" in root:
        continue
    for f in sorted(files):
        if not f.endswith(".html"):
            continue
        path = os.path.join(root, f)
        src = open(path, encoding="utf-8", errors="replace").read()
        bad = set()
        for m in re.finditer(r'href="([^"]*\.html[^"]*)"', src):
            u = m.group(1)
            if u.startswith(("http://", "https://", "mailto:", "#", "tel:", "/")):
                continue
            u = u.split("?")[0].split("#")[0]
            if u.startswith("./"):
                u = u[2:]
            if u and not os.path.exists(os.path.join(root, u)):
                bad.add(u)
        if bad:
            bad_total += len(bad)
            print("  %-70s %s" % (os.path.relpath(path, BASE), ", ".join(sorted(bad))))
print()
print("TOTAL broken local links across whole site:", bad_total)