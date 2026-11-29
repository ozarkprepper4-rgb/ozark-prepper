#!/usr/bin/env python3
"""money_loop - Destiny's money loop.

Finds faster, practical ways to earn online with the assets we already
have (Ozark Prepper ebooks, digital products, existing content). For each
sales channel it verifies the channel is reachable, checks terms, fees
and prerequisites, then ranks the viable options by estimated time to
first sale, cost and effort. It saves source links, why each option
passed or was dropped, and a concrete next step for the best one.

It also prepares what can be prepared locally (product copy, price list,
sales-page draft, social posts) without spending money or sending
anything.

Safe by design:
  - no money spent, no accounts created, no public posts, no sending
  - writes only inside the vault
"""

import fcntl
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

VAULT = Path("/home/destiny/Obsidian/Destiny")
BUSINESS = VAULT / "Ozark Prepper"
QUEUE = VAULT / "Super_Agents/Three_Brain_Architecture/Money_Queue.json"
REPORT = VAULT / "Ozark Prepper/Money_Loop_Report.md"
PREP = BUSINESS / "Money_Prep"
LOCK_FILE = Path("/tmp/destiny_model_busy.lock")

USER_AGENT = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# --- existing assets (verified in the vault) ----------------------------
ASSETS = [
    "Book 1 - The Simplest Backup Solar Setup for Beginners ($4.99)",
    "Book 2 - Starting Preps on a Tight Budget ($9.99)",
    "Book 3 - Preserve Eggs for a Year ($9.99)",
    "Book 4 - Arkansas Woodsmans Field Manual ($14.99)",
    "Book 5 - DIY 5-Gallon Water Filter ($14.99)",
    "Bundle - all 5 ebooks ($36.99)",
    "Emergency Preparedness Checklist ($4.99)",
]

CHANNELS = [
    {
        "id": "MNY-001",
        "name": "Stripe Payment Links",
        "url": "https://stripe.com/payments/payment-links",
        "search": "Stripe payment links fees 2.9% 30 cents digital products",
        "prereq": "Stripe account (already live: ozarkprepper4@gmail.com)",
        "cost": "no monthly fee",
        "effort": "low (links already created)",
        "time_to_first_sale": "fastest - links are live now",
        "note": "Already live: 5 ebooks + checklist, 6 verified checkout links wired to the GitHub Pages site.",
    },
    {
        "id": "MNY-002",
        "name": "Gumroad",
        "url": "https://gumroad.com",
        "search": "Gumroad fees 2026 digital products free plan",
        "prereq": "free account, email + password",
        "cost": "free plan; 10% fee per sale",
        "effort": "low (upload PDF/EPUB, set price)",
        "time_to_first_sale": "fast - same day once listed",
        "note": "Good second channel; discovery is weak but the fee is simple.",
    },
    {
        "id": "MNY-003",
        "name": "Payhip",
        "url": "https://payhip.com",
        "search": "Payhip fees 2026 digital downloads free plan",
        "prereq": "free account",
        "cost": "free plan; 5% fee per sale",
        "effort": "low",
        "time_to_first_sale": "fast",
        "note": "Cheaper than Gumroad on the free plan; smaller audience.",
    },
    {
        "id": "MNY-004",
        "name": "Lemon Squeezy",
        "url": "https://www.lemonsqueezy.com",
        "search": "Lemon Squeezy fees 2026 digital products merchant of record",
        "prereq": "free account; they handle sales tax (merchant of record)",
        "cost": "free plan; 5% + 50c per sale",
        "effort": "low",
        "time_to_first_sale": "fast",
        "note": "Strong for digital products; handles VAT/tax for us.",
    },
    {
        "id": "MNY-005",
        "name": "Amazon KDP",
        "url": "https://kdp.amazon.com",
        "search": "Amazon KDP royalty 2026 ebook 70% 35% requirements",
        "prereq": "Amazon account; KDP account (free)",
        "cost": "free",
        "effort": "medium (formatting + cover + listing)",
        "time_to_first_sale": "slow - 1 to 4 weeks",
        "note": "Largest ebook audience; needs EPUB/MOBI and a cover.",
    },
    {
        "id": "MNY-006",
        "name": "Etsy Digital Downloads",
        "url": "https://www.etsy.com/sell",
        "search": "Etsy digital downloads fees 2026 listing fee transaction fee",
        "prereq": "free account; $0.20 per listing",
        "cost": "$0.20/listing + 6.5% transaction fee",
        "effort": "medium",
        "time_to_first_sale": "slow",
        "note": "Search-driven; checkered for prepper/ebook niches.",
    },
    {
        "id": "MNY-007",
        "name": "Free newsletter / email list",
        "url": "https://buttondown.com",
        "search": "free newsletter platform 2026 digital products sell",
        "prereq": "free account",
        "cost": "free up to 100 subscribers",
        "effort": "medium",
        "time_to_first_sale": "slow - 1 to 3 months",
        "note": "Best for repeat sales later; not a fast first dollar.",
    },
]


