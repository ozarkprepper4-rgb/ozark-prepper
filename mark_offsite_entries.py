import json

path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/payment_links.json"
p = json.load(open(path, encoding="utf-8"))
have = {x["url"] for x in p}
# The bundle and the newsletter's original listing have no page on the site
# right now. They are real, working checkouts kept in the registry so a link
# added later is not "unknown". They stay marked this way so nobody thinks
# every entry is printed on a page.
for u, prod in (("https://buy.stripe.com/14A5kD63Xb93gGlgXDeUU0E", "Ozark Prepper Bundle - All 5 Ebooks"),
                ("https://buy.stripe.com/28EcN51NHfpj2PvdLreUU0P", "Prepper Monthly Newsletter")):
    for x in p:
        if x["url"] == u:
            x["on_site"] = False
for x in p:
    x.setdefault("on_site", True)
json.dump(p, open(path, "w", encoding="utf-8"), indent=2)
print("entries:", len(p), "| marked off-site:", [x["product"] for x in p if x.get("on_site") is False])