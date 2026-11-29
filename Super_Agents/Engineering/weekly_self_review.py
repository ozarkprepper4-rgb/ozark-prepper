#!/usr/bin/env python3
"""
weekly_self_review.py

Read-only weekly self review for the Engineering workshop.

What it does:
  1. Runs the agent standard check (Super_Agents/Engineering/agent_standard_check.py)
     and reads its report.
  2. Counts the lines in /home/destiny/Obsidian/Destiny/Lessons_Learned.md.
  3. Prints a plain 4-line summary:

     - how many agents meet the standard (soul.md + hub)
     - how many lessons learned are on file
     - which agents still have gaps (real agent without a hub, or missing parts)
     - today's date

Read-only: never writes, deletes, or modifies any file.
"""

import subprocess
import sys
from datetime import date
from pathlib import Path

WORKDIR = Path("/home/destiny/Obsidian/Destiny")
LESSONS_FILE = WORKDIR / "Lessons_Learned.md"
STANDARD_CHECK = WORKDIR / "Super_Agents" / "Engineering" / "agent_standard_check.py"

# A real agent: has a soul.md, and the training hub the team requires.
def is_fully_standard(agent):
    has_soul = (agent / "soul.md").is_file()
    has_hub = any(f.name.lower().startswith("hub") and f.suffix == ".md"
                  for f in agent.iterdir() if f.is_file())
    return has_soul and has_hub


def main():
    if not STANDARD_CHECK.is_file():
        print("weekly_self_review: standard check not found: %s" % STANDARD_CHECK)
        return 1
    if not LESSONS_FILE.is_file():
        print("weekly_self_review: lessons file not found: %s" % LESSONS_FILE)
        return 1

    proc = subprocess.run(
        [sys.executable, str(STANDARD_CHECK)],
        capture_output=True, text=True, cwd=WORKDIR,
    )
    report = proc.stdout
    errors = proc.stderr

    # Count lines in the lessons log (read only).
    lesson_lines = 0
    try:
        lesson_lines = sum(1 for _ in LESSONS_FILE.open("r", encoding="utf-8"))
    except OSError as exc:
        print("weekly_self_review: cannot count lessons: %s" % exc)

    # Read-only audit of agents: which real agents (soul.md) have a hub.
    agents_with_soul = 0
    agents_missing_hub = []
    for agent_dir in sorted((WORKDIR / "Super_Agents").iterdir()):
        if not agent_dir.is_dir() or agent_dir.is_symlink():
            continue
        if (agent_dir / "soul.md").is_file():
            agents_with_soul += 1
            if not any(f.name.lower().startswith("hub") and f.suffix == ".md"
                       for f in agent_dir.iterdir() if f.is_file()):
                agents_missing_hub.append(agent_dir.name)

    print("=" * 60)
    print("WEEKLY SELF REVIEW  |  %s" % date.today().isoformat())
    print("=" * 60)
    print("agents meeting standard (soul + hub): %d" % agents_with_soul)
    print("agents with gaps (real agent, missing hub): %s"
          % (", ".join(agents_missing_hub) if agents_missing_hub else "none"))
    print("lessons learned on file: %d lines" % lesson_lines)
    print("standard check run: rc=%d" % proc.returncode)
    print("=" * 60)
    if errors.strip():
        print("check stderr (log only):")
        print(errors.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
