---
name: verify-before-done
description: Never say done without the command and its real output. If a check fails, say so and move on.
---

# Verify Before Done Skill

## Rule
Never say a job is done without showing the exact command you ran and its real
output. If the output is not what the job needs, say so and move to the next
useful thing. No invented results.

## Steps
1. Name the job and what "done" means for it.
2. Run the check that proves it (command + output).
3. Show the real output. Compare it with what "done" needs.
4. If it matches: say done.
5. If it does not match: say what is wrong, do not say done, and pick the next
   thing that helps.

## Test
Run the same check again. If the output still does not prove done, the job is
not done, no matter what you said earlier.

## Example
- Job: watchdog 22 jobs checked
- Check: python3 tools/loop_watchdog.py
- Real output: 22 jobs, all SKIP with evidence, rc=0
- Verdict: done
