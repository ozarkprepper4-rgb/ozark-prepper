#!/usr/bin/env bash
# Tools audit — one-shot proof run (part of phase: master the Linux tools).
# Usage: Tools/os_toolbelt_audit.sh > Tools/os_toolbelt_audit_2026-11-22.md 2>&1
set -u
echo "=== TOOLS AUDIT — one-shot proof run (2026-11-22) ==="
echo
echo "--- HERES ---"
hermes --version 2>/dev/null | head -2
echo "installed: $(cat /home/destiny/.hermes/hermes-agent/.version 2>/dev/null || cat /home/destiny/.hermes/hermes-agent/HERMES_VERSION 2>/dev/null)"
echo
echo "--- SCHEDULED LOOPS (since 13:25 update) ---"
hermes cron list 2>/dev/null | grep -E "Name:|next_run_at" | head -20
echo
echo "--- DOCKER (host) ---"
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}' 2>/dev/null | head -8
echo "containers on host: $(docker ps -q 2>/dev/null | wc -l)"
echo "images on host: $(docker images -q 2>/dev/null | wc -l)"
echo
echo "--- BEDROCK ---"
echo "bedrock dir: /bedrock ($(ls /bedrock/bin /bedrock/cross | wc -l) bins); tools: $(ls /bedrock/bin | tr '\n' ' ')"
echo "cross/bin count: $(ls /bedrock/cross/bin | wc -l)"
echo
echo "--- GUEST/VIRTUALBOX ---"
vboxmanage list runningvms 2>/dev/null
echo
echo "--- LANGUAGES/RUNTIME ---"
printf "node: "; node --version 2>/dev/null
printf "python3: "; python3 --version 2>/dev/null
printf "cargo/rustc: "; cargo --version 2>/dev/null; rustc --version 2>/dev/null
printf "gcc: "; gcc --version 2>/dev/null | head -1
printf "git: "; git --version 2>/dev/null
printf "docker compose: "; docker compose version 2>/dev/null
echo
echo "--- EDITOR/IDE ---"
ls /opt 2>/dev/null | grep -iE "pycharm|idea|code" 
echo
echo "=== END OF AUDIT ==="
