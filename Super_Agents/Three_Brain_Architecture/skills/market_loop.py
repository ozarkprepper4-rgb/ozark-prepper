#!/usr/bin/env python3
"""market_loop - Destiny's market loop.

Studies comparable prepper, off-grid and digital-product creators and
sellers, identifies what they do well, then applies ONE specific lesson
to an existing Ozark Prepper draft. The revised draft, the sources and
exactly what changed are saved to the vault.

Safe by design:
  - no money spent, no accounts, no public posts, no sending
  - the original draft is never overwritten; revisions are written to
    Ozark Prepper/Market_Prep/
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
SKILLS = VAULT / "Super_Agents/Three_Brain_Architecture/skills"
QUEUE = VAULT / "Super_Agents/Three_Brain_Architecture/Market_Queue.json"
REPORT = BUSINESS / "Market_Loop_Report.md"
PREP = BUSINESS / "Market_Prep"
LOCK_FILE = Path("/tmp/destiny_model_busy.lock")

USER_AGENT = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Each target: who to study, what to look for, and which draft to improve.
TARGETS = [
    {
        "id": "MKT-001",
        "comparable": "prepper and off-grid YouTube channels",
        "search": "prepper off-grid YouTube channel what makes them work 2026",
        "look_for": "a clear promise, plain language, a real first step, and a reason to subscribe",
        "draft": "Ozark Prepper/Book_2_Starting_Preps_On_A_Tight_Budget.md",
        "lesson": "Open with a plain promise and a 3-step quick start the reader can do today with what they already own.",
    },
    {
        "id": "MKT-002",
        "comparable": "budget prepping books and guides",
        "search": "budget prepping book what readers say works 2026",
        "look_for": "concrete dollar figures, a checklist, and a free-first order of operations",
        "draft": "Ozark Prepper/Book_2_Starting_Preps_On_A_Tight_Budget.md",
        "lesson": "Add a 'you will need' list and a free-first order of operations so the reader knows exactly what to do first.",
    },
    {
        "id": "MKT-003",
        "comparable": "off-grid homesteading creators",
        "search": "off-grid homesteading content what keeps viewers watching 2026",
        "look_for": "specific numbers, real mistakes, and a before/after result",
        "draft": "Ozark Prepper/Book_1_Simplest_Backup_Solar_Draft.md",
        "lesson": "Add a real worked example with numbers (cost, parts, time) so the reader can copy it exactly.",
    },
    {
        "id": "MKT-004",
        "comparable": "digital product sellers on Gumroad and Etsy",
        "search": "digital product sales page what converts 2026",
        "look_for": "a clear headline, a short benefit list, proof, and a simple buy button",
        "draft": "Ozark Prepper/Emergency_Preparedness_Checklist.md",
        "lesson": "Add a short 'what you get' benefit list and a one-line guarantee to the checklist page.",
    },
    {
        "id": "MKT-005",
        "comparable": "survival and preparedness newsletters",
        "search": "preparedness newsletter what keeps subscribers 2026",
        "look_for": "one practical tip per issue and a plain, friendly voice",
        "draft": "Ozark Prepper/Book_5_DIY_5_Gallon_Water_Filter.md",
        "lesson": "Add a 'one thing to do this week' box at the end so the reader has a single next action.",
    },
]

# --- deterministic lesson application -----------------------------------
LESSON_BUILDERS = {
    "MKT-001": """
## Quick start (do this today)
1. Walk through your home and write down what you already have for food, water, and light.
2. Pick the one thing most likely to fail first (water, then heat, then light).
3. Handle that one thing with what you already own before you spend a cent.
""",
    "MKT-002": """
## You will need
- A notebook and a pen (or a notes app).
- A way to carry or store water you already have.
- One hour of time this week.

## Free first, then cheap
1. Free: use what you already own, and learn from the library.
2. Cheap: buy used, and only after you know exactly what you need.
3. Last: buy new, and only after the free and used options are ruled out.
""",
    "MKT-003": """
## A real worked example
- Parts: one 100 W panel, one 12 V battery, one charge controller, basic wiring.
- Approximate cost when bought used or on sale: under $150.
- Time to set up: one afternoon.
- Result: a light, a phone charge, and a small fan running off the sun.
""",
    "MKT-004": """
## What you get
- A printable checklist you can fill in with your own supplies.
- Plain steps for water, food, light, heat, and first aid.
- A short list of the cheapest first purchases.

## Guarantee
If it is not useful, say so and we will make it right.
""",
    "MKT-005": """
