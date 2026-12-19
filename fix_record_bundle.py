"""Point the record file at the real bundle checkout, so the record does not
claim a page exists when the bundle only lives in the registry."""
import io
path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/checkout_listings_without_page.md"
t = open(path, encoding="utf-8").read()
old = "- https://buy.stripe.com/14A5kD63Xb93gGlgXDeUU0E - Ozark Prepper Bundle - All 5 Ebooks, $36.99"
assert old in t, "bundle line not found"
t = t.replace(old, "- https://buy.stripe.com/14A8wP3VP2Cx9dT6iZeUU0L - Ozark Prepper Bundle - All 5 Ebooks, $36.99\n  (this is the listing the site's budget guide and web index actually use)")
open(path, "w", encoding="utf-8").write(t)
print("ok")