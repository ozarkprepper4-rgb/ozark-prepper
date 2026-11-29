#!/usr/bin/env python3
"""
maintenance.py — daily health check for the Three Brain Architecture.

Purpose
-------
A daily (cron) sweep that verifies every component of the Three Brain
Architecture is healthy and writing its state:

  1. scripts_present  -- the verifier scripts exist and are runnable.
  2. json_valid       -- all JSON state files parse cleanly.
  3. loop_state       -- the decision loop has a newest decision on record.
  4. task_queue       -- the work queue has tracked pending tasks.
  5. trend_notes      -- the trend scout is producing vault notes.
  6. lessons          -- lesson notes are being saved.
  7. logs_writable    -- the run can append to maintenance_daily.log.

Output
------
  - maintenance_daily.log            (this run's detailed line, appended)

Exit
----
  0 = all checks pass
  1 = one or more checks failed
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture")
SCRIPTS = BASE / "Scripts"
VAULT = Path("/home/destiny/Obsidian/Destiny")
TREND_DIR = Path("/home/destiny/Obsidian/_trends")
LESSON_DIR = VAULT / "Video_Learning_Notes"
TASKS_DIR = BASE / "Tasks"

JSON_FILES = [
    SCRIPTS / "loop_decisions.json",
    TASKS_DIR / "task_queue.json",
]
LOG = SCRIPTS / "maintenance_daily.log"


def log(msg):
    line = "[%s] %s" % (datetime.now(timezone.utc).isoformat(), msg)
    print(line, flush=True)
    try:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception as e:
        print("  (could not write log: %s)" % e, file=sys.stderr)


def section(title):
    log("=== %s ===" % title)


def check_scripts_present():
    section("scripts_present")
    ok = True
    for p in [SCRIPTS / "check_json.py", SCRIPTS / "check_loop.py",
              SCRIPTS / "check_queue.py", SCRIPTS / "loop_decision.py"]:
        present = p.exists() and p.stat().st_size > 0
        log("  %s: %s" % (p.name, "present" if present else "MISSING"))
        ok = ok and present
    return ok


def check_json_valid():
    section("json_valid")
    ok = True
    for p in JSON_FILES:
        if not p.exists():
            log("  %s: MISSING" % p.name)
            ok = False
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
            log("  %s: valid JSON (%d bytes)" % (p.name, p.stat().st_size))
        except Exception as e:
            log("  %s: INVALID JSON: %s" % (p.name, e))
            ok = False
    return ok


def check_loop_state():
    section("loop_state")
    ok = True
    d_path = JSON_FILES[0]
    if not d_path.exists():
        log("  loop_decisions.json: MISSING")
        return False
    try:
        data = json.loads(d_path.read_text(encoding="utf-8"))
        phases = data.get("phases", {})
        report = data.get("verify")
        nph = len(phases)
        log("  phases on record: %d" % nph)
        if report:
            checks_ok = sum(1 for c in report.get("checks", []) if c.get("ok"))
            log("  verify check-passed: %d/%d" % (checks_ok, len(report.get("checks", []))))
            log("  recovery_was_needed: %s" % data.get("recovery_was_needed"))
        ok = nph > 0
    except Exception as e:
        log("  loop_decisions.json unreadable: %s" % e)
        ok = False
    return ok


def check_task_queue():
    section("task_queue")
    ok = True
    q_path = TASKS_DIR / "task_queue.json"
    if not q_path.exists():
        log("  task_queue.json: MISSING")
        return False
    try:
        q = json.loads(q_path.read_text(encoding="utf-8"))
        pending = [t for t in q if t.get("status") != "completed"]
        log("  total tasks: %d" % len(q))
        log("  pending tasks: %d" % len(pending))
        for t in pending[:10]:
            log("    - %s [%s] %s" % (t.get("id"), t.get("status"), (t.get("task") or "")[:80]))
        ok = len(q) > 0
    except Exception as e:
        log("  task_queue.json unreadable: %s" % e)
        ok = False
    return ok


def check_trend_notes():
    section("trend_notes")
    ok = True
    if not TREND_DIR.exists():
        log("  %s: no directory yet" % TREND_DIR)
        return False
    notes = sorted(TREND_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not notes:
        log("  %s: no notes" % TREND_DIR)
        return False
    latest = notes[0]
    log("  latest note: %s (%d bytes)" % (latest.name, latest.stat().st_size))
    ok = True
    return ok


def check_lessons():
    section("lessons")
    ok = True
    if not LESSON_DIR.exists():
        log("  %s: no directory yet" % LESSON_DIR)
        return False
    lessons = list(LESSON_DIR.glob("*_lesson.md"))
    log("  lesson files: %d" % len(lessons))
    for l in lessons[:10]:
        log("    - %s" % l.name)
    ok = len(lessons) > 0
    return ok


def check_logs_writable():
    section("logs_writable")
    ok = True
    try:
        with LOG.open("a", encoding="utf-8") as f:
            f.write("--- maintenance daily run ---\n")
        log("  append to maintenance_daily.log: OK")
    except Exception as e:
        log("  append failed: %s" % e)
        ok = False
    return ok


def main():
    checks = [
        ("scripts_present", check_scripts_present),
        ("json_valid", check_json_valid),
        ("loop_state", check_loop_state),
        ("task_queue", check_task_queue),
        ("trend_notes", check_trend_notes),
        ("lessons", check_lessons),
        ("logs_writable", check_logs_writable),
    ]

    results = {}
    for name, fn in checks:
        try:
            results[name] = fn()
        except Exception as e:
            results[name] = False
            log("  ERROR in %s: %s" % (name, e))

    all_ok = all(results.values())
    log("=== MAINTENANCE SUMMARY: %s ===" % ("PASS" if all_ok else "FAIL"))
    log("=== END daily maintenance, exit=%d ===" % (0 if all_ok else 1))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
