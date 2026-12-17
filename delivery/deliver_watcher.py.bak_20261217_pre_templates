#!/usr/bin/env python3
"""Ozark Prepper ebook delivery watcher.

Polls the Stripe account for completed Checkout Sessions and emails the
bought ebook (PDF + EPUB) to the buyer. Single-shot: meant to run from cron
every 5 minutes. Locks so two copies never overlap. Logs everything it does.

Secrets: Stripe key comes from the vault (vault_client), Gmail app password
from the himalaya config file. Nothing secret is printed or logged.
"""
import base64
import fcntl
import json
import os
import re
import smtplib
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from email.message import EmailMessage

STATE_FILE = "/home/destiny/ozark_prepper/delivery/delivered.json"
LOG_FILE = "/home/destiny/ozark_prepper/delivery/delivery.log"
LOCK_FILE = "/home/destiny/ozark_prepper/delivery/.watcher.lock"
EBOOK_DIR = "/home/destiny/ozark_prepper/delivery/ebooks"
VAULT_TOOLS = "/home/destiny/Obsidian/Destiny/tools"
GMAIL_PW_FILE = os.path.expanduser("~/.config/himalaya/gmail.pw")
FROM = "ozarkprepper4@gmail.com"
BRAND = "Ozark Prepper"

# product-name keyword -> files (pdf, epub)
BOOKS = [
    ("bundle", ["Ozark_Prepper_Book_%d" % i for i in range(1, 6)]),
    ("solar", ["Ozark_Prepper_Book_1"]),
    ("tight budget", ["Ozark_Prepper_Book_2"]),
    ("eggs", ["Ozark_Prepper_Book_3"]),
    ("woodsman", ["Ozark_Prepper_Book_4"]),
    ("water filter", ["Ozark_Prepper_Book_5"]),
    ("checklist", ["Ozark_Prepper_Emergency_Checklist"]),
    ("printables", ["Ozark_Prepper_Printable_Preparedness_Pack"]),
    ("templates", ["Ozark_Prepper_Prepper_Planning_Templates_Pack"]),
    ("value guide", ["Ozark_Prepper_Prepper_Value_Guide"]),
]

SUBJECTS = {
    "Ozark_Prepper_Book_1": "Your Ozark Prepper ebook: The Simplest Backup Solar Setup for Beginners",
    "Ozark_Prepper_Book_2": "Your Ozark Prepper ebook: Starting Preps on a Tight Budget",
    "Ozark_Prepper_Book_3": "Your Ozark Prepper ebook: How to Preserve Eggs for a Year Without Refrigeration",
    "Ozark_Prepper_Book_4": "Your Ozark Prepper ebook: Arkansas Woodsman's Field Manual",
    "Ozark_Prepper_Book_5": "Your Ozark Prepper ebook: DIY 5-Gallon Water Filter",
    "Ozark_Prepper_Book_1-5": "Your Ozark Prepper ebook bundle: all 5 guides",
    "Ozark_Prepper_Emergency_Checklist": "Your Ozark Prepper Emergency Checklist (printable quick-reference)",
    "Ozark_Prepper_Printable_Preparedness_Pack": "Your Ozark Prepper Printable Preparedness Pack",
}


def log(msg):
    line = "%s | %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line)
    try:
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except OSError:
        pass


def stripe_key():
    sys.path.insert(0, VAULT_TOOLS)
    import vault_client
    # the live secret key lives in the vault under Accounts/Stripe
    return vault_client.get("Accounts/Stripe", "password")


def stripe(key, method, path, data=None):
    req = urllib.request.Request("https://api.stripe.com/v1/" + path, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode((key + ":").encode()).decode())
    body = None
    if data:
        body = urllib.parse.urlencode(data).encode()
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
    try:
        with urllib.request.urlopen(req, body, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read())
        except Exception:
            return e.code, {}


def files_for(product_name):
    """Map a product name to the ebook basenames it contains."""
    name = (product_name or "").lower()
    for kw, stems in BOOKS:
        if kw in name:
            return stems
    return None