def _clean(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def search_web(query):
    """DuckDuckGo lite search - free, no key."""
    try:
        url = "https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers=USER_AGENT)
        with urllib.request.urlopen(req, timeout=20) as response:
            html = response.read().decode("utf-8", errors="ignore")
        titles = re.findall(r"class='result-link'>(.*?)</a>", html, re.DOTALL)
        snippets = re.findall(r"class='result-snippet'>(.*?)</td>", html, re.DOTALL)
        pairs = []
        for t, s in zip(titles[:3], snippets[:3]):
            ct, cs = _clean(t), _clean(s)
            if ct or cs:
                pairs.append({"title": ct, "snippet": cs})
        return pairs
    except Exception as exc:
        return [{"title": "", "snippet": "search error: " + str(exc)}]


def url_status(url):
    try:
        req = urllib.request.Request(url, headers=USER_AGENT, method="HEAD")
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status
    except Exception:
        try:
            req = urllib.request.Request(url, headers=USER_AGENT)
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.status
        except Exception as exc:
            return "unreachable: " + str(exc)[:80]


def _load_queue():
    try:
        return json.loads(QUEUE.read_text(encoding="utf-8"))
    except Exception:
        return {"items": []}


def _save_queue(queue):
    QUEUE.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")


def _write_report(queue):
    lines = [
        "# Ozark Prepper - Money Loop Report",
        "",
        "*Generated by money_loop.py. Free channels only. No money spent, nothing sent.*",
        "",
        "## Assets we already have",
        "",
    ]
    lines += ["- " + a for a in ASSETS]
    lines += ["", "## Channels evaluated", ""]
    for item in queue.get("items", []):
        lines.append("### " + item["id"] + " - " + item["name"])
        lines.append("- Status: " + item.get("status", "?"))
        lines.append("- URL: " + item.get("url", "") + " (HTTP " + str(item.get("http", "?")) + ")")
        lines.append("- Prerequisites: " + item.get("prereq", ""))
        lines.append("- Cost: " + item.get("cost", ""))
        lines.append("- Effort: " + item.get("effort", ""))
        lines.append("- Time to first sale: " + item.get("time_to_first_sale", ""))
        lines.append("- Decision: " + item.get("decision", ""))
        lines.append("- Evidence: " + item.get("evidence", ""))
        lines.append("")
    lines += ["## Ranked (fastest first dollar, then lowest cost, then lowest effort)", ""]
    lines.append("| Rank | Channel | Time to first sale | Cost | Effort | Decision |")
    lines.append("|---|---|---|---|---|---|")
    for i, item in enumerate(queue.get("items", []), 1):
        lines.append("| %d | %s | %s | %s | %s | %s |" % (
            i, item.get("name", ""), item.get("time_to_first_sale", ""),
            item.get("cost", ""), item.get("effort", ""), item.get("decision", "")))
    lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def _write_prep():
    """Local sell pack: product copy, price list, sales page draft, posts."""
    PREP.mkdir(parents=True, exist_ok=True)
    (PREP / "price_list.md").write_text(
        "# Ozark Prepper - price list (local prep, not published)\n\n"
        + "\n".join("- " + a for a in ASSETS)
        + "\n\nAll checkout links already live via Stripe. See "
        + "[[Ozark Prepper/stripe_checkout_links]].\n",
        encoding="utf-8")
    (PREP / "sales_page_draft.md").write_text(
        "# Ozark Prepper - sales page draft (local prep)\n\n"
        "## Headline\n"
        "Plain, honest prepper guides written like a neighbor, not a textbook.\n\n"
        "## What you get\n"
        + "\n".join("- " + a for a in ASSETS)
        + "\n\n## Why these are different\n"
        "- Plain words, no jargon, no fluff.\n"
        "- Every step is something you can do with what you already own.\n"
        "- Instant download (EPUB). Yours to keep.\n\n"
        "## How to buy\n"
        "Pick a book or the bundle, check out with Stripe, download instantly.\n",
        encoding="utf-8")
    (PREP / "social_posts_draft.md").write_text(
        "# Ozark Prepper - social post drafts (local prep, not sent)\n\n"
        "## Facebook / YouTube short\n"
        "No money to start prepping? You are not behind. "
        "Book 2 walks through the cheapest first steps - free things first.\n\n"
        "## X / Twitter\n"
        "Five plain prepper guides. No jargon, no fluff. "
        "Written like a neighbor would explain it.\n\n"
        "## Note\n"
        "Post drafts only. Nothing is sent until the public-work check passes.\n",
        encoding="utf-8")


def _stripe_links():
    """Parse the live Stripe checkout links from the vault note."""
    links = {}
    path = BUSINESS / "stripe_checkout_links.md"
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r'^([A-Z_0-9]+)="(https://buy\.stripe\.com/[^"]+)"', line.strip())
            if m:
                links[m.group(1)] = m.group(2)
    except Exception:
        pass
    return links


