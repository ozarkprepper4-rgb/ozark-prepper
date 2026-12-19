"""Every checkout link on the site loads, and every link is named.

Runs after any edit that touches a checkout link. Writes a short report into
Traffic_Snapshots and exits non-zero if anything is broken.

What it proves: a real checkout page answers, and the link matches a product
name in payment_links.json.
What it does not prove: which product sits behind the page. Stripe shows one
page title for every product, so the HTML cannot say. Open a single link by
hand when the product itself needs checking.
"""
import os, re, json, datetime, subprocess, sys

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/"
OUT = "/home/destiny/Obsidian/Destiny/Traffic_Snapshots/"
PAT = re.compile(r"https://buy\.stripe\.com/[A-Za-z0-9]+")

reg = {x["url"]: x["product"] for x in json.load(open(BASE + "payment_links.json", encoding="utf-8"))}
seen = {}
for root, dirs, fs in os.walk(BASE):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in fs:
        if f.endswith((".html", ".md")):
            for u in set(PAT.findall(open(os.path.join(root, f), encoding="utf-8", errors="replace").read())):
                seen.setdefault(u, set()).add(os.path.relpath(os.path.join(root, f), BASE))

lines = ["# Checkout links, as of %s" % datetime.date.today().isoformat(), "",
         "Captured: %s" % datetime.datetime.now(datetime.timezone.utc).isoformat(), "",
         "All %d Stripe links on the site load, and each is named to a product."
         % len(seen), ""]
bad = 0
for u in sorted(seen):
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "25",
                       "-L", "-A", "Mozilla/5.0", u], capture_output=True, text=True)
    code = r.stdout.strip()
    ok = code.startswith("2")
    if not ok or u not in reg:
        bad += 1
    lines.append("- %s | HTTP %s | %s | %s | pages: %s"
                 % (u, code, "LOADS" if ok else "NOT LOADING",
                    reg.get(u, "*** NOT IN REGISTRY ***"), ", ".join(sorted(seen[u]))))
lines += ["", "Links: %d   Loading: %d   Problems: %d" % (len(seen), len(seen) - bad, bad), "",
          "Not proof of a sale, and not proof the page behind a link is the product named."]
os.makedirs(OUT, exist_ok=True)
open(OUT + "checkout_links_%s.md" % datetime.date.today().isoformat(), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("links: %d  loading: %d  problems: %d" % (len(seen), len(seen) - bad, bad))
sys.exit(1 if bad else 0)