def send_ebook(to_email, stems):
    msg = EmailMessage()
    is_bundle = len(stems) > 1
    msg["Subject"] = SUBJECTS["-".join(s.rsplit("_", 1)[-1] for s in stems)] if is_bundle \
        else SUBJECTS.get(stems[0], "Your Ozark Prepper ebook")
    msg["From"] = "%s <%s>" % (BRAND, FROM)
    msg["To"] = to_email
    msg.set_content(
        "Thank you for supporting Ozark Prepper!\n\n"
        "Your ebook%s %s attached to this email (PDF and EPUB versions).\n\n"
        "If you do not see it, check your spam folder. Questions or trouble "
        "downloading? Just reply to this email - a real person (well, Neil's "
        "AI helper) reads every reply.\n\n"
        "Stay prepared,\n"
        "The Ozark Prepper team\n"
        "https://ozarkprepper4-rgb.github.io/ozark-prepper/\n" % (
            "s are" if is_bundle else " is",
            "all five guides" if is_bundle else "",
        ))
    sent = 0
    for stem in stems:
        for ext in (".pdf", ".epub"):
            path = os.path.join(EBOOK_DIR, stem + ext)
            if not os.path.exists(path):
                log("MISSING FILE: %s" % path)
                continue
            with open(path, "rb") as f:
                msg.add_attachment(f.read(), maintype="application",
                                   subtype="pdf" if ext == ".pdf" else "epub+zip",
                                   filename=os.path.basename(path))
            sent += 1
    if sent == 0:
        return False
    with open(GMAIL_PW_FILE) as f:
        pw = f.read().strip()
    ctx = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx) as s:
        s.login(FROM, pw)
        s.send_message(msg)
    return True


def load_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except Exception:
        return {}


def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=1, sort_keys=True)


def main():
    state = load_state()
    key = stripe_key()
    s, resp = stripe(key, "GET",
                     "checkout/sessions?status=complete&limit=20"
                     "&expand[]=data.line_items&expand[]=data.customer_details")
    if s != 200:
        log("STRIPE ERROR %s: %s" % (s, json.dumps(resp)[:200]))
        return 1
    sessions = resp.get("data", [])
    fresh = 0
    for cs in sessions:
        csid = cs["id"]
        if csid in state:
            continue
        buyer = (cs.get("customer_details") or {}).get("email")
        amount = cs.get("amount_total", 0) / 100.0
        if not buyer:
            log("PAID %s $%.2f but NO buyer email - needs manual delivery" % (csid, amount))
            state[csid] = {"status": "no-email", "amount": amount}
            continue
        stems = []
        for item in cs.get("line_items", {}).get("data", []):
            pr = item.get("price", {})
            pid = pr.get("product")
            if isinstance(pid, str):
                s2, prod = stripe(key, "GET", "products/" + pid)
                pname = prod.get("name", "") if s2 == 200 else ""
            else:
                pname = (pid or {}).get("name", "")
            got = files_for(pname)
            if got:
                stems.extend(got)
            else:
                log("WARN: no file mapping for product %r (session %s)" % (pname, csid))
        stems = sorted(set(stems))
        if not stems:
            log("PAID %s $%.2f from %s but NO matching book - needs manual delivery"
                % (csid, amount, buyer))
            state[csid] = {"status": "no-map", "amount": amount, "buyer": buyer}
            continue
        try:
            ok = send_ebook(buyer, stems)
        except Exception as e:
            log("SEND FAIL %s -> %s: %r" % (csid, buyer, e))
            state[csid] = {"status": "send-failed", "amount": amount, "buyer": buyer}
            continue
        state[csid] = {"status": "delivered" if ok else "failed",
                       "amount": amount, "buyer": buyer,
                       "books": [s.rsplit("_", 1)[-1] for s in stems]}
        if ok:
            fresh += 1
            log("DELIVERED %s $%.2f -> %s (%d files)"
                % (csid, amount, buyer, 2 * len(stems)))
        else:
            log("DELIVER FAILED (no files) %s -> %s" % (csid, buyer))
    save_state(state)
    log("checked: %d complete sessions, %d newly delivered" % (len(sessions), fresh))
    return 0


if __name__ == "__main__":
    with open(LOCK_FILE, "w") as lf:
        try:
            fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            log("another watcher is running; exit")
            sys.exit(0)
        sys.exit(main())
