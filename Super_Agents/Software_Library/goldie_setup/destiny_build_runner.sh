#!/bin/bash
cd /home/destiny/Obsidian/Destiny/Software_Library/goldie_setup
while true; do
  if [ -f STOP ]; then sleep 60; continue; fi
  while pgrep -f "this is your standing missio[n]" >/dev/null; do sleep 15; done
  DISK=$(df / --output=pcent | tail -1 | tr -dc 0-9)
  if [ "$DISK" -gt 70 ]; then sleep 300; continue; fi
  start=$(date +%s)
  timeout 1800 hermes -z "$(cat build_loop.txt)" > build_loop_output.txt 2>&1
  rc=$?
  dur=$(( $(date +%s) - start ))
  if [ $rc -ne 0 ]; then sleep 120; else sleep 3; fi
done
