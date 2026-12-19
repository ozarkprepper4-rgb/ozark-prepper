import json

path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/payment_links.json"
p = json.load(open(path, encoding="utf-8"))
extra = [
    {"product": "Ozark Prepper Bundle - All 5 Ebooks (second listing)", "price_usd": 36.99,
     "url": "https://buy.stripe.com/14A8wP3VP2Cx9dT6iZeUU0L", "active": True},
    {"product": "Prepper Printables Pack (second listing)", "price_usd": 14.99,
     "url": "https://buy.stripe.com/3cIeVd63Xgtn75LbDjeUU0K", "active": True},
    {"product": "Prepper Planning Templates Pack (second listing)", "price_usd": 19.99,
     "url": "https://buy.stripe.com/8x2bJ163X0upcq54aReUU0H", "active": True},
    {"product": "DIY 5-Gallon Water Filter (second listing)", "price_usd": 14.99,
     "url": "https://buy.stripe.com/aFa6oHcslelf4XD8r7eUU0z", "active": True},
    {"product": "Prepper Monthly Newsletter (second listing)", "price_usd": 7.99,
     "url": "https://buy.stripe.com/fZuaEX2RLa4Z75LePveUU0B", "active": True},
]
have = {x["url"] for x in p}
for v in extra:
    if v["url"] not in have:
        p.append(v)
json.dump(p, open(path, "w", encoding="utf-8"), indent=2)
print("entries now:", len(p))