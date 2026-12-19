"""Fix the same mislabeled links in the Markdown copy of the blog.

The .md is the source the HTML was built from. Same wrong IDs, same wrong
"links will come next" line. Fixed with the same replacements as the HTML.
"""
import re

path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/content/blog_new_digital_products.md"
text = open(path, encoding="utf-8").read()

pairs = [
    ("6oUcN5boh3GBgGlazfeUU0D", "8x2bJ163X0upcq54aReUU0H"),
    ("aFa6oHcslelf4XD8r7eUU0z", "3cIeVd63Xgtn75LbDjeUU0K"),
    ("28EcN51NHfpj2PvdLreUU0P", "fZuaEX2RLa4Z75LePveUU0B"),
]
for old, new in pairs:
    assert old in text, old
    text = text.replace(old, new)

# The "links will come next" line is the same claim as in the HTML.
text = text.replace(
    "the Stripe checkout links will go on next",
    "the Stripe checkout links are on this page now, each next to its own price",
)

open(path, "w", encoding="utf-8").write(text)
print("patched:", path)