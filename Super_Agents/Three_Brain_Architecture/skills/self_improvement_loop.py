#!/usr/bin/env python3
"""self_improvement_loop - Destiny's improvement loop.

Picks a recurring failure from the machine's own logs, finds the step
that caused it, changes that step, tests the change in isolation before
applying it, and records the before-and-after result and where the fix
lives. The next pass checks whether the failure came back.

Safe by design:
  - no spending, no public posts, no sending, no deleting
  - every change is a file edit through safe_self_edit (backup + syntax
    check) after the edited file compiles and passes an isolation test
  - if the step is already changed, the loop records it as already fixed
    and only watches for regression

State: Improvement_State.json   (applied fixes, baselines, rechecks)
Log:   Improvement_Log.md       (human-readable before/after record)
"""

import fcntl
import importlib.util
import json
import py_compile
import subprocess
import sys
import tempfile
import time
from pathlib import Path

VAULT = Path("/home/destiny/Obsidian/Destiny")
SKILLS = VAULT / "Super_Agents/Three_Brain_Architecture/skills"
STATE = VAULT / "Super_Agents/Three_Brain_Architecture/Improvement_State.json"
LOG = VAULT / "Improvement_Log.md"
WATCH_LOG = VAULT / "Autonomous_Watch_Log.md"
LOCK_FILE = Path("/tmp/destiny_model_busy.lock")

sys.path.insert(0, str(SKILLS))
import safe_self_edit  # noqa: E402

# --- the fix table ------------------------------------------------------
# Each entry: how to detect the failure, which step to change, the edits,
# an isolation test for the changed file, and how to recheck later.
FIXES = [
    {
        "id": "IMP-001",
        "name": "diagnose_and_fix parser fails on markdown-formatted model responses",
        "failure_signature": "broken_text_not_found",
        "detect": ["grep", "-c", "broken_text_not_found", str(WATCH_LOG)],
        "step_file": str(SKILLS / "diagnose_and_fix.py"),
        "step_description": "run() parsed the raw model response, so bold markers (**BROKEN:**) and code fences broke the split and produced broken_text_not_found / diagnosis_failed.",
        "edits": [
            {
                "old": '        return result["choices"][0]["message"]["content"].strip()\n\ndef run(file_path, problem_description):',
                "new": '        return result["choices"][0]["message"]["content"].strip()\n\nPLACEHOLDERS = {"", "none", "<exact broken line(s)>", "<corrected line(s)>", "n/a"}\n\ndef _normalize_response(text):\n    """Strip markdown fences and bold markers the local model adds."""\n    t = text.strip()\n    if "```" in t:\n        for part in t.split("```"):\n            if "BROKEN:" in part or "FIXED:" in part:\n                t = part\n                break\n    t = t.replace("**BROKEN:**", "BROKEN:").replace("**FIXED:**", "FIXED:")\n    t = t.replace("**BROKEN**", "BROKEN:").replace("**FIXED**", "FIXED:")\n    return t\n\ndef run(file_path, problem_description):',
            },
            {
                "old": '        response = _ask_model(prompt)\n\n        if "BROKEN:" not in response or "FIXED:" not in response:\n            return {\n                "status": "diagnosis_failed",\n                "attempt": attempt + 1,\n                "raw_response": response\n            }',
                "new": '        response = _normalize_response(_ask_model(prompt))\n\n        if "BROKEN:" not in response or "FIXED:" not in response:\n            low = response.lower()\n            if "nothing is wrong" in low or "no issue" in low or "no problem" in low:\n                return {"status": "no_issues", "attempt": attempt + 1}\n            return {\n                "status": "diagnosis_failed",\n                "attempt": attempt + 1,\n                "raw_response": response\n            }',
            },
            {
                "old": '        if broken not in code:\n            return {\n                "status": "broken_text_not_found",\n                "attempt": attempt + 1,\n                "attempted": broken\n            }',
                "new": '        if broken.lower() in PLACEHOLDERS or fixed.lower() in PLACEHOLDERS:\n            return {\n                "status": "no_issues",\n                "attempt": attempt + 1,\n                "detail": "model returned a placeholder instead of a real line"\n            }\n\n        if broken not in code:\n            return {\n                "status": "broken_text_not_found",\n                "attempt": attempt + 1,\n                "attempted": broken\n            }',
            },
        ],
        "isolation_test": {
            "command": [
                "/usr/bin/python3", "-c",
                "import importlib.util as u;"
                "s=u.spec_from_file_location('m','{path}');"
                "m=u.module_from_spec(s);s.loader.exec_module(m);"
                "t='```python\\n**BROKEN:**\\nfoo()\\n**FIXED:**\\nbar()\\n```';"
                "n=m._normalize_response(t);"
                "assert 'BROKEN:' in n and 'FIXED:' in n and '**' not in n and '```' not in n, n;"
                "print('ISOLATION OK')"
            ],
            "expect_contains": "ISOLATION OK",
        },
        "recheck": ["grep", "-c", "broken_text_not_found", str(WATCH_LOG)],
    },
    {
        "id": "IMP-002",
        "name": "watchdog spawned a duplicate self-loop outside systemd",
        "failure_signature": "skills/self_loop.py",
        "detect": ["pgrep", "-fc", "skills/self_loop.py"],
        "step_file": str(SKILLS / "autonomous_watch.py"),
        "step_description": "The old watchdog recovered a dead self-loop with subprocess.Popen, which could start a second copy that systemd did not own.",
        "edits": [],
        "already_fixed_check": ["grep", "-c", "SELF_LOOP_UNIT", str(SKILLS / "autonomous_watch.py")],
        "recheck": ["pgrep", "-fc", "skills/self_loop.py"],
    },
]


