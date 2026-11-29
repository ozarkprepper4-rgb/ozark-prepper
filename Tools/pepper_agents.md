# TOOL: Pepper organizes the super-agents — roster & proof tasks

- Location: Obsidian/Destiny/Super_Agents/Hub - Super_Agents - Agent_Organization.md
- What it holds (verified 2026-11-22, file inventory):
  - 47 agent areas. 44 have soule.md + an Obsidian area (knowledge/, ops/, tools/,
    tests/, logs/ or Sub_Agents/). 3 lack SOUL.md: Build_App (app.py only),
    SmallAgents (BookWizard + SiteSuperAgent only), Template (boilerplate generator).
  - Each agent: AGENTS.md + system-prompt.md + hub note + soul.md.
- Stuff Peppr did:
  - Listed every agent area and read AGENTS.md + system-prompt.md to classify by
    specialty (money/legal/security/health/core-engineering/voice-video/content/
    others).
  - Wrote one "proof task" per agent: small, local, real command or real file,
    result written into ops/logs/. No invented results.
  - Rule: each agent reports into its own ops/logs/; agents never touch Pepper or Victoria.
- Used tools: terminal (inventory), hermes (recording), write_file.
- Reuse: anyone in the system opens the hub file and reads the roster; no memory needed.
- So far proven: roster inventoried, organization file written, 44/47 have SOUL.md.
  Open: proof tasks still need to be executed per agent (Peppr's job, one at a time).
