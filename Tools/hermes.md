# Tool: hermes (CLI)

- Environment: host (Linux Mint 22.3). Hermes venv Python 3.14.9 at
  /home/destiny/.hermes/installs/24ea209138103c5a/environments/f9d4142494714b959c8b142d3eaa520a/venv.
  Gateway listening 127.0.0.1:8100.
- What it does: runs the agent loops (chat, cron, memory, dispatch, brain), replays vault notes and
  saves results. Main interface for Destiny, Pepper and the agents.
- Commands: `hermes chat -q "<question>"` (goal-only chat); `hermes cron list|create|delete <name>`
  (cron); `hermes chat -q` with `--max-turns` / `--run-budget` when a fresh-session search times out.
- Use on the job: anything that needs a fresh-session retrieval (e.g. vault goal-only search),
  scoring, re-dispatch status writes, memory commit. All proof files land in Obsidian/Destiny/.
- Notes: memory backend = Obsidian vault notes (18 pending -> a314e81b committed, pending=18
  committed=18 IN SYNC, recall FOUND in a fresh session). Cron names are relative script names;
  absolute paths fail.
- Status: OK. Use it for every retrieve/score/record step.
