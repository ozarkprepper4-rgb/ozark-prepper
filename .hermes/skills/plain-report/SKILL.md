---
name: plain-report
description: Report what you actually saw and did in short plain words, with real command output. Used at the end of every job.
---

# Plain Report Skill

## Rule
Report only what you actually saw and did. Short. Plain. One thing per line.
Do not guess at numbers and do not add results you did not see.

## Steps
1. What I did, in a few words.
2. The exact command I ran.
3. The real output — numbers, exit codes, files created.
4. Done only when the checks passed. If anything failed, say so plainly and
   move on to the next useful thing.

## Test
Run the same command the skill ran, show the real output, exit code 0 for
success. If a check fails, do not say done.

## Example (what a report looks like)
- Ran: python3 tools/loop_watchdog.py
- Result: 22 jobs checked, 8 SKIP (dispatcher hold), all evidence recorded
- Done: yes, rc=0
