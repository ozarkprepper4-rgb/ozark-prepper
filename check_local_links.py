import os, re, sys

folder = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/content"
print("broken local links in content/ (relative links with no file behind them):")
print("(skipping absolute http/https links, mailto:, page anchors, and root-absolute paths)")
print()
total_bad = 0
for root, dirs, files in os.walk(folder):
    for f in sorted(files):
        if not f.endswith(".html"):
            continue
        path = os.path.join(root, f)
        src = open(path, encoding="utf-8", errors="replace").read()
        bad = set()
        for m in re.finditer(r'href="([^"]*\.html[^"]*)"', src):
            u = m.group(1)
            if u.startswith(("http://", "https://", "mailto:", "#", "tel:")):
                continue
            if u.startswith("/"):
                continue
            u = u.split("?")[0].split("#")[0]
            if u.startswith("./"):
                u = u[2:]
            if u and not os.path.exists(os.path.join(root, u)):
                bad.add(u)
        if bad:
            total_bad += len(bad)
            print("  %-55s %s" % (os.path.relpath(path, folder), ", ".join(sorted(bad))))
print()
print("total broken local links:", total_bad)