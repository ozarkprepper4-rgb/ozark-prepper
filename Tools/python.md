# Tool: Python 3.14.9 (Hermes venv) + pip 26.1.2

- Environment: host Ubuntu-family. venv at
  /home/destiny/.hermes/installs/24ea209138103c5a/environments/f9d4142494714b959c8b142d3eaa520a/venv.
  numpy, sentence-transformers, CPU torch ==2.15.0+cpu already in that venv.
- What it does: agent scripts, vault tools, embeddings (all-MiniLM-L6-v2, 384 dims), scoreboards,
  re-dispatch status, and any local app you build. A 3-level free local embedding index over the
  Obsidian vault lives here (3413 notes / 3414 embeddings).
- Commands: `.hermes/installs/.../venv/bin/python3 script.py` (activate not needed; use the venv python).
- Notes: CPU-only torch; this box has no GPU to speak of. Build your own scripts, but verify first
  (e.g. `docker update` has no publish option - checked on the machine, logged as CORRECTION).
- Status: OK. Use it for everything routine; add to your own skill set, not to this list.
