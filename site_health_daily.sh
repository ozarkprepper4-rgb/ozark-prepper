#!/bin/bash
# Daily Ozark Prepper site health check. Writes a dated report.
# No accounts, no spending. Safe by design.
OUTDIR="/home/destiny/Obsidian/Destiny/Ozark Prepper/Money_Prep"
mkdir -p "$OUTDIR"
python3 /home/destiny/Obsidian/Destiny/tools/site_health.py > "$OUTDIR/site_health_last.txt" 2>&1
echo "site health check run at $(date -u +%Y-%m-%dT%H:%MZ)" >> "$OUTDIR/site_health_history.log"
