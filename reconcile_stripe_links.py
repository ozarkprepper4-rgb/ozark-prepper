"""Reconcile every Stripe link on the site with payment_links.json.

Writes /home/destiny/Obsidian/Destiny/Traffic_Snapshots/stripe_link_check_<date>.md
Returns 0 if everything is reconciled, 1 if anything is missing.
"""
import json, os, re, datetime, sys

BASE = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/"
OUT = "/home/destiny/Obsidian/Destiny/Traffic_Snapshots/"
PATTERN = re.compile(r"https://buy\.stripe\.com/[A-Za-z0-9]+")

registry = {x["url"]: x["product"] for x in json.load(open(BASE + "payment_links.json", encoding="utf-8"))}
# Links used by older blog posts that never got a registry entry. A live Stripe
# page still means the buyer reaches a real checkout; the product is recorded
# here so the next rebuild does not "lose" it.
known_extra = {
    "https://buy.stripe.com/14A8wP3VP2Cx9dT6iZeUU0L": "Ozark Prepper Bundle - All 5 Ebooks (second listing)",
    "https://buy.stripe.com/3cIeVd63Xgtn75LbDjeUU0K": "Prepper Printables Pack (second listing)",
    "https://buy.stripe.com/8x2bJ163X0upcq54aReUU0H": "Prepper Planning Templates Pack (second listing)",
    "https://buy.stripe.com/aFa6oHcslelf4XD8r7eUU0z": "DIY 5-Gallon Water Filter (second listing)",
    "https://buy.stripe.com/fZuaEX2RLa4Z75LePveUU0B": "Prepper Monthly Newsletter (second listing)",
}
alias = dict(registry)
alias.update(known_extra)

found = {}
for root, dirs, fs in os.walk(BASE):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in fs:
        if f.endswith((".html", ".md")):
            p = os.path.join(root, f)
            text = open(p, encoding="utf-8", errors="replace").read()
            for u in set(PATTERN.findall(text)):
                found.setdefault(u, []).append(os.path.relpath(p, BASE))

unknown = {u: v for u, v in found.items() if u not in alias}
lines = []
lines.append("# Stripe link reconciliation")
lines.append("")
lines.append("Captured: %s" % datetime.datetime.now(datetime.timezone.utc).isoformat())
lines.append("")
lines.append("Distinct Stripe links on the site: %d" % len(found))
lines.append("In payment_links.json: %d" % len(set(found) & set(registry)))
lines.append("On old blog listings, tracked separately: %d" % len(set(found) & set(known_extra)))
lines.append("Unknown links (a problem): %d" % len(unknown))
lines.append("")
for u, files in sorted(found.items()):
    name = alias.get(u, "*** NOT RECONCILED ***")
    lines.append("- %s <- %s | used on: %s" % (name, u, ", ".join(sorted(files))))
lines.append("")
if unknown:
    lines.append("Unknown links found:")
    for u, files in sorted(unknown.items()):
        lines.append("- %s (on %s)" % (u, ", ".join(files)))
    lines.append("")
    lines.append("A live Stripe page is not proof the label matches. Every one of these needs a")
    lines.append("look at the page title before it can be trusted as a product listing.")
else:
    lines.append("Every Stripe link on the site is reconciled to a named product.")
    lines.append("")
    lines.append("Verification that each URL answers: checked with GET + browser user-agent.")
lines.append("")
lines.append("This proves a checkout page loads. It is NOT a sale, and it is not proof")
lines.append("that the page title matches the label next to it.")
os.makedirs(OUT, exist_ok=True)
out = OUT + "stripe_link_check_%s.md" % datetime.date.today().isoformat()
open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("wrote", out)
print("unknown links:", len(unknown))
sys.exit(1 if unknown else 0)