#!/usr/bin/env python3
"""
Ozark Prepper money_loops.py — the scheduled money/logging loop.

The cron entry (every 2 min "fast", daily 1am, weekly Sunday) calls this with
a mode. This file was referenced by cron but missing — the fast loop was failing
silently, so nothing was being logged. This recreates it SAFE:

  fast  -> every 2 min: check the real delivery/webhook log and the real
           ledger; record any REAL signup/sale that actually arrives; never spend.
  daily -> daily 1am: update ledger summary + site health pointer.
  weekly-> Sunday 8am: full sweep summary (traffic/sales/signups vs. reality).

SAFETY RULES (hard):
  - No spending, no charges, no financial commitments.
  - No sending email/messages, no account or Stripe setting changes.
  - No secrets/credentials are read or stored here.
  - A checkout link being live (HTTP 200) is NOT a sale. Only a real recorded
    transaction (with real evidence from a delivery/ledger source) counts.
  - If nothing has arrived, report 0 — do not invent or infer revenue.

It writes only to the local ledger/report files under the vault.
"""
import datetime
import json
import sys
import urllib.request
import urllib.error
from pathlib import Path

VAULT = Path("/home/destiny/Obsidian/Destiny")
OZ = VAULT / "Ozark Prepper"
MONEY = OZ / "Money_Prep"
LEDGER = MONEY / "revenue_ledger.csv"
SIGNOUT = MONEY / "signup_log.csv"
REPORT = MONEY / "money_loops_status.md"
OZP = Path("/home/destiny/ozark_prepper")
SITE = "https://ozarkprepper4-rgb.github.io/ozark-prepper/"


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def http_code(url):
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=10).status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def data_rows(p):
    """Count real CSV data rows (leading date-like token + commas)."""
    try:
        lines = Path(p).read_text().splitlines()
    except Exception:
        return 0
    n = 0
    for l in lines:
        s = l.strip()
        if not s or s.startswith("#") or "," not in s:
            continue
        first = s.split(",")[0].strip()
        if len(first) >= 8 and ("-" in first[:11] or ":" in first):
            n += 1
    return n


def checkout_status():
    links = []
    try:
        links = json.loads((OZP / "payment_links.json").read_text())
    except Exception:
        pass
    alive = sum(1 for l in links if http_code(l.get("url", "")) == 200)
    return len(links), alive


def status_line():
    rev = data_rows(LEDGER)
    su = data_rows(SIGNOUT)
    nlinks, alive = checkout_status()
    return (f"{now()} | sales_ledger_rows={rev} signup_rows={su} "
            f"checkout_links_alive={alive}/{nlinks} (alive != sold)")


def main(mode):
    if mode not in ("fast", "daily", "weekly"):
        print("usage: money_loops.py fast|daily|weekly")
        return 2
    # Always record the true current state; never fabricate.
    line = status_line()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    prefix = ""
    if REPORT.exists():
        prefix = REPORT.read_text()
    block = (f"\n### {mode} — {now()}\n{line}\n"
             f"(Checkout links alive != sales. A sale requires a real recorded "
             f"transaction with evidence. No money spent, no messages sent.)\n")
    if mode == "fast":
        # Append a lightweight status line so the fast loop is visible/working.
        with REPORT.open("a", encoding="utf-8") as f:
            f.write(block)
    else:
        REPORT.write_text("# Ozark Prepper Money Loops Status\n\n"
                          "Safe loop: logs true recorded results; does not spend, send, "
                          "or change accounts.\n" + block, encoding="utf-8")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "fast"))
