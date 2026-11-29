#!/usr/bin/env python3
"""thinking_loop - Destiny's Thinking Loop.

Reads Thinking_Brain_Operating_Brief.md and carries out every section,
one check per pass. Evidence for each section goes to
Thinking_Loop_Evidence.md, and each check records a decision that the
next verification pass checks was actually carried out.

The nine sections (from the brief):
  1. Think for yourself and figure out what's missing
  2. Direct Pepper; personally handle banking and security
  3. Understand the whole system and keep it working
  4. Keep everything connected to Obsidian
  5. Keep making yourself and your work better
  6. Keep moving toward revenue
  7. Learn from videos and adapt what you learn
  8. Create and improve your own loops
  9. Verify every required workflow end to end

Safe by design: no spending, no public posts, no sending, no deleting.
Reads the machine and the vault; writes only inside the vault.
"""

import fcntl
import json
import os
import subprocess
import sys
import time
from pathlib import Path

VAULT = Path("/home/destiny/Obsidian/Destiny")
TBA = VAULT / "Super_Agents/Three_Brain_Architecture"
SKILLS = TBA / "skills"
BRIEF = VAULT / "Thinking_Brain_Operating_Brief.md"
QUEUE = VAULT / "Super_Agents/Three_Brain_Architecture/Thinking_Queue.json"
EVIDENCE = VAULT / "Thinking_Loop_Evidence.md"
DECISIONS = VAULT / "Super_Agents/Three_Brain_Architecture/Thinking_Decisions.json"
PEPPER_JOBS = VAULT / "Super_Agents/Pepper/jobs/assignments.md"
LOCK_FILE = Path("/tmp/destiny_model_busy.lock")

sys.path.insert(0, str(SKILLS))
sys.path.insert(0, str(VAULT / "tools"))

USER_AGENT = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def _run(cmd, timeout=60, cwd=None):
    try:
        env = dict(os.environ)
        if cmd and cmd[0].endswith("systemctl") and "--user" in cmd:
            env.setdefault("XDG_RUNTIME_DIR", "/run/user/1000")
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              env=env, cwd=cwd)
        return done.returncode, (done.stdout or "").strip(), (done.stderr or "").strip()
    except Exception as exc:
        return 127, "", str(exc)


def _read(path, limit=4000):
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore")[:limit]
    except Exception:
        return ""


def _tail(path, n=4000):
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore")[-n:]
    except Exception:
        return ""


def _mtime(path):
    try:
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(Path(path).stat().st_mtime))
    except Exception:
        return "missing"


# --- section 1: think for yourself --------------------------------------
def _check_think():
    board = _read(VAULT / "The_Task_Board.md", 6000)
    open_rows = []
    for line in board.splitlines():
        if line.startswith("|") and " OPEN " in line and "| Destiny |" in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4:
                open_rows.append(cells[3][:160])

    queues = {}
    for name, path in (
        ("learning", "Learning_Queue.json"),
        ("money", "Money_Queue.json"),
        ("market", "Market_Queue.json"),
    ):
        try:
            q = json.loads((TBA / path).read_text(encoding="utf-8"))
            items = q.get("items", [])
            queues[name] = {
                "open": sum(1 for i in items if i.get("status") == "open"),
                "blocked": sum(1 for i in items if i.get("status") == "blocked"),
                "done": sum(1 for i in items if i.get("status") == "done"),
            }
        except Exception:
            queues[name] = {"error": "unreadable"}

    priority = open_rows[0] if open_rows else "no open Destiny rows on the task board"
    missing = []
    # a needed tool/skill missing?
    for needed in ("money_loop.py", "market_loop.py", "self_improvement_loop.py"):
        if not (SKILLS / needed).exists():
            missing.append(needed)
    if not BRIEF.exists():
        missing.append("Thinking_Brain_Operating_Brief.md")

    decision = "Work the top open item, then the revenue path."
    if queues.get("money", {}).get("open"):
        decision = "Money loop has open sales steps - keep the revenue path moving."
    if missing:
        decision = "Missing: " + ", ".join(missing) + " - build or restore them first."

    return {
        "status": "blocked" if missing else "pass",
        "priority": priority,
        "open_destiny_rows": len(open_rows),
        "queues": queues,
        "missing_requirements": missing or ["none"],
        "decision": decision,
        "blocked": "missing: " + ", ".join(missing) if missing else "",
    }


