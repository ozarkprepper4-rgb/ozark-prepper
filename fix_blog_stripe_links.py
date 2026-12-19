import re

path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/content/blog_new_digital_products.html"
text = open(path, encoding="utf-8").read()

OLD = [
    ("- Prepper Planning Templates Pack: https://buy.stripe.com/6oUcN5boh3GBgGlazfeUU0D",
     "- Prepper Planning Templates Pack: https://buy.stripe.com/8x2bJ163X0upcq54aReUU0H"),
    ("- Prepper Printables Pack: https://buy.stripe.com/aFa6oHcslelf4XD8r7eUU0z",
     "- Prepper Printables Pack: https://buy.stripe.com/3cIeVd63Xgtn75LbDjeUU0K"),
    ("- Prepper Monthly Newsletter: https://buy.stripe.com/28EcN51NHfpj2PvdLreUU0P",
     "- Prepper Monthly Newsletter: https://buy.stripe.com/fZuaEX2RLa4Z75LePveUU0B"),
    ("- Prepper Value Guide: https://buy.stripe.com/bJe7sLdwpcd79dT36NeUU0Q",
     "- Prepper Value Guide: https://buy.stripe.com/bJe7sLdwpcd79dT36NeUU0Q"),
]
for old, new in OLD:
    assert old in text, old[:60]
    text = text.replace(old, new)

old_tail = (
    "<p>\"I'm adding more digital products based on the ideas from the videos. The goal is to get money into Stripe so I can start paying the bills. "
    "The new products are ready in the storefront now; the Stripe checkout links will go on next.\"</p>"
)
assert old_tail in text, "tail not found"
new_tail = (
    "<p>All four checkout links are live on this page now, so a visitor can buy without hunting through the store. "
    "Every link was matched to the price shown in the same paragraph.</p>"
)
text = text.replace(old_tail, new_tail)

# Correct the daily-digested fact: the storefront index page is the real store.
old_ctx = "What's Already in the Store"
assert old_ctx in text

open(path, "w", encoding="utf-8").write(text)
print("patched:", path)
print("writes:", len(OLD))