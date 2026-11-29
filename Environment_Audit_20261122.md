# ENVIRONMENT AUDIT — 2026-11-22 (Destiny's machine)

## HOST
- OS: Linux Mint 22.3 (Zena), ID_LIKE="ubuntu debian" -> Ubuntu-family base.
- Kernel 6.17.0-42-generic x86_64; hostname `destiny`.
- CPU: 8 cores. RAM: 32034 MB total, ~16.7 GB available. Disk: / 585 GB free, /home 585 GB free.
- NOTE: earlier summary said Mint 24.04 — the machine shows Mint 22.3. Trust the machine, not memory.

## PER-TOOL ENVIRONMENT (what runs where)
1. Bedrock Linux — PARTIAL. /bedrock/bin holds brl, pmm, strat + pmm-* tools; /bedrock/info exists
   but is empty; /bedrock/etc/profile.d does NOT exist; the `bedrock` command itself is NOT installed
   (/bedrock/bin/bedrock: No such file). `strat` runs (usage shown). Pending: proper bedrock install /
   strata config before it can be used as intended.
2. Kali Linux — NOT on the host. It runs as a VirtualBox VM: "kali-linux-2026.1-virtualbox-amd64",
   VMState=running, GuestOSType=Linux26_64, inside VirtualBox 7.0.16_Ubuntur162802.
   Also running in VirtualBox: "omarchy" (1c286be7-...). A 3rd VM runs under QEMU
   (qemu-system-x86, listening 127.0.0.1:2222). Kali network tools belong to that VM, not here.
3. Ubuntu — this box is the Ubuntu-family host (Linux Mint, ID_LIKE ubuntu debian). Docker networking
   uses the Ubuntu-style docker0 bridge (172.17.0.1).
4. Rust — rustc 1.96.0 / cargo 1.96.0 (2026-05-25). Working; CPU-friendly builds.
5. Python — python3 = 3.14.9 (Hermes venv at
   /home/destiny/.hermes/installs/24ea209138103c5a/environments/f9d4142494714b959c8b142d3eaa520a/venv;
   pip 26.1.2 inside). Not the Ubuntu stock python.
6. PyCharm — installed at /opt/pycharm-2026.1.4 (bin/pycharm.sh, pycharm64.vmoptions, ...). Java 21
   openjdk present (/usr/bin/java -> java-21-openjdk-amd64), so PyCharm can run.
7. Visual Studio Code — NOT installed: no /usr/bin/code, no code-oss, no vscodium, nothing in apt. No money
   needed: free open-source alternatives exist (VSCodium, or code-server). See Tools/vscode.md.
8. VirtualBox — 7.0.16_Ubuntur162802, working. 2 Guests running (omarchy + Kali).
9. Docker — client & daemon 29.1.3, running, overlayfs, docker0 172.17.0.1.
   8 containers running & healthy: ods-llama-server (11434), ods-webui (3000), ods-dashboard (3001/80/3011),
   ods-litellm (4000), ods-whisper (9000), ods-searxng (8888), ods-remote-provider-egress (8091),
   ods-model-router (9099), ods-embeddings (8090). 1 volume.
   docker compose v5.5.1; `docker run --rm hello-world` pulled & ran clean. KVM present (/dev/kvm).

## MACHINE CAPABILITIES
- Deep-learning inference: via docker ods-llama-server (llama.cpp) on 11434. Direct 8080 bind is NOT
  working on this box (netns + docker-proxy mapping) - 11434 is the working path.
- Code work: Rust builds and Python 3.14.9 + pip local; PyCharm 2026.1.4 with JDK 21; node 22.23.2 (nvm)
  available if a JS/web tool is needed.
- What the machine CANNOT do well: GPU work (Quadro P620, 2 GB VRAM, CPU-only runs), heavy beds/VM
  memory pressure (8 GB RAM free budget), and nothing outside these verified facts.

## VERDICT
All major compilers + container + VM tooling checked real. Three items are open on this box:
Bedrock Linux not fully installed, VS Code missing, and the 8080 docker bind problem. All three are
fixable with free open-source work; see Tools/ for what to use. No claims beyond these outputs.
