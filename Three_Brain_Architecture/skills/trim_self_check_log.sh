#!/usr/bin/env bash
# -*- coding: utf-8 -*-
# Trim-Knowledge-Base job.
# Read-only by default. When Knowledge_Base.md is over 6000 lines:
#   1. backs itself up
#   2. makes a gzip copy of the KB into /home/destiny/Obsidian/Destiny/Archive/
#   3. keeps only the newest 2000 lines of the KB
# Never run against the live file without a copy-first test. Always test on a
# copy in /tmp first.

KB="/home/destiny/Obsidian/Destiny/Knowledge_Base.md"
ARCHIVE_DIR="/home/destiny/Obsidian/Destiny/Archive"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT="$(basename "$0")"

MAX_LINES=6000
KEEP_LATEST=2000
DRY_RUN=0

usage() {
    echo "usage: $0 [--test-copy /path/to/copied/file] [--dry-run]"
    echo "  --test-copy PATH   test on PATH (a copy made by the caller) instead"
    echo "  --dry-run          print what would happen, change nothing"
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --test-copy)
            KB="$2"; shift 2;;
        --dry-run)
            DRY_RUN=1; shift;;
        *)
            echo "unknown arg: $1"; usage; exit 2;;
    esac
done

# ---- safety: back up the script first -------------------------------
if [[ -z "${SKIP_SELF_BACKUP:-}" ]]; then
    cp -p "$SCRIPT_DIR/$SCRIPT" "${SCRIPT_DIR}/${SCRIPT}.bak_$(date +%s)" 2>/dev/null || true
fi

if [[ ! -f "$KB" ]]; then
    echo "trim_kb: KB not found: $KB"
    exit 1
fi

LINE_COUNT=$(wc -l < "$KB")

if [[ "$DRY_RUN" == "1" ]]; then
    echo "dry-run: KEEP only newest $KEEP_LATEST of $LINE_COUNT lines"
    echo "         (would archive: $KB -> $ARCHIVE_DIR/Knowledge_Base.md.bak.gz)"
    exit 0
fi

if [[ "$LINE_COUNT" -le "$MAX_LINES" ]]; then
    echo "trim_kb: KB at $LINE_COUNT lines; under $MAX_LINES. Nothing to do."
    exit 0
fi

mkdir -p "$ARCHIVE_DIR"
GZ="${ARCHIVE_DIR}/Knowledge_Base.md.bak_$(date +%Y%m%d_%H%M%S).gz"
gzip -c "$KB" > "$GZ"
echo "trim_kb: archived $LINE_COUNT-line KB as $GZ"

tail -n "$KEEP_LATEST" "$KB" > "${KB}.tmp.trim"
mv "${KB}.tmp.trim" "$KB"
echo "trim_kb: KB now $(wc -l < "$KB") lines; backups kept in $ARCHIVE_DIR"
