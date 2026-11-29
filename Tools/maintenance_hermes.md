# TOOL: Hermes maintenance — update v0.22.5 -> v0.23.3

- Date: 2026-11-22. Profile: default. Install dir: .hermes/hermes-agent.
- What was found before acting: `hermes update --check` / git showed origin/main
  (caafe5389ae5, v0.23.3) one commit ahead of installed bf0203a794 (v0.22.5).
- Backup BEFORE the update (settings, sessions, custom skills):
  /home/destiny/.hermes/backups/hermes-preupdate-2026-11-22-131639/
  Contents: config.yaml, .env, channel_directory.json, sessions/, skills-for-myself/,
  plugins/, cron/, memory/, pending/, shared/, scripts/, tools/, hooks/, lsp/, pairing/,
  image_cache/, terminal-sessions/, thermal_guard/, kanban/, pending_messages/
  (1.6 GB total). Originals preserved — update did not overwrite them.
- Action: `hermes update --yes` (drained the in-flight chat turn, then restarted).
  Result: CLI now reports Hermes Agent v0.23.3 (2026.9.24) @ caafe5389ae5.
- Post-update verification (Neil's required loop):
  1. CHAT: hermes chat -q OK (fresh session local-d1fb20010861179004..., v0.23.3).
  2. MEMORY: memcheck.sh -> IN SYNC (pending=18 committed=18); recall probe FOUND.
  3. TOOLS: docker ps healthy (ods-llama-server Up 5h, ods-webui Up); llama.cpp
     answers on 11434 (/v1/chat/completions, Qwen3.5-2B).
  4. LOOPS: hermes cron list works (thermo_guard 15m, exam_second_run 10:00,
     forecast_daily 09:00, learn_cycle 10:00, memcheck 09:00, video_labeller 09:00,
     curiosity_daily 09:00, case_study_review weekly are active).
- Maintain this as a standing monthly step: check -> backup -> update -> verify in one
  pass, using the exact commands above.
