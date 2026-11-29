#!/bin/bash
# Class B: no run history -> SKIP (not verifiable), no guessing.
printf '  a1b2c3d4e5f6 [active]\n    Name:          test-unclear\n    Script:        some_script.sh\n    Next run:      2030-01-01T10:00:00-06:00\n    Last run:      (no record)\n' > Tools/selftests/cron_B.md
WATCHDOG_CRON_FILE=Tools/selftests/cron_B.md WATCHDOG_DRY_RUN=1 python3 /home/destiny/.hermes/scripts/loop_watchdog.py > Tools/selftests/B.out 2>&1
grep -q "SKIP (not verifiable)" Tools/selftests/B.out || { echo "CASE B FAIL"; cat Tools/selftests/B.out; exit 1; }
echo "CASE B (unclear) PASS"
