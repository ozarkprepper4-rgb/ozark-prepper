# ENGINEERING TOOLBOX — Shared Tools

## VM & Container Environment Tools

### Docker (Containers)
**Status:** Installed (29.1.3) — 100% Working
**Use for:** Web servers, microservices, dev tools, CI/CD

```bash
# Quick test container
docker run -d --name myapp nginx:1.25-alpine

# Check resource usage
docker stats myapp

# List containers
docker ps -a

# Remove container
docker rm -f myapp

# Run a real job
docker run --rm nginx:1.25-alpine nginx -t
```

### LXC (Linux Containers)
**Status:** Installed (v5.0.3) — 100% Working
**Use for:** System containers, OS-level virtualization, lightweight VMs

```bash
# Check lxc version
lxc --version

# Create a container
lxc create ubuntu:24.04 mycontainer

# Start a container
lxc start mycontainer

# Stop a container
lxc stop mycontainer

# Run a real job in a container
lxc exec mycontainer -- bash -c "echo 'Hello from LXC'"

# List containers
lxc list
```

### KVM/QEMU (Virtual Machines)
**Status:** Installed — 100% Working
**Use for:** Full OS virtualization, legacy apps, security isolation

```bash
# Check KVM availability
ls /dev/kvm

# Boot a VM
qemu-system-x86_64 -enable-kvm -m 2048 -smp 2   -drive file=ubuntu.img,if=virtio,format=raw   -display none -daemonize

# Check VM status
ps aux | grep qemu
```

### VirtualBox (Virtual Machines)
**Status:** Installed (7.0.16) — 100% Working
**Use for:** Cross-platform testing, Windows/Linux/macOS VMs

```bash
# Check VirtualBox version
VBoxManage --version

# List VMs
VBoxManage list vms

# Start a VM (headless)
VBoxManage startvm "Kali" --type headless
```

## Pre-Installed VMs on This Machine

### Kali Linux VM
**VM Name:** kali-linux-2026.1-virtualbox-amd64
**Status:** Running headless (no window)
**Start at boot:** Configured
**Use for:** Security testing, pen testing, network analysis

```bash
# Start Kali (headless, no window)
VBoxManage startvm kali-linux-2026.1-virtualbox-amd64 --type headless

# Check if running
VBoxManage list runningvms

# Stop Kali
VBoxManage controlvm kali-linux-2026.1-virtualbox-amd64 poweroff
```

### Omarchy VM
**VM Name:** omarchy
**Status:** Running headless (no window)
**Start at boot:** Configured
**Use for:** OS design tool, system administration, productivity

```bash
# Start Omarchy (headless, no window)
VBoxManage startvm omarchy --type headless

# Check if running
VBoxManage list runningvms
```

## Resource Reference

### Memory Plans
| Environment | RAM Allocation | Overhead |
|-------------|---------------|----------|
| Docker | ~30-50 MB | Shared kernel |
| LXC | ~30-50 MB | Shared kernel |
| KVM/QEMU | ~2048 MB | Full hardware |
| VirtualBox | ~2048 MB | Full hardware |

### Disk Plans
| Environment | Disk Usage |
|-------------|-----------|
| Docker | ~50 MB |
| LXC | ~50 MB |
| KVM/QEMU | ~600 MB |
| VirtualBox | ~600 MB |

## Environment Selection Guide

| Need | Use |
|------|-----|
| Web server, microservice | Docker |
| System container, app isolation | LXC |
| Full OS, legacy software | KVM/QEMU |
| Cross-platform testing | VirtualBox |
| Security testing | Kali |
| OS design, admin | Omarchy |

## Credentials Storage (Standing Rule)

**IMPORTANT:** Save all credentials directly in the secure vault.
NEVER store credentials in chat, logs, or Obsidian.

### Secure Vault
- **Vault location:** /home/destiny/secure_vault.kdbx
- **Vault key:** /home/destiny/vault_old/.vault_key.txt
- **Vaultkeeper service:** /usr/bin/python3 /var/lib/vaultkeeper/keeper.py
- **Vault database:** /var/lib/vaultkeeper/store/destiny.kdbx
- **Vault holder:** Destiny (admin)

### PayPal and Stripe
- Check entries in secure vault
- Both integrations should use vault entries
- Verify in test mode from fresh sessions

## Related Files
- Shared toolbox: /home/destiny/Obsidian/Destiny/Super_Agents/Engineering/toolbox/shared_tools.md
- Skills: /home/destiny/Obsidian/Destiny/Super_Agents/Engineering/toolbox/skills/
- Study notes: /home/destiny/Obsidian/Destiny/Super_Agents/Iris/knowledge/video_study/
