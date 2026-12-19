import os, re, json

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/"
reg = {x["url"]: x["product"] for x in json.load(open(BASE + "payment_links.json", encoding="utf-8"))}
pat = re.compile(r"https://buy\.stripe\.com/[A-Za-z0-9]+")
seen = set()
for root, dirs, fs in os.walk(BASE):
    dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
    for f in fs:
        if f.endswith((".html", ".md")):
            seen.update(pat.findall(open(os.path.join(root, f), encoding="utf-8", errors="replace").read()))
print("distinct links on site:", len(seen))
print("registry entries:      ", len(reg))
print("on site but not registry:", sorted(seen - set(reg)) or "none")
print("in registry but not on site:", sorted(set(reg) - seen) or "none")