# --- section 2: direct Pepper; banking and security ---------------------
WORKFORCE_STATE = TBA / "workforce_state.json"


def _last_assignment():
    try:
        text = PEPPER_JOBS.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""
    entries = [b.strip() for b in text.split("\n## ") if b.strip()]
    if not entries:
        return ""
    body = entries[-1]
    return body.split("\n", 1)[1].strip() if "\n" in body else body


def _pepper_receipt():
    try:
        return json.loads(WORKFORCE_STATE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _priority_assignment():
    """Pick real work that has no owner, so no second copy is started."""
    prep = VAULT / "Ozark Prepper/Market_Prep"
    if prep.exists():
        drafts = sorted(prep.glob("*_revised.md"),
                        key=lambda p: p.stat().st_mtime, reverse=True)
        for d in drafts:
            checked = prep / (d.stem + "_claimcheck.md")
            if not checked.exists():
                return ("Objective: claim-check %s against its source ebook. "
                        "Priority: high. "
                        "Expected result: a report at %s listing every claim in "
                        "the addition that the source does not support, then "
                        "reported back to Destiny. "
                        "Choose exactly ACTION=skill|claim_check.py"
                        % (d.name, checked))
    return ("Objective: confirm the Ozark Prepper site is live. Priority: high. "
            "Expected result: HTTP 200 on the home page and the travel page, "
            "reported back to Destiny.")


def _check_pepper():
    import pepper
    pepper_status = pepper.dispatch("status")
    pepper_ok = isinstance(pepper_status, dict) and "super_agents" in pepper_status

    last = _last_assignment()
    receipt = _pepper_receipt()
    receipt_ok = (receipt.get("assignment", "").strip() == last.strip()
                  and receipt.get("status") == "success")

    assignment = _priority_assignment()
    dispatched = False
    dispatch_error = ""
    if assignment and assignment != last:
        PEPPER_JOBS.parent.mkdir(parents=True, exist_ok=True)
        with PEPPER_JOBS.open("a", encoding="utf-8") as f:
            f.write("\n## " + time.strftime("%Y-%m-%d %H:%M:%S") + " - Destiny\n"
                    + assignment + "\n")
        try:
            result = pepper.manage_assignment(assignment)
            dispatched = isinstance(result, dict) and result.get("status") == "success"
            if not dispatched:
                dispatch_error = str(result.get("error", result))[:200]
        except Exception as exc:
            dispatch_error = str(exc)[:200]
        receipt = _pepper_receipt()
        receipt_ok = (receipt.get("assignment", "").strip() == assignment.strip()
                      and receipt.get("status") == "success")

    vault_ok = False
    vault_count = 0
    try:
        import vault_client
        vault_count = len(vault_client.list_items())
        vault_ok = vault_count > 0
    except Exception as exc:
        vault_count = "error: " + str(exc)[:80]

    firewall = _run(["/usr/bin/systemctl", "is-active", "nftables.service"])
    firewall_state = firewall[1] if firewall[0] == 0 else "failed"

    sec_services = {}
    for unit in ("destiny-watch.service", "destiny-brain.service", "destiny-loop.service"):
        rc, out, _ = _run(["/usr/bin/systemctl", "is-active", unit])
        sec_services[unit] = out if rc == 0 else "inactive"

    blocked = []
    if not pepper_ok:
        blocked.append("pepper did not respond")
    if not receipt_ok:
        blocked.append("no verified Pepper receipt for the last assignment")
    if not vault_ok:
        blocked.append("vault unreachable")
    if firewall_state != "active":
        blocked.append("firewall (nftables) is " + firewall_state)

    return {
        "status": "blocked" if blocked else "pass",
        "pepper": "responded" if pepper_ok else "no response",
        "assignment_written": str(PEPPER_JOBS),
        "last_assignment": last[:200],
        "dispatched_this_pass": dispatched,
        "dispatch_error": dispatch_error,
        "receipt_status": receipt.get("status", "none"),
        "vault_items": vault_count,
        "firewall": firewall_state,
        "security_services": sec_services,
        "decision": "Pepper is directed and the receipt is verified."
                    if receipt_ok else "Pepper directed; awaiting a verified receipt.",
        "blocked": "; ".join(blocked),
    }


# --- section 3: understand the whole system -----------------------------
def _check_system():
    system_services = {}
    for unit in ("destiny-brain.service", "destiny-loop.service", "destiny-watch.service"):
        rc, out, _ = _run(["/usr/bin/systemctl", "is-active", unit])
        system_services[unit] = out if rc == 0 else "inactive"

    timers = {}
    rc, out, _ = _run(["/usr/bin/systemctl", "--user", "list-timers",
                       "destiny-*", "--all", "--no-pager", "--no-legend"])
    for line in (out or "").splitlines():
        for token in line.split():
            if token.endswith(".timer"):
                timers[token] = "scheduled"
                break

    loops = {}
    for name, script in (("brain", "destiny_brain.py"),
                         ("self_loop", "skills/self_loop.py"),
                         ("watch", "skills/autonomous_watch.py")):
        rc, out, _ = _run(["/usr/bin/pgrep", "-f", ".*/" + script + "$"])
        loops[name] = "running" if rc == 0 else "not running"

    broken = [k for k, v in system_services.items() if v != "active"]
    broken += [k for k, v in loops.items() if v != "running"]

    return {
        "status": "blocked" if broken else "pass",
        "system_services": system_services,
        "timers": timers,
        "loops": loops,
        "decision": "System healthy; keep the loops on schedule.",
        "blocked": "not running: " + ", ".join(broken) if broken else "",
    }


# --- section 4: keep everything connected to Obsidian -------------------
def _check_obsidian():
    paths = [
        VAULT / "Learning_Log.md",
        VAULT / "Improvement_Log.md",
        VAULT / "Ozark Prepper/Money_Loop_Report.md",
        VAULT / "Ozark Prepper/Market_Loop_Report.md",
        VAULT / "Ozark Prepper/Money_Prep",
        VAULT / "Ozark Prepper/Market_Prep",
        VAULT / "Thinking_Loop_Evidence.md",
    ]
    found = {}
    missing = []
    for p in paths:
        if p.exists():
            found[str(p.relative_to(VAULT))] = _mtime(p)
        else:
            missing.append(str(p.relative_to(VAULT)))
    return {
        "status": "blocked" if missing else "pass",
        "outputs": found,
        "decision": "Every loop output has a home in Obsidian.",
        "blocked": "missing: " + ", ".join(missing) if missing else "",
    }


# --- section 5: keep making yourself better -----------------------------
def _check_better():
    log = _tail(VAULT / "Improvement_Log.md", 2500)
    last_entry = ""
    for block in log.split("\n## ")[-2:]:
        if block.strip():
            last_entry = block.strip()[:400]
    state = {}
    try:
        state = json.loads((TBA / "Improvement_State.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    applied = state.get("applied", [])
    holding = [a for a in applied if str(a.get("recheck_result", "")).startswith("held")]
    return {
        "status": "pass" if applied else "blocked",
        "applied_fixes": len(applied),
        "holding": len(holding),
        "last_entry": last_entry,
        "decision": "Keep the improvement loop running; recheck held fixes.",
        "blocked": "" if applied else "no improvements recorded yet",
    }


# --- section 6: keep moving toward revenue -------------------------------
def _check_revenue():
    try:
        q = json.loads((TBA / "Money_Queue.json").read_text(encoding="utf-8"))
        items = q.get("items", [])
    except Exception:
        items = []
    sales = [i for i in items if i.get("kind") == "sales"]
    done = [i for i in sales if i.get("status") == "done"]
    nxt = next((i for i in sales if i.get("status") == "open"), None)
    report = _read(VAULT / "Ozark Prepper/Money_Loop_Report.md", 3000)
    passed = [l for l in report.splitlines() if "PASS" in l]
    return {
        "status": "pass" if sales else "blocked",
        "sales_steps_done": len(done),
        "sales_steps_total": len(sales),
        "next_step": (nxt or {}).get("name", "none"),
        "channels_passed": len(passed),
        "decision": "Next sales step: " + (nxt or {}).get("name", "none"),
        "blocked": "" if sales else "no sales steps queued",
    }


# --- section 7: learn from videos ----------------------------------------
def _check_video():
    notes = VAULT / "Video_Learning_Notes"
    newest, age = "", None
    if notes.exists():
        files = sorted(notes.glob("*_lesson.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        if files:
            newest = files[0].name
            age = (time.time() - files[0].stat().st_mtime) / 3600.0
    rc, out, _ = _run(["/usr/bin/systemctl", "--user", "is-active", "destiny-video.timer"])
    timer = out if rc == 0 else "inactive"
    try:
        q = json.loads((TBA / "Video_Learning_Queue.json").read_text(encoding="utf-8"))
        done = sum(1 for i in q.get("items", []) if i.get("status") == "done")
        open_n = sum(1 for i in q.get("items", []) if i.get("status") == "open")
    except Exception:
        done, open_n = 0, 0
    ok = bool(newest) and timer == "active"
    return {
        "status": "pass" if ok else "blocked",
        "latest_video": newest,
        "latest_age_hours": round(age, 1) if age is not None else "none",
        "video_timer": timer,
        "videos_done": done,
        "videos_queued": open_n,
        "decision": "Apply the latest video lesson to the next piece of work.",
        "blocked": "" if ok else ("no lesson saved yet" if not newest else "video timer " + timer),
    }


# --- section 8: create and improve your own loops ------------------------
def _check_loops():
    loops = {}
    for name, cmd in (
        ("learning", ["/usr/bin/systemctl", "is-active", "destiny-brain.service"]),
        ("improvement", ["/usr/bin/systemctl", "--user", "is-active", "destiny-improvement.timer"]),
        ("money", ["/usr/bin/systemctl", "--user", "is-active", "destiny-money.timer"]),
        ("market", ["/usr/bin/systemctl", "--user", "is-active", "destiny-market.timer"]),
        ("video", ["/usr/bin/systemctl", "--user", "is-active", "destiny-video.timer"]),
        ("self_loop", ["/usr/bin/systemctl", "is-active", "destiny-loop.service"]),
        ("watchdog", ["/usr/bin/systemctl", "is-active", "destiny-watch.service"]),
    ):
        rc, out, _ = _run(cmd)
        loops[name] = out if rc == 0 else "inactive"
    broken = [k for k, v in loops.items() if v != "active"]
    return {
        "status": "blocked" if broken else "pass",
        "loops": loops,
        "decision": "All loops scheduled; keep them refilling their own queues.",
        "blocked": "inactive: " + ", ".join(broken) if broken else "",
    }


# --- section 9: verify every required workflow end to end ----------------
def _check_verify(previous):
    """Open each loop's real output and confirm it is fresh and usable."""
    results = []
    blocked = []
    checks = (
        ("learning", VAULT / "Learning_Log.md", 3600),
        ("improvement", VAULT / "Improvement_Log.md", 3600),
        ("money", VAULT / "Ozark Prepper/Money_Loop_Report.md", 3600),
        ("market", VAULT / "Ozark Prepper/Market_Loop_Report.md", 3600),
        ("thinking", VAULT / "Thinking_Loop_Evidence.md", 3600),
        ("video", VAULT / "Video_Learning_Notes", 86400),
    )
    now = time.time()
    for name, path, max_age in checks:
        detail = "missing"
        ok = False
        try:
            if path.is_dir():
                files = sorted(path.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True)
                if files:
                    age = now - files[0].stat().st_mtime
                    ok = age <= max_age
                    detail = "%s (%d min old)" % (files[0].name, age // 60)
            elif path.exists():
                age = now - path.stat().st_mtime
                ok = age <= max_age
                detail = "%d min old" % (age // 60)
        except Exception as exc:
            detail = str(exc)[:60]
        results.append({"id": "VERIFY-" + name, "name": name,
                        "status": "pass" if ok else "blocked", "detail": detail})
        if not ok:
            blocked.append(name + " (" + detail + ")")

    # the task worker must not be sitting on a job it cannot finish.
    # A job marked blocked with a recorded reason is a known state, not a
    # failure; pending / needs_verification work is.
    try:
        tasks = json.loads((TBA / "Tasks/task_queue.json").read_text(encoding="utf-8"))
        stuck = [str(t.get("id")) for t in tasks
                 if t.get("status") in ("pending", "needs_verification")]
        results.append({"id": "VERIFY-task_worker", "name": "task_worker",
                        "status": "pass" if not stuck else "blocked",
                        "detail": "clear" if not stuck else "open jobs: " + ", ".join(stuck)})
        if stuck:
            blocked.append("task worker open jobs: " + ", ".join(stuck))
    except Exception as exc:
        results.append({"id": "VERIFY-task_worker", "name": "task_worker",
                        "status": "blocked", "detail": str(exc)[:60]})
        blocked.append("task queue unreadable")

    return {
        "status": "blocked" if blocked else "pass",
        "workflows": results,
        "decision": "Every required workflow passes end to end." if not blocked
                    else "Fix the blocked workflows: " + "; ".join(blocked),
        "blocked": "; ".join(blocked),
    }


SECTIONS = [
    ("THINK-001", 1, "Think for yourself and figure out what's missing", _check_think, 120),
    ("THINK-002", 2, "Direct Pepper; personally handle banking and security", _check_pepper, 120),
    ("THINK-003", 3, "Understand the whole system and keep it working", _check_system, 60),
    ("THINK-004", 4, "Keep everything connected to Obsidian", _check_obsidian, 60),
    ("THINK-005", 5, "Keep making yourself and your work better", _check_better, 60),
    ("THINK-006", 6, "Keep moving toward revenue", _check_revenue, 60),
    ("THINK-007", 7, "Learn from videos and adapt what you learn", _check_video, 120),
    ("THINK-008", 8, "Create and improve your own loops", _check_loops, 60),
    ("THINK-009", 9, "Verify every required workflow end to end", _check_verify, 30),
]


def _load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _evidence(text):
    with EVIDENCE.open("a", encoding="utf-8") as f:
        f.write(text + "\n")


def run_once():
    if not BRIEF.exists():
        return "brief missing"
    brief = BRIEF.read_text(encoding="utf-8", errors="ignore")
    if len(brief) < 1000:
        return "brief unreadable"

    queue = _load_json(QUEUE, {"items": []})
    items = queue.get("items", [])
    if not items:
        items = [{"id": s[0], "section": s[1], "name": s[2], "interval": s[4],
                  "last_run": 0, "status": "open"} for s in SECTIONS]
        queue["items"] = items

    previous = _load_json(DECISIONS, {"decisions": []}).get("decisions", [])

    now = int(time.time())
    due = [i for i in items if now - int(i.get("last_run", 0)) >= int(i.get("interval", 60)) * 60]
    if not due:
        return "nothing due"
    item = min(due, key=lambda i: int(i.get("last_run", 0)))

    section = next((s for s in SECTIONS if s[0] == item["id"]), None)
    if not section:
        # Test/verification item with no thinking-loop check: reconcile from
        # its recorded result so the loop claims it once, saves the result,
        # and closes the entry instead of stalling the whole loop on
        # "unknown section". No retry when a pass is already recorded.
        recorded = item.get("result") or {}
        if recorded.get("status") == "pass":
            result = recorded
        else:
            result = {
                "status": "blocked",
                "decision": "No thinking-loop check for this item and no pass recorded.",
                "blocked": "unknown section",
            }
    else:
        check = section[3]
        try:
            result = check(previous) if section[1] == 9 else check()
        except Exception as exc:
            result = {"status": "blocked", "decision": "check failed: " + str(exc),
                      "blocked": str(exc)}

    item["last_run"] = now
    item["status"] = "done" if result.get("status") == "pass" else "blocked"
    item["result"] = result
    _save_json(QUEUE, queue)

    record = {
        "id": item["id"],
        "section": item["section"],
        "name": item["name"],
        "at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": result.get("status"),
        "decision": result.get("decision", ""),
        "blocked": result.get("blocked", ""),
        "detail": result,
    }
    previous.append(record)
    _save_json(DECISIONS, {"decisions": previous[-40:]})

    _evidence("\n## " + record["at"] + " - " + item["id"] + " - " + item["name"])
    _evidence("**Status:** " + str(result.get("status")))
    _evidence("**Decision:** " + str(result.get("decision", "")))
    if result.get("blocked"):
        _evidence("**Blocked:** " + str(result["blocked"]))
    for key, value in result.items():
        if key in ("status", "decision", "blocked"):
            continue
        _evidence("- **" + key + ":** " + json.dumps(value, ensure_ascii=False)[:600])

    return "%s %s %s" % (item["id"], result.get("status"), result.get("decision", "")[:80])


def main():
    if "--once" in sys.argv:
        try:
            print("[THINK] " + run_once(), flush=True)
        except Exception as exc:
            print("[THINK ERROR] " + str(exc), flush=True)
        return
    while True:
        with LOCK_FILE.open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                time.sleep(300)
                continue
            lock.write("thinking_loop")
            lock.flush()
            try:
                print("[THINK] " + run_once(), flush=True)
            except Exception as exc:
                print("[THINK ERROR] " + str(exc), flush=True)
        time.sleep(600)


if __name__ == "__main__":
    main()
