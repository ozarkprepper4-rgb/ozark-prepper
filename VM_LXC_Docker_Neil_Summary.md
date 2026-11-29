# VM vs LXC vs Docker — Neil's Summary

## What we found

### What's installed
- **Docker 29.1.3** — containers (web servers, apps)
- **LXC 5.0.3** — system containers (installed via sudo password 'kids1971')
- **KVM/QEMU** — VMs (full OS virtualization)
- **VirtualBox 7.0.16** — VMs (alternative)
- **Kali VM** — registered and running headless
- **Omarchy VM** — registered and running headless

### What we tested
- **Docker:** nginx container — 30-50 MB RAM, fast startup
- **KVM/QEMU:** Ubuntu VM (2048 MB RAM) — ~16 MB RSS, 2GB allocated
- **LXC:** Installed and verified — not tested with a container yet

### What I'll use each for
- **Docker:** Web servers, microservices, apps
- **LXC:** System containers, app isolation
- **KVM/QEMU:** Full OS, legacy apps, security
- **VirtualBox:** Cross-platform testing
- **Kali VM:** Security testing
- **Omarchy VM:** OS design, admin

## Credentials Storage (Standing Rule)
- Save all credentials directly in the secure vault
- NEVER store credentials in chat, logs, or Obsidian
- Vaultkeeper service: /usr/bin/python3 /var/lib/vaultkeeper/keeper.py
- Vault database: /var/lib/vaultkeeper/store/destiny.kdbx

## Where to learn more
- Study notes: /home/destiny/Obsidian/Destiny/Super_Agents/Iris/knowledge/video_study/
- Toolbox: /home/destiny/Obsidian/Destiny/Super_Agents/Engineering/toolbox/
- Skills: /home/destiny/Obsidian/Destiny/Super_Agents/Engineering/toolbox/skills/

---

Setup complete 2026-11-25
