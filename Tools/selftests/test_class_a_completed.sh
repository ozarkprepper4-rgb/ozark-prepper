#!/bin/bash
# Class A: last run OK -> watchdog must SKIP (completed), never retry.
printf '  3da1020bfd8b [active]\n    Name:          test-completed\n    Script:        learn_seed.sh\n    Next run:      2030-01-01T10:00:00-06:00\n    Last run:      2026-11-22T15:12:00.000000-06:00  ok\n' > Tools/selftests/cron_A.md
WATCHDOG_CRON_FILE=Tools/selftests/cron_A.md WATCHDOG_DRY_RUN=1 python3 /home/destiny/.hermes/scripts/loop_watchdog.py > Tools/selftests/A.out 2>&1
grep -q "SKIP (completed)" Tools/selftests/A.out || { echo "CASE A FAIL"; cat Tools/selftests/A.out; exit 1; }
echo "CASE A (completed) PASS"
