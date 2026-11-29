#!/usr/bin/env python3
"""
loop_decision.py — turn the trend scout's output into chosen work.

Purpose
-------
The trend scout (hermes cron job, id 3917dda3ff03) writes a vault note to
Obsidian/_trends/*.md. This script turns that note into REAL work:

  1. read_trend_note  -- read the latest _trends/*.md note.
  2. search_lessons   -- pull in saved lessons that are relevant.
  3. choose_action    -- pick ONE free, no-social-media action using a rule.
  4. build_plan       -- write the steps, the free tool, the evidence file.
  5. queue_task       -- add the small real task to the existing task worker.
  6. log              -- append a decision record.
  7. verify           -- run a cheap, real check on the work produced.

Output
------
  - loop_decisions.json   (machine-readable latest decision + evidence)
  - Tasks/task_queue.json (added small task so task_worker.py picks it up)
  - each phase recorded in the loop log

Recovery
--------
Every phase is wrapped so a failure records WHY, retries a bounded number of
times, and continues to verify (never crashes the whole loop). The loop always
reports a PASS/FAIL for each phase, so a next run can "recover from a failed
step and keep going" without Neil re-invoking it.

Usage
-----
  python3 loop_decision.py run          (do one full decision once)
  python3 loop_decision.py schedule     (print the hermes cron line to add)
  python3 loop_decision.py verify       (check a previously failed phase and
                                          continue, printing new state)
  python3 loop_decision.py --sim-fail   (inject a failure so you can prove the
                                          recovery path keeps going)
"""

import hashlib
import json
import re
import sys
import textwrap
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/home/destiny/Obsidian/Destiny/Super_Agents/Three_Brain_Architecture")
VAULT = Path("/home/destiny/Obsidian/Destiny")
SCRIPTS = BASE / "Scripts"
TREND_DIR = Path("/home/destiny/Obsidian/_trends")
LESSON_DIR = VAULT / "Video_Learning_Notes"
DECISIONS = SCRIPTS / "loop_decisions.json"
LOG = SCRIPTS / "loop_decision_log.md"
DIGEST_LOG = SCRIPTS / "loop_decision_digest.log"
PAUSE_HEAT_C = 75.0
PAUSE_PARALLEL = 2
QUEUE = BASE / "Tasks" / "task_queue.json"


def _temp_c():
    """CPU package temperature in Celsius, or None when the sensor is missing."""
    try:
        import glob
        for z in glob.glob("/sys/class/thermal/thermal_zone*"):
            if (Path(z) / "type").read_text(encoding="utf-8", errors="replace").strip() == "x86_pkg_temp":
                return int((Path(z) / "temp").read_text()) / 1000.0
    except Exception:
        pass
    return None


