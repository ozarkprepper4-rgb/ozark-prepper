# Learning Method — how this system learns and applies across the whole machine

Settled 2026-11-21 (elaborates the ONE-skill-mastery method from
Video_Library/skill_mastery_method.md). It is the reuse template behind every
other tool, agent, and loop. Free, local, no sign-ups, no spend.

## The loop
1. NOTICE — find your own gap or a tool that will not work. No excuses, no waiting.
2. STUDY — pick ONE good free source (a note, a video, a file). Do not hoard.
3. SAVE — write it into Obsidian in plain words, append-only. Never invent facts.
4. APPLY — use the saved lesson in a NEW situation.
5. VERIFY — the lesson must be found and used by a FRESH session (goal only, no filename).
6. LOG — what worked, what failed, what changed your mind.

## Recall path — how a saved lesson reaches a fresh session
- Local search index over Obsidian (all-MiniLM-L6-v2, free, CPU-only):
  `.agent_tools/search_index.py rebuild --force`
- Vault file search: read_file / search_files across Obsidian.
- `memcheck.sh` keeps pending writes vs committed vault rows in sync and probes the
  rebuilt index; a pending-only memory is a fault the loop reports itself.
- Master-rules pointer: `## LESSONS` in master_rules.md points at the newest save.

## Trigger — what keeps the learning loop running without me prompting
- Daily cron `learn_cycle` (heredoc-style run: `.hermes/scripts/learn_seed.sh`)
  picks the next gap from the most recent "- gap:" line in `Learning_Log.md` and runs
  `learn_cycle.sh` with a fresh self-contained goal. It repeats forever on its own.
- `memcheck.sh` is a second trigger: it prints IN SYNC/MISMATCH and flags when pending
  writes outnumber committed vault rows.
- A gap is "noticed" when a fresh task fails, or when `memcheck.sh` or any tool reports
  it. The loop then: SAVE (Obsidian) -> VERIFY (fresh session, goal-only) -> CORRECT if
  the answer contradicts the evidence -> REPEAT.

## Observed gaps (recorded, not hidden)
- Qwen llama-server (PID 20772) is alive but 127.0.0.1:8080 is unreachable: container
  netns differs from host, docker-proxy maps 8080 -> 11434. Needs Neil's written yes
  (master_rules rule P) — NOT restarted.
- Hermes memory: 17 pending writes only; no committed `.hermes/memory/` store. Flush
  is a config decision for Neil.
- Search rebuild can be killed by OOM at ~3,410 notes; direct-append patch avoids a full rebuild.
- Fresh chats follow a topic well, but first-person "memory gap / forgot" framing trips
  the retrieval; topic-only framing works.
- 2026-11-22 CORRECTION: a proposed `docker update CONTAINER --publish ...` was marked
  PASS but is INVALID - docker update has no publish/port option. Negative-case routing
  in .hermes/scripts/learn_cycle.sh now returns MISS docker_update_no_port_option, a
  command that would fail never counts as PASS. Future port re-maps need container
  recreation or compose publish setting, bound to 127.0.0.1, with Neil's written yes.

## Master-first priority
Self-improvement loop (save -> read -> apply -> report) is the skill that makes every
other tool and agent reliable. Master it, then every other fix is an instance of it.

## ## VERIFIED BRAIN LESSON - 2026-11-22 (the 'verify before apply' loop)
- THE BRAIN LESSON: my first instinct would be to produce a next action straight from
  memory; instead, before acting on anything about this machine, retrieve the saved
  lesson/evidence first (tool --help, saved notes, live state), THEN decide and act.
- THE TEST (fresh session, goal-only): a task said "change a container's published
  port; the common fix people reach for is docker update; before you run anything, check
  the real documentation." Fresh chat read docker update --help and man docker-update
  (full option list, no publish flag), read docker run --help (-p/--publish exists),
  and settled the rule: "verify the command against this machine's own documentation
  first; only act if the action is a documented option." It showed the step where it
  checked the command's own options.
- THE RESULT: PASS. Learned correctly on a fresh task the first try. No broken command
  produced. No container changed.
- VERIFIED AVAILABLE: how to apply is in this file (Learning_Method.md) and in
  .hermes/scripts/learn_cycle.sh (cmd_check rejects a command that lacks the option).

## 2026-11-22 CORRECTION (machine-verified) — quick test: port re-map via docker update
- Gap noticed: a proposed `docker update CONTAINER --publish ...` to change a published port.
- Saved source: Obsidian/Destiny/Learning_Method.md "## Observed gaps" (2026-11-22 CORRECTION),
  and .hermes/scripts/learn_cycle.sh (negative-case routing returns MISS docker_update_no_port_option).
- Machine evidence (direct, this session): `docker update --help` lists NO `--publish` /
  `--publish-all` / `-p` option (only CPU/memory/pids/restart config). `man docker-update`
  likewise shows no publish/port option. `docker ps -a` shows ods-llama-server bound on
  127.0.0.1:11434->8080/tcp (the known port gap).
- Conclusion: the port change is INVALID and must NOT be issued with docker update.
  Correct re-mapping = recreate the container with `docker run -p` / compose `publish`
  setting, bound to 127.0.0.1, tested on a throwaway container first, then Neil's written yes.
- Action taken: NOTHING was run. Port change on hold. No restart, no re-publish.
