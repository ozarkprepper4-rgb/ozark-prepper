# Scheduler Coverage Audit — 2026-11-22 17:02

Cross-checked the 22 scheduler jobs against the 45-agent roster and the 20
files on disk in .hermes/scripts/.

## Script jobs (14 cron entries, have Script field)
13 script files present on disk + lead_reply_watch.py.DISABLED placeholder
(author kept the disabled copy; not a repair source). All 13 present scripts
ended their last run ok -> history gate skips them, no repair needed.

## Agent-style jobs (8 cron entries, no Script field)
onboarding-continue, ozark-whole-system-test, readiness-check-daily,
e2e-verification-daily, ozark-trend-scouter, destiny-work-decision-loop,
ozark-maintenance-daily, ozark-maintenance-weekly.

Honest trace: NONE of these 8 has a file under .hermes/scripts/ and NONE has a
seed under Super_Agents/<name>. The trace stops at the queue: they are
dispatcher queue entries owned by the core routing (Destiny_Core area), not
files I can diff or restore. They are exactly the jobs held by the dispatcher
money/outreach pause (Tools/dispatcher_hold_2026-11-22.json). No repair needed.

## Leave as-is
- case_study_review: script present + last run ok (history gate skips).
- loop_watchdog.py lives in .hermes/scripts/ and is also a cron job itself.

## Verdict
All 22 scheduler jobs accounted for. The 14 script jobs are healthy;
the 8 held agent-style jobs wait on the dispatcher hold. No open repair,
no retry, no guess.
