"""Add the real bundle listing to the registry as the one with no page yet,
and drop the duplicate that no page uses.

Called out plainly: the site uses 14A8wP3VP2Cx9dT6iZeUU0L for the bundle and
prints it on the budget guide and the web index. The 14A5kD63Xb93gGlgXDeUU0E
entry is the one with no page. The second-listing entry stays on the page.
"""
import json

path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/payment_links.json"
p = json.load(open(path, encoding="utf-8"))
bundle = [x for x in p if x["product"].startswith("Ozark Prepper Bundle")]
print("bundle entries before:", [(x["url"], x.get("on_site")) for x in bundle])
for x in bundle:
    if x["url"] == "https://buy.stripe.com/14A5kD63Xb93gGlgXDeUU0E":
        x["product"] = "Ozark Prepper Bundle - All 5 Ebooks (no page yet)"
        x["on_site"] = False
json.dump(p, open(path, "w", encoding="utf-8"), indent=2)
print("done")