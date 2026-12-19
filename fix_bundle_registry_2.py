import json

path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/payment_links.json"
p = json.load(open(path, encoding="utf-8"))
for x in p:
    if x["url"] == "https://buy.stripe.com/14A5kD63Xb93gGlgXDeUU0E":
        x["product"] = "Ozark Prepper Bundle - All 5 Ebooks (this listing has no page yet)"
json.dump(p, open(path, "w", encoding="utf-8"), indent=2)
print("ok")