def _run(cmd, timeout=60):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return done.returncode, (done.stdout or "").strip(), (done.stderr or "").strip()
    except Exception as exc:
        return 127, "", str(exc)


def _load_state():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return {"applied": []}


def _save_state(state):
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def _log(text):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(text + "\n")


def _count(cmd):
    rc, out, err = _run(cmd)
    try:
        return int(out.strip().splitlines()[-1])
    except Exception:
        return 0


def _apply_with_isolation(fix):
    """Apply the edits to a temp copy, compile and test it, then apply for real."""
    path = Path(fix["step_file"])
    original = path.read_text(encoding="utf-8")
    candidate = original
    for edit in fix["edits"]:
        if edit["old"] not in candidate:
            return False, "old text not found: " + edit["old"][:80]
        candidate = candidate.replace(edit["old"], edit["new"], 1)

    # isolation: compile the candidate
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(candidate)
        tmp_path = tmp.name
    try:
        py_compile.compile(tmp_path, doraise=True)
    except py_compile.PyCompileError as exc:
        Path(tmp_path).unlink(missing_ok=True)
        return False, "candidate failed to compile: " + str(exc)

    # isolation: run the module-level test against the candidate
    test = fix.get("isolation_test")
    if test:
        cmd = [c.replace("{path}", tmp_path) for c in test["command"]]
        rc, out, err = _run(cmd, timeout=120)
        expect = test.get("expect_contains")
        Path(tmp_path).unlink(missing_ok=True)
        if expect and expect not in out:
            return False, "isolation test failed: " + (out or err)[:300]
    else:
        Path(tmp_path).unlink(missing_ok=True)

    # apply for real (safe_self_edit makes a backup and syntax-checks)
    for edit in fix["edits"]:
        result = safe_self_edit.edit(str(path), edit["old"], edit["new"],
                                     reason="improvement loop " + fix["id"])
        if result.get("status") != "success":
            return False, "edit failed: " + str(result)[:300]
    return True, "applied"


def run_once():
    state = _load_state()
    applied = {a["id"]: a for a in state.get("applied", [])}
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    lines = []

    for fix in FIXES:
        fid = fix["id"]
        if fid in applied:
            # recheck: did the failure come back?
            count = _count(fix["recheck"])
            baseline = applied[fid].get("baseline_count", 0)
            if count > baseline:
                result = "regressed (count %d > baseline %d)" % (count, baseline)
            else:
                result = "held (count %d, baseline %d)" % (count, baseline)
            applied[fid]["last_recheck"] = stamp
            applied[fid]["recheck_result"] = result
            lines.append("- " + fid + " " + fix["name"] + ": RECHECK " + result)
            continue

        # detect
        count = _count(fix["detect"])
        if count <= 0:
            lines.append("- " + fid + " " + fix["name"] + ": no failure detected, nothing to do")
            continue

        # already fixed by hand?
        already = fix.get("already_fixed_check")
        if already:
            rc, out, err = _run(already)
            if rc == 0 and out.strip() not in ("", "0"):
                applied[fid] = {
                    "id": fid,
                    "applied_at": stamp,
                    "before_count": count,
                    "baseline_count": count,
                    "after_count": count,
                    "fix_location": fix["step_file"],
                    "last_recheck": stamp,
                    "recheck_result": "already fixed before this pass; verified",
                }
                lines.append("- " + fid + " " + fix["name"] + ": ALREADY FIXED (verified, baseline %d)" % count)
                continue

        if not fix["edits"]:
            lines.append("- " + fid + " " + fix["name"] + ": failure detected (%d) but no automated fix recorded" % count)
            continue

        ok, note = _apply_with_isolation(fix)
        after = _count(fix["recheck"])
        applied[fid] = {
            "id": fid,
            "applied_at": stamp,
            "before_count": count,
            "baseline_count": after,
            "after_count": after,
            "fix_location": fix["step_file"],
            "last_recheck": stamp,
            "recheck_result": "fixed" if ok else "fix failed",
        }
        lines.append("- " + fid + " " + fix["name"] + ": before=%d after=%d %s (%s)"
                     % (count, after, "FIXED" if ok else "FAILED", note[:160]))

    state["applied"] = list(applied.values())
    _save_state(state)

    _log("\n## " + stamp + " - improvement loop pass")
    for line in lines:
        _log(line)
    return "; ".join(lines) if lines else "no work"


def main():
    if "--once" in sys.argv:
        try:
            print("[IMPROVE] " + run_once(), flush=True)
        except Exception as exc:
            print("[IMPROVE ERROR] " + str(exc), flush=True)
        return
    while True:
        with LOCK_FILE.open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                time.sleep(300)
                continue
            lock.write("self_improvement_loop")
            lock.flush()
            try:
                print("[IMPROVE] " + run_once(), flush=True)
            except Exception as exc:
                print("[IMPROVE ERROR] " + str(exc), flush=True)
                _log("\n## " + time.strftime("%Y-%m-%d %H:%M:%S") + " - ERROR " + str(exc))
        time.sleep(1800)


if __name__ == "__main__":
    main()
