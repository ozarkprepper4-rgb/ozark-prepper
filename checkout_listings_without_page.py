import json

# Two Stripe listings are real working checkouts with no page on the site yet.
# This is a handoff note for whoever builds that page. It is not a task anyone
# has been sent, and nothing was bought or changed.
path = "/home/destiny/Obsidian/Destiny/Ozark_Prepper_Website/checkout_listings_without_page.md"
open(path, "w", encoding="utf-8").write(
    "# Stripe listings with no page on the site\n"
    "\n"
    "Captured: 2026-12-18 (plain record, not a task)\n"
    "\n"
    "These checkouts exist and load, but no page on the site links to them:\n"
    "\n"
    "- https://buy.stripe.com/14A5kD63Xb93gGlgXDeUU0E - Ozark Prepper Bundle - All 5 Ebooks, $36.99\n"
    "- https://buy.stripe.com/28EcN51NHfpj2PvdLreUU0P - Prepper Monthly Newsletter, $7.99/month\n"
    "\n"
    "What is missing:\n"
    "\n"
    "1. A product page for the bundle that shows its five ebooks, the price, and\n"
    "   a button to this checkout.\n"
    "2. A page for the newsletter that explains the monthly content, the price,\n"
    "   and how to cancel. Note that the free sign-up page already exists\n"
    "   (content/newsletter.html), and it is a different thing from a paid\n"
    "   subscription. Do not put the paid button on the free sign-up page.\n"
    "\n"
    "To build those, someone has to write the pages and link them. No one has\n"
    "been sent that task, and nothing here spends money.\n"
)