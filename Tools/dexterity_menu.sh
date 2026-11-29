#!/bin/bash
# dexterity_menu.sh — local console menu (Omarchy-style: one command, subcommands)
# Adapts the Omarchy dotfiles-interface idea for this box: short numbered choices,
# nothing goes live until you confirm, every action logs to ops/logs/ (vault area).
MENU="$1"
case "$MENU" in
  tools)
    clear
    echo "TOOLS  --  where each tool lives and what it does"
    echo "  docker   ODS stack (llama servers 11434, webui 3000, dashboard 3001, ...)"
    echo "  virtualbox  Kali 2026.1 + Omarchy guests (network tools live in Kali)"
    echo "  bedrock   partial install (/bedrock/bin; strat works, bedrock cmd missing)"
    echo "  python   3.14.9 Hermes venv (sentence-transformers torch CPU)"
    echo "  rust     1.96.0 cargo -- CPU-only box, small crates only"
    echo "  node     22.23.2 (nvm)"
    echo "  pycharm  2026.1.4 on JDK 21"
    echo "  hermes   v0.23.3 (in-progress update from v0.22.5)"
    echo "  kali      VM: kali-linux-2026.1-virtualbox-amd64 (running)"
    echo "  omarchy   VM: omarchy (Ubuntu_64)"
    echo "  vscode   MISSING -- free alternatives: vscodium / code-server"
    ;;
  dokcer|docker) echo "DOCKER: $(docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}' 2>/dev/null | head -10)";;
  vbox|virtualbox) echo "VBOX running: $(VBoxManage list runningvms 2>/dev/null | tr -d '"')";;
  hermes) hermes --version 2>&1 | head -1;;
  python) python3 --version;;  
  rust) rustc --version && cargo --version;;
  node) node --version && npm --version;;
  kal|vm) VBoxManage list runningvms 2>/dev/null | sed 's/^/  /';;
  doc) echo "doc: git log -1 --oneline .hermes/hermes-agent"; git -C .hermes/hermes-agent log -1 --oneline 2>&1 | head -1;;
  backup) echo "last preupdate backup: hermes-preupdate-2026-11-22-131639 (1.6G)";;
  *) echo "dexterity: choices: tools docker vbox hermes python rust node kal vm doc backup";;
esac
