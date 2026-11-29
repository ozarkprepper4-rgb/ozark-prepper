#!/usr/bin/env python3
"""
STOP button for Neil (Note #9, item 2: "a simple STOP button for Neil that
pauses everything").

    python3 tools/stop_button.py stop    -> pauses Destiny's work services
    python3 tools/stop_button.py start   -> resumes them

What it pauses (Destiny's own background workers ONLY):
    destiny-builder, destiny-builder2, destiny-worker, destiny-hygiene,
    destiny-memory-sync, destiny-financial-tracker, destiny-revenue-optimizer

What it NEVER touches:
    destiny-chat (Neil's chat, port 3000), destiny-bridge, destiny-home,
    destiny-frontdesk, destiny-board (Neil's screens), destiny-omarchy,
    vaultkeeper (the vault), hermes-gateway (Destiny's own brain),
    destiny-heatwatch (safety), truth-check (the honest scoreboard).

It also writes STOP_FLAG.md in the vault root so Neil (and every Destiny run)
can SEE that Destiny is paused, and clears it on start.
"""

import subprocess
import sys
import time
from pathlib import Path

VAULT = Path("/home/destiny/Obsidian/Destiny")
FLAG = VAULT / "STOP_FLAG.md"
PAUSE = [
    "destiny-builder", "destiny-builder2", "destiny-worker",
    "destiny-hygiene", "destiny-memory-sync",
    "destiny-financial-tracker", "destiny-revenue-optimizer",
]
NEVER = [
    "destiny-chat", "destiny-bridge", "destiny-home", "destiny-frontdesk",
    "destiny-board", "destiny-omarchy", "vaultkeeper", "hermes-gateway",
    "destiny-heatwatch", "truth-check",
]


def systemctl(action, unit):
    return subprocess.run(["systemctl", "--user", action, unit],
                          capture_output=True, text=True).returncode == 0


def is_active(unit):
    r = subprocess.run(["systemctl", "--user", "is-active", unit],
                       capture_output=True, text=True)
    return r.stdout.strip() == "active"


def do_stop():
    results = []
    for unit in PAUSE:
        ok = systemctl("stop", unit)
        results.append((unit, "paused" if ok and not is_active(unit) else "STILL RUNNING"))
    FLAG.write_text(
        "# DESTINY IS PAUSED\n\n"
        "The STOP button was pressed at %s.\n"
        "Destiny's background workers are paused. Neil's chat, screens and the "
        "vault keeper stay on.\n"
        "To start Destiny again: run  python3 /home/destiny/Obsidian/Destiny/tools/stop_button.py start\n"
        "(or double-click RESUME-Destiny on the desktop).\n" % time.strftime("%Y-%m-%d %H:%M"),
        encoding="utf-8")
    for unit, state in results:
        print("%-28s %s" % (unit, state))
    print("STOP_FLAG.md written")
    return 0 if all(s == "paused" for _, s in results) else 1


def do_start():
    results = []
    for unit in PAUSE:
        ok = systemctl("start", unit)
        results.append((unit, "running" if ok and is_active(unit) else "NOT RUNNING"))
    if FLAG.exists():
        FLAG.unlink()
    for unit, state in results:
        print("%-28s %s" % (unit, state))
    print("STOP_FLAG.md cleared")
    return 0 if all(s == "running" for _, s in results) else 1


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "stop":
        return do_stop()
    if cmd == "start":
        return do_start()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
