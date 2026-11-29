# Tool: VirtualBox 7.0.16_Ubuntur162802

- Environment: host Ubuntu-family. 2 guests running: `omarchy` (1c286be7-...) and
  `kali-linux-2026.1-virtualbox-amd64` (e0b26239-...), GuestOSType Linux26_64.
  A third VM runs under QEMU (qemu-system-x86, 127.0.0.1:2222).
- What it does: separate OSes without touching the host. Kali = live network tools inside its
  Guest VM (NOT on the host).
- Commands: `VBoxManage list runningvms`; `VBoxManage showvminfo <name> --machinereadable`;
  `VBoxManage startvm <name>`. Network tools used only inside the Kali VM.
- Warnings: guest IP properties returned "No value set" on this box; use host port forwards
  (2222 seen) or `VBoxManage guestproperty` only where present. Rule P written yes still needed for
  any VM restart.
- Status: OK. Use it to isolate risky work (e.g. new OS installs) from the main box.