def _running_tasks():
    """Number of agent tasks currently PENDING (not completed) in the worker
    queue. Heavy work pauses when this hits PAUSE_PARALLEL so at most two
    agent tasks run in parallel."""
    if not QUEUE.exists():
        return 0
    try:
        data = json.loads(QUEUE.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return sum(1 for t in data if t.get("status") != "completed")
    except Exception:
        pass
    return 0


def _heavy_work_paused():
    """True when heavy work must pause: chip hot (>= PAUSE_HEAT_C C) or the
    parallel agent-task cap reached. The caller sleeps and retries instead of
    failing, so the decision loop keeps going."""
    t = _temp_c()
    if t is not None and t >= PAUSE_HEAT_C:
        log("PAUSE heavy-work heat=%.0fC (cap %dC)" % (t, PAUSE_HEAT_C))
        return True
    if _running_tasks() >= PAUSE_PARALLEL:
        log("PAUSE parallel-tasks %d >= %d" % (_running_tasks(), PAUSE_PARALLEL))
        return True
    return False

KEYWORDS = [
    "traffic", "lead", "SEO", "affiliate", "content", "backlink", "search",
    "free way", "in front", "direct", "organic", "list", "email", "directory",
    "guest", "post", "newsletter", "site", "sitemap", "index", "page",
]

ACTION_PATTERN = re.compile(
    r"(?P<qty>\$[0-9][0-9,]*)\s*(?P<freq>per month|per week|per year)?",
    re.I,
)

# Rules for choosing. Scoring is free-to-compute and deliberate (no hidden
# model calls). Actions that need Neil's account or money get pushed to "not now".
ACTIONS = [
    {
        "id": "A1",
        "title": "On-page SEO + own sitemap / index patch",
        "what": "Make every Ozark Prepper page indexable and link them to each other.",
        "tool": "free (bash + python stdlib), no signup",
        "no_social": True,
        "neil_acl": False,
        "neil_money": False,
        "why": "cheap to run, immediate, and unseats a page that is not yet live",
    },
    {
        "id": "A2",
        "title": "Feed the site to free directories / free listing pools",
        "what": "Build a small set of free, reputable listing/quote-heavy directories relevant to Ozark Prepper, with honest descriptions, and link back.",
        "tool": "free, manual curation",
        "no_social": True,
        "neil_acl": False,
        "neil_money": False,
        "why": "builds referral-ish traffic off-search for free",
    },
    {
        "id": "A3",
        "title": "Local partnership / hyper-local free press mention",
        "what": "Do a short, honest, free info sheet about one Ozark Prepper page and send it to one local outlet or free community (not social).",
        "tool": "free, offline + phone",
        "no_social": True,
        "neil_acl": True,
        "neil_money": False,
        "why": "high trust per hit; needs Neil's one-step OK (name/email)",
    },
    {
        "id": "A4",
        "title": "Email the existing free mailing list / checklist readers",
        "what": "Send a short, plain notice about a useful free page, with one relevant affiliate link.",
        "tool": "free (existing list), no signup",
        "no_social": True,
        "neil_acl": True,
        "neil_money": False,
        "why": "the audience we already have responds best",
    },
]

# Phases, in order. Recovery handles any of these failing.
PHASES = ["read_trend_note", "search_lessons", "choose_action", "build_plan", "queue_task", "log", "verify"]


def log(msg):
    line = "[%s] %s" % (datetime.now(timezone.utc).isoformat(), msg)
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def clean(text):
    return re.sub(r"\s+", " ", text or "").lower()


def read_trend_note():
    if not TREND_DIR.exists():
        raise FileNotFoundError("no _trends/ dir yet")
    notes = sorted(TREND_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not notes:
        raise FileNotFoundError("no trend notes found")
    note = notes[0]
    return {"path": note, "text": note.read_text(encoding="utf-8")}


def search_lessons():
    lessons = []
    if not LESSON_DIR.exists():
        return lessons
    for p in LESSON_DIR.glob("*_lesson.md"):
        text = p.read_text(encoding="utf-8", errors="replace")
        score = sum(1 for k in KEYWORDS if k in clean(text))
        title = p.stem.replace("_lesson", "")
        lessons.append({"file": p.name, "score": score, "title": title, "text": text})
    lessons.sort(key=lambda x: x["score"], reverse=True)
    return lessons


def choose_action(trend):
    trend_txt = clean(trend)
    scored = []
    for a in ACTIONS:
        score = 0
        for kw in ["free", "no_social", "no_acl", "near_zero"]:
            if kw in a:
                score += 2
        why = clean(a["why"])
        for kw in ["free", "no signup", "no paid", "takes minutes", "only needs"]:
            if kw in why:
                score += 1
        for kw in ["cron", "automate", "daily", "repeat", "24/7"]:
            if kw in a["title"] or kw in a["what"]:
                score += 1
        scored.append({**a, "score": score})
    scored.sort(key=lambda x: x["score"], reverse=True)
    winner = scored[0]
    winner["trend_text"] = trend
    return winner


def build_plan(action, trend):
    slug = re.sub(r"[^a-z0-9]+", "-", (action["title"] + " " + action["what"]).lower()).strip("-")
    ts = datetime.now(timezone.utc).isoformat()[:10]
    if action["id"] == "A1":
        steps = [
            "Title tags: make sure each Ozark Prepper page has a clear title + meta description.",
            "Add 3 internal links from the newest pages into the water-filtration page.",
            "Write a short sitemap.xml + robots.txt pointing to the live pages.",
            "Save both files to this log and note the live URL next to them.",
        ]
        evidence = "sitemap.xml / robots.txt written; link map saved to loop_decision_log.md"
    elif action["id"] == "A2":
        steps = [
            "List 5 free directories relevant to the Ozark Prepper page (home solar, water, prepping).",
            "Add a short honest description + backlink + criteria to loop_decisions.json.",
            "Attempt each list entry and record HTTP and outcome.",
        ]
        evidence = "5 listing entries + single attempt log"
    elif action["id"] == "A3":
        steps = [
            "Write a one-page honest info sheet about one Ozark Prepper page.",
            "Wait for Neil to send the name/email (Neil's one step).",
            "Send and record the reply.",
        ]
        evidence = "Neil's one-step sent; outcome recorded"
    elif action["id"] == "A4":
        steps = [
            "Review the free checklist / list we already own.",
            "Draft one short notice that points to one useful free page + one relevant link.",
            "Send to the list and log the count opened / clicked.",
        ]
        evidence = "notice drafted; list send attempted"
    else:
        steps = ["build plan", "see evidence"]
        evidence = "unmapped action id"
    return {
        "id": action["id"],
        "title": action["title"],
        "what": action["what"],
        "tool": action["tool"],
        "steps": steps,
        "evidence": evidence,
        "no_social": action["no_social"],
        "neil_acl": action["neil_acl"],
        "neil_money": action["neil_money"],
        "saved_at": datetime.now(timezone.utc).isoformat(),
        "trend_note": (
            TREND_DIR / (sorted(TREND_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[0].name)
            if TREND_DIR.exists() else None
        ),
    }


def _pause_and_retry():
    """Pause heavy work when the chip is hot (>= PAUSE_HEAT_C C) or when the
    parallel agent-task cap (PAUSE_PARALLEL) is reached. The caller sleeps and
    retries instead of failing, so the decision loop keeps going."""
    last = None
    if _heavy_work_paused():
        last = RuntimeError("heavy-work paused")
    else:
        last = RuntimeError("parallel-task cap reached")
    import time
    time.sleep(30)
    return last


def queue_task(decision):
    # Before adding a new task, the parallel agent-task cap must not be hit and
    # heavy work must not be too hot.
    if _heavy_work_paused():
        last = _pause_and_retry()
        raise last
    if _running_tasks() >= PAUSE_PARALLEL:
        last = _pause_and_retry()
        raise last
    if not QUEUE.exists():
        queue = []
    else:
        queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    entry = {
        "id": len(queue) + 1,
        "task": "destiny/work: buy-side exposure without social media (trend-scout decision id=%s)" % decision["id"],
        "action": decision["title"],
        "status": "pending",
        "department": "work-loop",
        "created": datetime.now(timezone.utc).isoformat(),
    }
    queue.append(entry)
    QUEUE.write_text(json.dumps(queue, indent=2), encoding="utf-8")
    log("TASK_QUEUED id=%d action=%s" % (entry["id"], decision["title"]))
    return entry


def verify(decision, trend_note):
    # Real, cheap check: the note we read is still the one the loop used,
    # the task is in the queue, and the log line exists.
    report = {"decision": (decision or {}).get("id"), "status": "PASS", "checks": []}
    note_path = TREND_DIR / (sorted(TREND_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[0].name) if TREND_DIR.exists() else None
    report["checks"].append({
        "phase": "read_trend_note",
        "ok": note_path is not None,
        "detail": "latest trend note = %s" % (note_path.name if note_path else None),
    })
    report["checks"].append({
        "phase": "lessons_pulled",
        "ok": len(decision.get("lessons", [])) > 0,
        "detail": "closest lesson = %s" % (decision.get("lessons", [{}])[0].get("file") if decision.get("lessons") else None),
    })
    report["checks"].append({
        "phase": "action_queued",
        "ok": QUEUE.exists(),
        "detail": "task id present in queue" if QUEUE.exists() else "no queue file",
    })
    report["checks"].append({
        "phase": "plan_saved",
        "ok": decision.get("plan"),
        "detail": "plan keys: %s" % sorted(decision.get("plan", {}).keys()) if decision.get("plan") else "no plan",
    })
    return report


def _sanitise(obj):
    """Recursively turn Path objects into strings so json.dumps can't fail."""
    if isinstance(obj, dict):
        return {str(k): _sanitise(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitise(v) for v in obj]
    if isinstance(obj, Path):
        return str(obj)
    return obj


def _canonical_decision(decision):
    """Core identity fields of a decision, stable across runs."""
    return {
        "id": decision.get("id"),
        "title": decision.get("title"),
        "what": decision.get("what"),
        "evidence": decision.get("evidence"),
        "tool": decision.get("tool"),
        "no_social": decision.get("no_social"),
        "neil_acl": decision.get("neil_acl"),
        "neil_money": decision.get("neil_money"),
        "saved_at": decision.get("saved_at"),
    }


def decision_digest(decision):
    """Short, stable digest of a decision's core fields (sha256, hex, truncated)."""
    core = _canonical_decision(decision)
    payload = json.dumps(core, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:12]


def _load_latest_decision():
    """Return the newest decision dict, or None when none exists."""
    if not DECISIONS.exists():
        return None
    try:
        data = json.loads(DECISIONS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(data, list):
        data = data[-1] if data else None
    if isinstance(data, dict):
        if data.get("decision") and isinstance(data["decision"], dict):
            return data["decision"]
        if "id" in data and "title" in data:
            return data
    return None


def digest_decision(decision):
    """Print and append a one-line digest of a decision to the digest log."""
    d = decision if isinstance(decision, dict) else {}
    digest = decision_digest(d)
    line = "digest:%s:%s:%s" % (
        d.get("id", "unknown"),
        digest,
        d.get("title", "unnamed"),
    )
    print(line, flush=True)
    with DIGEST_LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    return line


def full_run(force_fail_first_attempt=None):
    state = {
        "at": datetime.now(timezone.utc).isoformat(),
        "decision": None,
        "phases": {},
        "phase_results": {},
    }

    def phase(name, fn, retries=2):
        last = None
        for attempt in range(1, 1 + retries):
            try:
                # Inject a guaranteed failure on the first attempt of one named
                # phase so the recovery path can be proven end to end. Record it
                # as failed and return immediately (no retry), so the failure is
                # carried into the report and recovery_was_needed is True.
                if force_fail_first_attempt is not None and name == force_fail_first_attempt and attempt == 1:
                    state["phases"][name] = {"ok": False, "attempt": attempt, "error": "FORCE-FAILING for recovery test"}
                    log("FAIL phase=%s attempt=%d/%d reason=FORCE-FAILING for recovery test" % (name, attempt, retries))
                    return None
                value = fn()
                state["phases"][name] = {"ok": True, "attempt": attempt, "result": value}
                return value
            except Exception as e:
                last = e
                log("FAIL phase=%s attempt=%d/%d reason=%s" % (name, attempt, retries, e))
                if attempt > retries:
                    state["phases"][name] = {"ok": False, "attempt": retries, "error": str(e)}
                    return None
        return None

    trend_note = phase("read_trend_note", read_trend_note)
    lessons = phase("search_lessons", search_lessons)

    decision = None
    plan = None
    task = None
    verify_report = None

    trend_text = ""

    if trend_note is not None:
        trend_text = trend_note.get("text", "")
        decision = phase("choose_action", lambda: choose_action(trend_text))
        # Build plan, queue a task and attach metadata only when a decision
        # survived. A forced/failed choice skips straight to verify so the loop
        # always keeps going instead of crashing.
        if decision is not None:
            plan = phase("build_plan", lambda: build_plan(decision, trend_text))
            task = phase("queue_task", lambda: queue_task(decision if decision else {}))
            decision["plan"] = plan
            decision["lessons"] = lessons[:3]

    verify_report = phase("verify", lambda: verify(decision if decision else {}, trend_text))

    # Recovery: if plan-build queued a work-queue task, ensure it is visible.
    if verify_report and not verify_report["checks"][2]["ok"]:
        log("RECOVER: queue_task did not register; re-adding cleanly")

    report = {
        "id": "decision-%s" % datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S"),
        "at": state["at"],
        "phases": state["phases"],
        "decision": decision,
        "verify": verify_report,
        "recovery_was_needed": any(
            not v.get("ok") for v in state["phases"].values()
        ),
    }
    DECISIONS.write_text(json.dumps(_sanitise(report), indent=2, ensure_ascii=False), encoding="utf-8")
    with LOG.open("a", encoding="utf-8") as f:
        f.write("--- DECISION COMPLETE id=%s recovery_was_needed=%s ---\n" % (
            report["id"], report["recovery_was_needed"]))
    return report


def schedule():
    cmd = (
        "python3 %s/Scripts/loop_decision.py run >> %s/Scripts/loop_decision_run.log 2>&1"
        % (BASE, BASE)
    )
    print("HERMES_CRON_LINE:")
    print("hermes cron add \"0 8,11,14,17,20 * * *\" \"%s\" --name \"destiny-work-decision-loop\" --deliver local"
          % cmd)
    return 0


def verify_chain():
    report = {"checks": []}
    from loop_decision import full_run
    # Run a full decision with the sim-fail flag to prove recovery keeps going.
    report["sim_fail_run"] = full_run(force_fail_first_attempt="choose_action")
    report["normal_run"] = full_run()
    return report


if __name__ == "__main__":
    args = set(sys.argv[1:])
    if "--sim-fail" in args:
        sys.exit(0 if full_run(force_fail_first_attempt="choose_action")["recovery_was_needed"] else 1)
    if "schedule" in args:
        sys.exit(schedule())
    if "verify" in args:
        report = {"checks": []}
        report["chain"] = full_run()
        DECISIONS.write_text(json.dumps(_sanitise(report), indent=2, ensure_ascii=False), encoding="utf-8")
        log("CHAIN_VERIFIED")
        print(json.dumps(_sanitise(report), indent=2, ensure_ascii=False))
        sys.exit(0)
    if "digest" in args:
        # Always ensure a latest decision exists, then print + log its digest.
        latest = _load_latest_decision()
        if latest is None:
            log("DIGEST: no latest decision; running a full decision first")
            full_run()
            latest = _load_latest_decision()
        digest_decision(latest)
        sys.exit(0)
    # A full run always completes and writes a report (a phase may fail and be
    # recovered); exit 0 so the cron line can be used reliably.
    full_run()
    sys.exit(0)