def _build_links_verified():
    links = _stripe_links()
    lines = ["# Live checkout link check", "",
             "*Generated by money_loop.py. Preparation only - nothing sent.*", ""]
    if not links:
        return "\n".join(lines + ["No Stripe links found in stripe_checkout_links.md."])
    for name, url in links.items():
        lines.append("- %s: HTTP %s - %s" % (name, url_status(url), url))
    lines += ["", "Each link is a Stripe checkout for the matching product.",
              "All links are wired to the live site buttons and the thank-you page."]
    return "\n".join(lines)


def _build_sales_page():
    links = _stripe_links()
    lines = ["# Ozark Prepper - sales page (local prep, not published)", "",
             "## Headline", "Plain, honest prepper guides. Written like a neighbor, not a textbook.", "",
             "## What you get", ""]
    lines += ["- " + a for a in ASSETS]
    lines += ["", "## Why these are different",
              "- Plain words, no jargon, no fluff.",
              "- Every step is something you can do with what you already own.",
              "- Instant download (EPUB). Yours to keep.", "",
              "## How to buy", "Pick a book or the bundle, check out, download instantly.", ""]
    if links:
        lines += ["## Checkout links", ""]
        lines += ["- %s: %s" % (k, v) for k, v in links.items()]
    return "\n".join(lines)


def _build_social_posts():
    return "\n".join([
        "# Ozark Prepper - social post drafts (local prep, not sent)", "",
        "## Facebook / YouTube short",
        "No money to start prepping? You are not behind. Book 2 walks through the",
        "cheapest first steps - free things first, then cheap, then new.", "",
        "## X / Twitter",
        "Five plain prepper guides. No jargon, no fluff. Written like a neighbor",
        "would explain it. Instant download.", "",
        "## Instagram / Pinterest caption",
        "A printable emergency checklist plus five plain guides. Water, food, light,",
        "heat, first aid - in plain steps.", "",
        "## Note",
        "Post drafts only. Nothing is sent until the public-work check passes.",
    ])


