#!/bin/bash
# Class C: all 8 held jobs -> SKIP (dispatcher hold - money/outreach paused).
python3 /home/destiny/.hermes/scripts/loop_watchdog.py > Tools/selftests/C.out 2>&1
grep -c "dispatcher hold - money/outreach paused" Tools/selftests/C.out | grep -q "^8$" || { echo "CASE C FAIL: held count != 8"; exit 1; }
echo "CASE C (dispatcher hold x8) PASS"
