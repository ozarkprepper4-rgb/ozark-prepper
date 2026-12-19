import io
path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/content/blog_new_digital_products.md"
t = open(path, encoding="utf-8").read()
old = "The new products are ready in the storefront now; the Stripe checkout links are on this page now, each next to its own price."
assert old in t, "old line not found"
t = t.replace(old, "The new products are ready to buy. Each checkout link sits next to its own price below.")
open(path, "w", encoding="utf-8").write(t)
print("ok")