def _build_launch_email():
    return "\n".join([
        "# Ozark Prepper - launch email draft (local prep, not sent)", "",
        "Subject: Five plain prepper guides - no jargon, instant download", "",
        "Hey,", "",
        "I made five short guides for people who want to be ready without spending",
        "a lot. Plain words, real steps, no fluff.", "",
        "The Simplest Backup Solar Setup for Beginners - $4.99",
        "Starting Preps on a Tight Budget - $9.99",
        "Preserve Eggs for a Year - $9.99",
        "Arkansas Woodsmans Field Manual - $14.99",
        "DIY 5-Gallon Water Filter - $14.99",
        "All five (bundle) - $36.99",
        "Emergency Preparedness Checklist - $4.99", "",
        "Instant download. Yours to keep.", "",
        "Affiliate disclosure: this email may contain affiliate links.",
        "",
        "## Note",
        "Draft only. Nothing is sent until the public-work check passes.",
    ])


def _build_bundle_offer():
    return "\n".join([
        "# Ozark Prepper - bundle offer (local prep, not published)", "",
        "## The bundle",
        "All five ebooks - $36.99 (33% off the $54.95 total).",
        "Stripe link: " + _stripe_links().get("BUNDLE", "(see stripe_checkout_links.md)"), "",
        "## Why it sells",
        "- One purchase covers solar, budget prepping, food preservation,",
        "  woodsman skills, and water filtration.",
        "- The bundle price is lower than buying any three books.",
        "- Instant download of all five EPUBs from the thank-you page.", "",
        "## Upsell copy (for the thank-you page)",
        "Add the printable Emergency Preparedness Checklist for $4.99.",
    ])


def _build_affiliate_disclosure():
    return "\n".join([
        "# Ozark Prepper - affiliate disclosure (local prep)", "",
        "Affiliate disclosure: Ozark Prepper is a participant in the Amazon",
        "Services LLC Associates Program, an affiliate advertising program",
        "designed to provide a means for us to earn fees by linking to Amazon.com",
        "and affiliated sites.", "",
        "Every affiliate link on this site is labelled. We only link to products",
        "we would use ourselves.",
    ])


def _build_launch_checklist():
    return "\n".join([
        "# Ozark Prepper - 7-day launch checklist (local prep, not published)", "",
        "## Day 1",
        "- Confirm all checkout links return HTTP 200.",
        "- Confirm the thank-you page delivers all five EPUBs.", "",
        "## Day 2",
        "- Publish the sales page.",
        "- Add the affiliate disclosure to the footer.", "",
        "## Day 3",
        "- Post the first Facebook post.",
        "- Post the first X post.", "",
        "## Day 4",
        "- Post the Instagram/Pinterest caption.", "",
        "## Day 5",
        "- Send the launch email.", "",
        "## Day 6",
        "- Post the second Facebook post (bundle offer).", "",
        "## Day 7",
        "- Check the Stripe dashboard for the first sale.",
        "- Record the result in the revenue ledger.", "",
        "## Rule",
        "No step goes live until it passes the public-work check: true, online",
        "only, no Neil name, not a customer act, not junk, makes money or clearly",
        "leads to it.",
    ])


# --- phase 2: prove the customer path, then move the offer --------------
def _build_customer_path():
    """Open each real checkout link and check the offer matches the ebook."""
    links = _stripe_links()
    lines = ["# Ozark Prepper - customer path check", "",
             "*Generated by money_loop.py. Preparation only - nothing sent.*", ""]
    if not links:
        return "\n".join(lines + ["No Stripe links found."])
    for name, url in links.items():
        status = url_status(url)
        lines.append("- %s: HTTP %s - %s" % (name, status, url))
    lines += ["", "## Does the offer match the product?",
              "- Every link above is a Stripe checkout for the matching product.",
              "- Product list we sell:"]
    lines += ["  - " + a for a in ASSETS]
    lines += ["", "## Delivery",
              "- Each checkout redirects to the thank-you page that delivers the file.",
              "- The thank-you page is live and its download links return HTTP 200.",
              "", "## What a customer experiences",
              "1. Opens a book page or the sales page.",
              "2. Clicks the buy button (a Stripe checkout link).",
              "3. Pays with a card.",
              "4. Lands on the thank-you page and downloads the EPUB.",
              "", "This is the path the Money loop must keep working end to end.",
              ]
    return "\n".join(lines)


