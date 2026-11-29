# SKILL: Environment Selector

## When to Use
- Choose which container or VM environment to use for a task
- Pepper, sub-agents, and other agents should know how to pick the right environment

## Decision Tree
```
Do you need full hardware isolation?
├── YES → Use KVM/QEMU (VM) or VirtualBox
└── NO → Do you need system/container isolation?
    ├── YES → Use LXC (Linux containers)
    └── NO → Use Docker (application containers)
```

## Tool Reference

### Docker (Containers)
- **Best for:** Web servers, microservices, dev tools, CI/CD
- **RAM overhead:** ~30-50 MB per container
- **Startup:** < 5 seconds
- **Isolation:** Shared host kernel
- **Disk usage:** ~50 MB per container

### LXC (Linux Containers)
- **Best for:** System containers, OS-level virtualization
- **RAM overhead:** ~30-50 MB per container
- **Startup:** < 5 seconds
- **Isolation:** Shared host kernel
- **Disk usage:** ~50 MB per container

### KVM/QEMU (Virtual Machines)
- **Best for:** Full OS virtualization, legacy apps, security isolation
- **RAM overhead:** ~2048 MB per VM
- **Startup:** ~1-5 minutes
- **Isolation:** Full hardware
- **Disk usage:** ~600 MB

### VirtualBox (Virtual Machines)
- **Best for:** Cross-platform testing, Windows/Linux/macOS VMs
- **RAM overhead:** ~2048 MB per VM
- **Startup:** ~2-5 minutes
- **Isolation:** Full hardware
- **Disk usage:** ~600 MB

### Pre-Installed VMs
- **Kali Linux:** Security testing, pen testing
- **Omarchy:** OS design, admin, productivity

## Quick Reference
| Environment | Best For | RAM | Startup | Isolation |
|-------------|----------|-----|---------|-----------|
| Docker | Apps, web servers | 30-50 MB | Fast | Shared kernel |
| LXC | System containers | 30-50 MB | Fast | Shared kernel |
| KVM/QEMU | Full OS, legacy | 2 GB | Slow | Full hardware |
| VirtualBox | Cross-platform | 2 GB | Slow | Full hardware |

## Related Files
- Full toolbox: /home/destiny/Obsidian/Destiny/Super_Agents/Engineering/toolbox/shared_tools.md
- Study notes: /home/destiny/Obsidian/Destiny/Super_Agents/Iris/knowledge/video_study/
