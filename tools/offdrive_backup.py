#!/usr/bin/env python3
"""offdrive_backup.py - daily vault backup to the separate 3.5" drive (sdb1).

The 1 TB WDC WD10EZEX (sdb) is a separate physical drive from sda (where /home
lives). sdb1 is ext4 and writable by destiny. This mounts it with udisksctl if
needed, then runs vault_backup.make_backup() into sdb1/DestinyBackups/.
"""

import os
import sys
import subprocess

sys.path.insert(0, "/home/destiny/Obsidian/Destiny/tools")
import vault_backup

DEV = "/dev/sdb1"
MNT = "/media/destiny/6501b19b-3f8a-4a1c-82c9-dd68b1c0bd74"


def ensure_mounted():
    if os.path.isdir(MNT) and os.access(MNT, os.W_OK):
        return True
    subprocess.run(["udisksctl", "mount", "-b", DEV], check=False)
    return os.path.isdir(MNT) and os.access(MNT, os.W_OK)


def main():
    if not ensure_mounted():
        raise SystemExit("sdb1 not mounted/writable at %s" % MNT)
    dest = os.path.join(MNT, "DestinyBackups")
    tar, manifest = vault_backup.make_backup(target_dir=dest)
    print("OFFDRIVE BACKUP OK %s" % tar)
    print("files: %d  archive sha256: %s" % (
        manifest["file_count"], manifest["archive_sha256"][:16]))


if __name__ == "__main__":
    main()