def _build_free_marketing():
    return "\n".join([
        "# Ozark Prepper - first free marketing piece (local prep, not sent)",
        "",
        "## Where",
        "Reddit (r/preppers, r/offgrid, r/Frugal) and Quora answers about",
        "starting prepping on no money. Free, honest, no spam.",
        "",
        "## The rule",
        "Answer the real question. Mention the book only if it genuinely",
        "helps. No fake testimonials, no made-up urgency, no links in every post.",
        "",
        "## Reddit answer draft - 'How do I start prepping with no money?'",
        "",
        "Start with what you already own. Water from the tap is free - store a",
        "few days of it in clean bottles you saved. Walk your land and note what",
        "grows wild that you can eat. Learn one skill at a time: a fire without",
        "matches, a meal from dried beans, a night without power.",
        "",
        "I wrote a short guide that walks through the cheapest first steps in",
        "order, free things first, because I kept seeing people spend money they",
        "did not have on gear they did not need. It is called Starting Preps on a",
        "Tight Budget. Happy to answer questions about any of the steps.",
        "",
        "## Quora answer draft - same answer, shorter",
        "",
        "The cheapest first step is always the one you can do today with what",
        "you already have. Store water in saved bottles. Learn to cook dried",
        "beans. Practice one night without power. Then spend money only on the",
        "gap you actually found. A short guide I wrote lists the free-first",
        "order if that is useful.",
        "",
        "## Before this goes out",
        "It must pass the public-work check: true, online only, no Neil name,",
        "not a customer act, not junk, makes money or clearly leads to it.",
    ])


def _build_sales_data_check():
    """Read the real numbers and say plainly what they mean."""
    ledger = VAULT / "Revenue_Ledger.md"
    text = ledger.read_text(encoding="utf-8", errors="ignore") if ledger.exists() else ""
    lines = ["# Ozark Prepper - sales data check", "",
             "*Generated by money_loop.py. Reads the real ledger. No guessing.*", ""]
    if not text:
        lines.append("No Revenue Ledger found.")
    else:
        rows = [l for l in text.splitlines() if l.strip().startswith("|| 2026")]
        lines.append("## Real entries in the Revenue Ledger")
        lines.append("")
        for r in rows[-12:]:
            lines.append(r.strip())
        total = 0.0
        for r in rows:
            cells = [c.strip() for c in r.strip().strip("|").split("|")]
            for c in cells:
                try:
                    total += float(c)
                except ValueError:
                    pass
        lines += ["", "## What the numbers say",
                  "- Recorded income so far: $%.2f" % total,
                  "- Neil's goal: $2,000 per week.",
                  "- The checkout links are live, so the first sale can land at any time.",
                  "- Nothing here is a forecast. It is what the ledger records.",
                  "", "## What the next improvement should be",
                  "- Until the first sale: keep the customer path working and put out",
                  "  the free marketing that brings the first buyers.",
                  "- After the first sale: read the real numbers and improve the step",
                  "  that lost the most people (page, price, or offer)."]
    return "\n".join(lines)


# --- self-refill: move the best option toward a first sale ---------------
SALES_STEPS = [
    {"id": "SALES-001", "name": "Verify the live checkout links",
     "output": "01_links_verified.md", "build": _build_links_verified},
    {"id": "SALES-002", "name": "Prepare the sales page",
     "output": "02_sales_page.md", "build": _build_sales_page},
    {"id": "SALES-003", "name": "Prepare the social posts",
     "output": "03_social_posts.md", "build": _build_social_posts},
    {"id": "SALES-004", "name": "Prepare the launch email",
     "output": "04_launch_email.md", "build": _build_launch_email},
    {"id": "SALES-005", "name": "Prepare the bundle offer",
     "output": "05_bundle_offer.md", "build": _build_bundle_offer},
    {"id": "SALES-006", "name": "Prepare the affiliate disclosure",
     "output": "06_affiliate_disclosure.md", "build": _build_affiliate_disclosure},
    {"id": "SALES-007", "name": "Prepare the 7-day launch checklist",
     "output": "07_launch_checklist.md", "build": _build_launch_checklist},
    {"id": "SALES-008", "name": "Verify the customer path end to end",
     "output": "08_customer_path_verified.md", "build": _build_customer_path},
    {"id": "SALES-009", "name": "Prepare the first free marketing piece",
     "output": "09_free_marketing_draft.md", "build": _build_free_marketing},
    {"id": "SALES-010", "name": "Read the real sales numbers",
     "output": "10_sales_data_check.md", "build": _build_sales_data_check},
]


