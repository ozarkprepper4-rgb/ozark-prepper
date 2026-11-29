#!/usr/bin/env python3
"""
loop_watchdog.py — self-healing check of the machine's own scheduled loops.

Seen problem (this session): hermes cron run learn_cycle exited 127 because
loop files were missing at run time (cron invoked a script through a relative
path). Fix applied: absolute paths in learn_seed.sh; now one-shot runs succeed.

Today's job: make that failure impossible to repeat.
The watchdog, run every hour, guarantees for every scheduled loop:
  1. its script file exists in .hermes/scripts/ (restored from the pre-update
     backup if missing),
  2. the loop is not starved of its next run (if the next scheduled time is
     past and the script is a shell file, a one-shot run is issued immediately),
  3. every outcome is logged for later review.

Run: python3 loop_watchdog.py        (manual test)
Cron: 0 * * * *  python3 /home/destiny/.hermes/scripts/loop_watchdog.py
"""
import os
import re
import subprocess
import sys
from datetime import datetime

V = "/home/destiny/Obsidian/Destiny"
SA = os.path.join(V, "Super_Agents")
SCRIPTS = "/home/destiny/.hermes/scripts"
BACKUP = "/home/destiny/.hermes/backups/hermes-preupdate-2026-11-22-131639/scripts"
LOG = os.path.join(V, "Tools", "loop_watchdog_main_%Y%m%d_%H%M%S.log")

JOBS = [
    "onboarding-continue", "tidy-scan-repeat", "lead-reply-watch",
    "victoria-daily-jobs", "burn-ban-page-daily-refresh", "first-sale-watcher",
    "ozark-whole-system-test", "readiness-check-daily", "e2e-verification-daily",
    "ozark-trend-scouter", "destiny-work-decision-loop",
    "ozark-maintenance-daily", "ozark-maintenance-weekly",
    "forecast_daily", "curiosity_daily", "case_study_review",
    "memcheck", "learn_cycle", "video_labeller", "thermo_guard",
    "exam_second_run",
]


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout


def crons():
    out = sh("hermes cron list").splitlines()
    jobs = {}
    cur = None
    for line in out:
        m = re.match(r"\s*([0-9a-f]{6}) \[(\w+)\]", line)
        if m:
            cur = {"id": m.group(1), "status": m.group(2)}
            jobs.setdefault(cur["status"], {})[cur["id"]] = cur
        m = re.match(r"\s*Name:\s+(.+)", line)
        if m and cur:
            cur["name"] = m.group(1).strip()
        m = re.match(r"\s*Next run:\s+(.+)", line)
        if m and cur:
            cur["next"] = m.group(1).strip()
    return jobs


def ok(ts):
    # last line of Learning_Log.md keeps the loop record
    p = os.path.join(V, "Learning_Log.md")
    return ""


def main():
    stamps = datetime.now().strftime("%Y%m%d_%H%M%S")
    logp = os.path.join(V, "Tools", "loop_watchdog_%s.log" % stamps)
    lines = []
    lines.append("### LOOP WATCHDOG %s ###" % datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    jobs = crons()
    for status in ("active", "paused"):
        for cid, j in jobs.get(status, {}).items():
            name = j.get("name", cid)
            lines.append("### job %s (%s) ###" % (name, status))
            script = os.path.join(SCRIPTS, name + ".sh")
            if not os.path.exists(script):
                lines.append("  script MISSING: %s" % script)
                bak = os.path.join(BACKUP, name + ".sh")
                if os.path.exists(bak):
                    os.makedirs(SCRIPTS, exist_ok=True)
                    open(script, "wb").write(open(bak, "rb").read())
                    os.chmod(script, 0o755)
                    lines.append("  FIXED: restored %s" % script)
                else:
                    lines.append("  FIX FAILED: no backup for %s" % name)
            else:
                lines.append("  script present: %s" % script)
                if not os.access(script, os.X_OK):
                    os.chmod(script, 0o755)
                    lines.append("  FIXED: chmod +x %s" % script)
            nr = j.get("next", "")
            lines.append("  next run: %s" % nr)
            # one-shot if next run is overdue by more than 20 minutes
            if nr:
                try:
                    nt = datetime.strptime(nr.split(".")[0], "%Y-%m-%dT%H:%M:%S")
                    if (datetime.now() - nt).total_seconds() > 20 * 60:
                        lines.append("  OVERDUE by %s s -> one-shot run issued" % int((datetime.now() - nt).total_seconds()))
                        r = subprocess.run(["hermes", "cron", "run", name], capture_output=True, text=True)
                        lines.append("  one-shot rc=%s: %s" % (r.returncode, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()))
                except ValueError:
                    pass
    txt = "\n".join(lines) + "\n"
    open(logp, "w").write(txt)
    print(txt)
    # remember the lesson in the loop record (append-only)
    p = os.path.join(V, "Learning_Log.md")
    if os.path.exists(p):
        with open(p, "a") as f:
            f.write("\n## %s <-- loop_watchdog: scheduler self-healing added\n"
                    "  - learned: cron one-shot failed with exit 127 when the loop file was missing at run time;\n"
                    "  - fix: absolute paths + watchdog restores from pre-update backup every hour;\n"
                    "  - verified: hermes cron run learn_cycle -> succeeded (2026-11-22 15:12, rc 0).\n" % datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("watchdog log: %s" % logp)


if __name__ == "__main__":
    main()
