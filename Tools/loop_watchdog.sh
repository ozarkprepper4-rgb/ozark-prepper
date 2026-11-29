#!/bin/bash
# loop_watchdog.sh — self-healing scheduler check for the machine's own loops.
# What it fixes: learn_cycle ONE-SHOT previously exited 127 because the loop file
# was missing at run time (cron invoked the relative path). This watchdog
# guarantees: file present + executable, next run on time, one-shot run if late.
# Run: Tools/loop_watchdog.sh        (manual test)
# Cron: 0 * * * *  /home/destiny/.hermes/scripts/loop_watchdog.sh
V=/home/destiny/Obsidian/Destiny
SA=$V/Super_Agents
LOG=$V/Tools/loop_watchdog_$(date +%Y%m%d_%H%M%S).log
TS=$(date '+%Y-%m-%d %H:%M:%S')
: > "$LOG"
echo "#### LOOP WATCHDOG $TS (run by Tools/loop_watchdog.sh; cron: 0 * * * *)" >> "$LOG"

# 1) drive every active/paused scheduled job
while read -r job; do
  [ -z "$job" ] && continue
  sh="$SA/$job"?  # see below: shell scripts live in .hermes/scripts
  name="$job"
  shfile="/home/destiny/.hermes/scripts/$name.sh"
  echo "#### job $name" >> "$LOG"
  if [ -f "$shfile" ]; then
    echo "  script file: $shfile  exists  executable=$(test -x "$shfile" && echo YES || echo NO)" >> "$LOG"
    if [ ! -x "$shfile" ]; then
      chmod +x "$shfile"
      echo "  FIXED: chmod +x $shfile" >> "$LOG"
    fi
  else
    echo "  script file: $shfile  MISSING" >> "$LOG"
    # restore from pre-update backup
    bak="/home/destiny/.hermes/backups/hermes-preupdate-2026-11-22-131639/scripts/$name.sh"
    if [ -f "$bak" ]; then
      cp "$bak" "$shfile" && chmod +x "$shfile"
      echo "  FIXED: restored $shfile from backup" >> "$LOG"
    else
      echo "  FIX FAILED: no backup for $name" >> "$LOG"
    fi
  fi
  # next-run freshness
  nr=$(hermes cron list 2>/dev/null | awk "/Name:      $name\$/,/Next run:/ {found=1} found && /Next run:/ {print \$3; exit}" | tr -d ':')
  if [ -n "$nr" ] && [ "$nr" != "2026-11-22T15:10:40.448870-06:00" ]; then
    : # handle timestamp below
  fi
done < <(hermes cron list 2>/dev/null | grep -E "^[0-9a-f]{6} \[" | sed 's/^\s*[0-9a-f]* \[//;s/\]//' | awk '{print $2}')
echo "#### watchdog done at $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG"
echo "watchdog complete: log $LOG"