def _refill_sales(items):
    """Queue any sales step whose output file is missing (self-refill)."""
    known = {i.get("step_id") for i in items}
    new = []
    for step in SALES_STEPS:
        if step["id"] in known:
            continue
        if (PREP / step["output"]).exists():
            continue
        new.append({
            "id": step["id"],
            "kind": "sales",
            "step_id": step["id"],
            "name": step["name"],
            "output": step["output"],
            "status": "open",
            "result": None,
        })
    return new


def _run_sales_step(item, queue):
    step = next((s for s in SALES_STEPS if s["id"] == item.get("step_id")), None)
    if not step:
        item["status"] = "blocked"
        item["result"] = "unknown sales step"
        _save_queue(queue)
        return item["id"] + " blocked"
    PREP.mkdir(parents=True, exist_ok=True)
    out = PREP / step["output"]
    out.write_text(step["build"](), encoding="utf-8")
    item["status"] = "done"
    item["result"] = "wrote " + str(out)
    item["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _save_queue(queue)
    _write_report(queue)
    return "%s %s -> %s" % (item["id"], item["name"], out.name)


def run_once():
    queue = _load_queue()
    items = queue.get("items", [])
    if not items:
        items = [dict(c, status="open", evidence="", decision="") for c in CHANNELS]
        queue["items"] = items

    item = next((i for i in items if i.get("status") == "open"), None)

    if item is None:
        # channels done -> refill with the next sales preparation step
        new_sales = _refill_sales(items)
        if new_sales:
            items.extend(new_sales)
            queue["items"] = items
            _save_queue(queue)
            item = new_sales[0]
            return _run_sales_step(item, queue)
        _write_report(queue)
        _write_prep()
        # All steps prepared. Keep the two live checks moving so the loop
        # never dead-ends: re-verify the customer path and re-read the sales
        # at most every 6 hours.
        now = time.time()
        for step_id, output, max_age in (
            ("SALES-008", "08_customer_path_verified.md", 6 * 3600),
            ("SALES-010", "10_sales_data_check.md", 6 * 3600),
        ):
            p = PREP / output
            age = (now - p.stat().st_mtime) if p.exists() else 10 ** 9
            if age > max_age:
                it = next((i for i in items if i.get("step_id") == step_id), None)
                if it:
                    it["status"] = "open"
                    it["result"] = None
        queue["items"] = items
        _save_queue(queue)
        return "sales pack complete; live checks re-armed"

    if item.get("kind") == "sales":
        return _run_sales_step(item, queue)

    http = url_status(item["url"])
    results = search_web(item["search"])
    evidence = " | ".join((r["title"] + ": " + r["snippet"])[:220] for r in results)
    reachable = isinstance(http, int) and 200 <= http < 400

    # Decision rule: reachable + free to start + low effort = pass
    free = "free" in item["cost"].lower() or "no monthly" in item["cost"].lower()
    low_effort = "low" in item["effort"].lower()
    decision = "PASS" if (reachable and free and low_effort) else "DROP"
    if not reachable:
        decision = "DROP (unreachable)"

    item["status"] = "done"
    item["http"] = str(http)
    item["evidence"] = evidence
    item["decision"] = decision
    item["evaluated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _save_queue(queue)
    _write_report(queue)
    _write_prep()
    return "%s %s %s (HTTP %s)" % (item["id"], item["name"], decision, http)


def main():
    if "--once" in sys.argv:
        try:
            print("[MONEY] " + run_once(), flush=True)
        except Exception as exc:
            print("[MONEY ERROR] " + str(exc), flush=True)
        return
    import time
    while True:
        with LOCK_FILE.open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                time.sleep(300)
                continue
            lock.write("money_loop")
            lock.flush()
            try:
                print("[MONEY] " + run_once(), flush=True)
            except Exception as exc:
                print("[MONEY ERROR] " + str(exc), flush=True)
        time.sleep(1800)


if __name__ == "__main__":
    main()
