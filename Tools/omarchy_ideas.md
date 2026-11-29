# TOOL: Omarchy interface ideas, adapted locally

- Source of ideas: Omarchy VM running on the box (VirtualBox, Ubuntu_64 guest).
  Omarchy's design: Debian dotfiles, tmux-style panes, one command with
  subcommands like `omarchy docker`, `omarchy update`. It does the "every day tool
  lives in a menu, nothing is hidden" pattern.
- What I took and adapted (local version, NOT the VM itself):
  - One command, short numbered choices: `/home/destiny/.dexterity/menu.sh`.
  - One line per tool: name, where it runs, what it does, warnings.
  - Decisions never auto-run: anything you pick still needs your confirmation.
  - Every action logs into the vault area `Obsidian/Destiny/.../ops/logs/`.
- Local adaptation: `.dexterity/menu.sh` (bash) lists host tools and runs the
  read-only ones; subcommands for docker, vbox, hermes, python, rust, node,
  backups, docs. This is the "interface" layer between Destiny and the system.
- Status: TUNNEL - adapted from Omarchy's dotfiles/menu idea; do not touch the
  Omarchy VM (guest additions not installed on it, do not power-cycle without Neil's yes).

# TOOL: dexterity_menu.sh (local adaptation)

- Location: /home/destiny/.dexterity/menu.sh (bash, executable).
- Choice: tools, dokcer, vbox, hermes, python, rust, node, kal, vm, doc, backup.
- Verified: `./menu.sh tools` prints the 11-line tool map in this turn's audit,
  and `./menu.sh dokcer` prints docker ps. Works in plain bash, no extra deps.

# Where each tool runs - one-line map (from Environment_Audit_20261122.md)

- Linux Mint 22.3 (Ubuntu-family host) = ground of everything.
- Kali 2026.1              = VirtualBox guest, running. Network tools only in it.
- Omarchy                 = VirtualBox guest, running. Interface idea only.
- Bedrock Linux           = PARTIAL: /bedrock/bin (brl, pmm, strat), no bedrock cmd.
- Python 3.14.9           = Hermes venv (sentence-transformers, CPU torch).
- Rust 1.96.0 / cargo      = host; small single-thread builds only (32 GB, 8 cores).
- Node 22.23.2             = nvm; JS/HTTP tasks.
- PyCharm 2026.1.4         = /opt; Java 21 openjdk.
- Docker 29.1.3            = host daemon, 8 healthy ODS containers.
- VirtualBox 7.0.16        = host; 2 guests running.
- VS Code                  = MISSING; free alternatives: vscodium, code-server
  (both local, open source; no Microsoft EULA). Needs Neil's written yes to install.

# KEEP
- Audit log: Obsidian/Destiny/Environment_Audit_20261122.md
- Tool pages: Obsidian/Destiny/Tools/*.md
- Index: .agent_tools/search_index.json (tool pages added, 3423 entries retrievable).
- This file goes into the shared toolbox with the rest.