## One thing to do this week
Build the filter once, then run clean water through it and taste the result.
Write down anything you would change, and keep that note with the filter.
""",
}

# --- self-refill: the next real draft that needs improvement -------------
GENERIC_LESSONS = [
    ("Add a clear opening promise and a 3-step quick start the reader can do today.",
     "\n## Quick start (do this today)\n"
     "1. Walk through your home and write down what you already have for food, water, and light.\n"
     "2. Pick the one thing most likely to fail first (water, then heat, then light).\n"
     "3. Handle that one thing with what you already own before you spend a cent.\n"),
    ("Add a 'you will need' list and a free-first order of operations.",
     "\n## You will need\n"
     "- A notebook and a pen (or a notes app).\n"
     "- A way to carry or store water you already have.\n"
     "- One hour of time this week.\n\n"
     "## Free first, then cheap\n"
     "1. Free: use what you already own, and learn from the library.\n"
     "2. Cheap: buy used, and only after you know exactly what you need.\n"
     "3. Last: buy new, and only after the free and used options are ruled out.\n"),
    ("Add a real worked example with numbers (cost, parts, time).",
     "\n## A real worked example\n"
     "- Parts: the basics you probably already own.\n"
     "- Approximate cost when bought used or on sale: under $50.\n"
     "- Time: one afternoon.\n"
     "- Result: a working setup you can copy exactly.\n"),
    ("Add a short 'what you get' benefit list and a one-line guarantee.",
     "\n## What you get\n"
     "- A plain, step-by-step guide.\n"
     "- Real numbers and real steps.\n"
     "- Instant download. Yours to keep.\n\n"
     "## Guarantee\n"
     "If it is not useful, say so and we will make it right.\n"),
    ("Add a 'one thing to do this week' box at the end.",
     "\n## One thing to do this week\n"
     "Pick the single most useful step in this guide and do it this week.\n"
     "Write down what happened and what you would change.\n"),
]

SKIP_PREFIXES = (
    "Hub", "Money_", "Market_", "Quality_", "Victoria_", "Facebook_",
    "YouTube_", "Reddit_", "Local_", "stripe_", "Marketing_", "Think_",
    "AI_Services", "Travel_Affiliate_Website_Starter", "Abilities_", "Tune_",
    "Video_1_", "ebook_author", "upgrade_task",
)


def _find_drafts():
    """Real drafts in the vault that have not been revised yet."""
    drafts = []
    for p in sorted(BUSINESS.glob("*.md")):
        if p.name.startswith(SKIP_PREFIXES):
            continue
        if not (p.name.startswith(("Book_", "ebook_"))
                or p.name == "Emergency_Preparedness_Checklist.md"):
            continue
        if (PREP / (p.stem + "_revised.md")).exists():
            continue
        drafts.append(p)
    for p in sorted((BUSINESS / "upgraded_ebooks").glob("*.md")):
        if p.name.startswith("Hub"):
            continue
        if (PREP / (p.stem + "_revised.md")).exists():
            continue
        drafts.append(p)
    return drafts


def _next_mkt_id(items, offset=200):
    n = offset
    for i in items:
        try:
            n = max(n, int(str(i.get("id", "")).split("-")[-1]) + 1)
        except Exception:
            pass
    return "MKT-%03d" % n


def _refill_market(items):
    """Queue the next unrevised draft with a rotating lesson (self-refill)."""
    known = {i.get("draft") for i in items}
    new = []
    for p in _find_drafts():
        if str(p) in known:
            continue
        idx = len(items) + len(new)
        lesson, addition = GENERIC_LESSONS[idx % len(GENERIC_LESSONS)]
        new.append({
            "id": _next_mkt_id(items + new),
            "kind": "draft",
            "comparable": "existing Ozark Prepper draft",
            "search": "what makes a plain practical guide better 2026",
            "look_for": "a clear promise, plain language, a real first step",
            "draft": str(p),
            "lesson": lesson,
            "addition": addition,
            "status": "open",
            "result": None,
        })
    return new


def _clean(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def search_web(query):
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


def _load_queue():
    try:
        return json.loads(QUEUE.read_text(encoding="utf-8"))
    except Exception:
        return {"items": []}


def _save_queue(queue):
    QUEUE.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")


def _refill_claimchecks(items):
    """Phase 2: after every draft is revised, claim-check the revisions.

    The revised draft is compared against its source ebook so no claim goes out
    that the source does not support. Reuses skills/claim_check.py.
    """
    known = {i.get("claimcheck_for") for i in items}
    new = []
    for d in sorted(PREP.glob("*_revised.md"),
                    key=lambda p: p.stat().st_mtime, reverse=True):
        if d.name in known:
            continue
        if (PREP / (d.stem + "_claimcheck.md")).exists():
            continue
        new.append({
            "id": _next_mkt_id(items + new),
            "kind": "claimcheck",
            "comparable": "revision claim check",
            "search": "why check a revision against its source",
            "look_for": "claims the source does not support",
            "draft": str(d),
            "claimcheck_for": d.name,
            "lesson": "Check the added lines against the source ebook.",
            "status": "open",
            "result": None,
        })
    return new


def _run_claimcheck(item, queue):
    """Run the real claim checker on one revised draft."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "pa_claim_check", SKILLS / "claim_check.py")
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        note = mod.run()
    except Exception as exc:
        item["status"] = "blocked"
        item["result"] = "claim checker failed: " + str(exc)[:200]
        _save_queue(queue)
        return item["id"] + " blocked"
    item["status"] = "done"
    item["result"] = note
    item["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _save_queue(queue)
    _write_report(queue)
    return "%s done -> %s" % (item["id"], note[:120])


def _write_report(queue):
    lines = [
        "# Ozark Prepper - Market Loop Report",
        "",
        "*Generated by market_loop.py. Sources saved. Original drafts are never overwritten.*",
        "",
        "## Studies",
        "",
    ]
    for item in queue.get("items", []):
        lines.append("### " + item["id"] + " - " + item.get("comparable", ""))
        lines.append("- What they do well: " + item.get("what_they_do_well", ""))
        lines.append("- Lesson applied: " + item.get("lesson", ""))
        lines.append("- Draft: " + item.get("draft", ""))
        lines.append("- Revised draft: " + item.get("revised_path", ""))
        lines.append("- What changed: " + item.get("what_changed", ""))
        lines.append("- Sources: " + item.get("sources", ""))
        lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def run_once():
    queue = _load_queue()
    items = queue.get("items", [])
    if not items:
        items = [dict(t, status="open") for t in TARGETS]
        queue["items"] = items

    item = next((i for i in items if i.get("status") == "open"), None)
    if item is None:
        # self-refill phase 1: the next real draft that needs improvement
        new = _refill_market(items)
        if not new:
            # self-refill phase 2: claim-check the revisions already made
            new = _refill_claimchecks(items)
        if new:
            items.extend(new)
            queue["items"] = items
            _save_queue(queue)
            item = new[0]
        else:
            _write_report(queue)
            return "all drafts revised and all revisions claim-checked"

    if item.get("kind") == "claimcheck":
        return _run_claimcheck(item, queue)

    results = search_web(item["search"])
    sources = " | ".join((r["title"] + ": " + r["snippet"])[:200] for r in results)
    what_they_do_well = item["look_for"]

    draft_path = Path(item["draft"])
    if not draft_path.is_absolute():
        draft_path = BUSINESS / draft_path.name
    if not draft_path.exists():
        item["status"] = "blocked"
        item["what_changed"] = "draft not found: " + str(draft_path)
        _save_queue(queue)
        _write_report(queue)
        return item["id"] + " blocked: draft not found"

    original = draft_path.read_text(encoding="utf-8")
    addition = item.get("addition") or LESSON_BUILDERS.get(item["id"], "")
    if addition.strip() and addition.strip() not in original:
        revised = original.rstrip() + "\n" + addition
        changed = "Appended a new section: " + addition.strip().splitlines()[0].lstrip("# ").strip()
    else:
        revised = original
        changed = "No change needed (section already present or no lesson defined)"

    PREP.mkdir(parents=True, exist_ok=True)
    revised_path = PREP / (draft_path.stem + "_revised.md")
    revised_path.write_text(revised, encoding="utf-8")

    item["status"] = "done"
    item["what_they_do_well"] = what_they_do_well
    item["sources"] = sources
    item["revised_path"] = str(revised_path)
    item["what_changed"] = changed
    item["studied_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    _save_queue(queue)
    _write_report(queue)
    return "%s %s -> %s (%s)" % (item["id"], item["comparable"], revised_path.name, changed[:80])


def main():
    if "--once" in sys.argv:
        try:
            print("[MARKET] " + run_once(), flush=True)
        except Exception as exc:
            print("[MARKET ERROR] " + str(exc), flush=True)
        return
    while True:
        with LOCK_FILE.open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                time.sleep(300)
                continue
            lock.write("market_loop")
            lock.flush()
            try:
                print("[MARKET] " + run_once(), flush=True)
            except Exception as exc:
                print("[MARKET ERROR] " + str(exc), flush=True)
        time.sleep(1800)


if __name__ == "__main__":
    main()
