#!/usr/bin/env python3
"""vault_backup.py - Destiny's vault backup with a TESTED restore.

Neil's rule: "Every backup must have a restore that has been tested, not just
planned." The old `hermes backup` cron is retired, so this is the replacement.

What it does:
  default      - back up /home/destiny/Obsidian to /home/destiny/Obsidian_Backups/
                 as vault_YYYYMMDD_HHMMSS.tar.gz + .manifest.json, keep last 4.
                 The manifest records the sha256 of the archive AND of every
                 file as it was at snapshot time.
  --selftest   - full round trip in a sandbox: back up, restore into a sandbox
                 dir (NEVER over the live vault), then compare EVERY restored
                 file's hash against the manifest hash recorded at snapshot
                 time. This proves archive -> restore fidelity. Live files that
                 changed during the window are reported as drift (info), not
                 failure - a snapshot cannot and should not match a moving file.
  --restore TAR --dest DIR - restore one archive into DIR (sandbox only; the
                 script refuses to restore over the live vault).

Lesson 2026-11-08: first selftest compared restored files against the LIVE
vault and failed on 17 of 22,276 files - all of them live-written service logs
(HavenOS logs, run_history.json, Self_Check_Log.md) that changed during the
10-minute window. Restore fidelity must be measured against the archive, not
against a moving target.
Local time stamps everywhere (Lesson 2026-11-08: local time, not UTC).
"""

import hashlib
import json
import os
import sys
import tarfile
import tempfile
import datetime

VAULT = "/home/destiny/Obsidian"
BACKUP_DIR = "/home/destiny/Obsidian_Backups"
KEEP = 4


def local_now():
    return datetime.datetime.now().astimezone()


def sha256_file(path, buf=1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(buf)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def make_backup(target_dir=BACKUP_DIR):
    os.makedirs(target_dir, exist_ok=True)
    stamp = local_now().strftime("%Y%m%d_%H%M%S")
    tar_path = os.path.join(target_dir, "vault_%s.tar.gz" % stamp)
    started = local_now()

    files = []
    for root, dirs, names in os.walk(VAULT):
        for n in names:
            p = os.path.join(root, n)
            if os.path.isfile(p) and not os.path.islink(p):
                files.append(p)
    files.sort()

    # The vault is LIVE: services rotate temp/log files constantly. Any file
    # that vanishes between the walk and the tar is simply skipped (snapshot
    # semantics); the manifest counts only files that made it into the archive.
    def _size(p):
        try:
            return os.path.getsize(p)
        except OSError:
            return 0

    per_file = {}
    total_bytes = 0
    with tarfile.open(tar_path, "w:gz") as tar:
        for p in files:
            arcname = os.path.relpath(p, os.path.dirname(VAULT))
            try:
                tar.add(p, arcname=arcname)
            except (OSError, tarfile.TarError):
                continue  # vanished or unreadable mid-snapshot: skip it
            total_bytes += _size(p)
            try:
                per_file[arcname] = sha256_file(p)
            except OSError:
                per_file[arcname] = "UNREADABLE_AT_HASH_TIME"

    manifest = {
        "created_local": started.isoformat(timespec="seconds"),
        "source": VAULT,
        "archive": tar_path,
        "archive_bytes": os.path.getsize(tar_path),
        "archive_sha256": sha256_file(tar_path),
        "file_count": len(per_file),
        "total_bytes": total_bytes,
        "file_hashes": per_file,
    }
    man_path = tar_path + ".manifest.json"
    with open(man_path, "w") as f:
        json.dump(manifest, f, indent=1)

    # keep only the newest KEEP backups (of this vault, in this dir)
    tars = sorted(
        p for p in os.listdir(target_dir)
        if p.startswith("vault_") and p.endswith(".tar.gz")
    )
    for old in tars[:-KEEP]:
        for suffix in ("", ".manifest.json"):
            q = os.path.join(target_dir, old + suffix)
            if os.path.exists(q):
                os.remove(q)

    print("BACKUP OK %s" % local_now().strftime("%Y-%m-%d %H:%M:%S %z"))
    print("archive: %s" % tar_path)
    print("files: %d  bytes: %d  archive sha256: %s" % (
        manifest["file_count"], manifest["archive_bytes"],
        manifest["archive_sha256"][:16]))
    return tar_path, manifest


def restore(tar_path, dest):
    if os.path.abspath(dest) in ("/", VAULT, VAULT + "/"):
        raise SystemExit("REFUSING to restore over the live vault or /")
    os.makedirs(dest, exist_ok=True)
    with tarfile.open(tar_path, "r:gz") as tar:
        tar.extractall(dest, filter="data")
    # archive entries are "Obsidian/..." (relative to /home/destiny), so the
    # extraction root `dest` is what manifest arcnames resolve against.
    restored_root = dest
    count = 0
    for root, dirs, names in os.walk(restored_root):
        for n in names:
            p = os.path.join(root, n)
            if os.path.isfile(p) and not os.path.islink(p):
                count += 1
    print("RESTORE OK %s -> %s (%d files)" % (
        local_now().strftime("%Y-%m-%d %H:%M:%S %z"), dest, count))
    return restored_root, count


def selftest():
    ok = True
    print("SELFTEST start %s" % local_now().strftime("%Y-%m-%d %H:%M:%S %z"))
    with tempfile.TemporaryDirectory(prefix="vault_bak_test_") as tmp:
        tar_path, manifest = make_backup(target_dir=tmp)
        restored_root, count = restore(tar_path, os.path.join(tmp, "restore"))

        if count != manifest["file_count"]:
            print("FAIL file count: restored %d != manifest %d" % (
                count, manifest["file_count"]))
            ok = False

        # verify the RESTORE against the manifest hashes recorded at snapshot
        # time. This measures archive -> restore fidelity and is independent of
        # live files that running services keep writing.
        mismatches = []
        missing = []
        compared = 0
        for arcname, want in manifest["file_hashes"].items():
            rp = os.path.join(restored_root, arcname)
            if not os.path.isfile(rp):
                missing.append(arcname)
                continue
            if want == "UNREADABLE_AT_HASH_TIME":
                compared += 1  # was unreadable at snapshot: existence is the check
                continue
            got = sha256_file(rp)
            if got != want:
                mismatches.append(arcname)
            compared += 1
        print("verified %d/%d restored files against snapshot hashes" % (
            compared, manifest["file_count"]))
        if missing:
            print("FAIL %d files missing from restore (first 5: %s)" % (
                len(missing), "; ".join(missing[:5])))
            ok = False
        if mismatches:
            print("FAIL %d restored files differ from archive (first 5: %s)" % (
                len(mismatches), "; ".join(mismatches[:5])))
            ok = False

        # informational: how many live files drifted after snapshot start
        started_ts = datetime.datetime.fromisoformat(
            manifest["created_local"]).timestamp()
        drift = 0
        for root, dirs, names in os.walk(VAULT):
            for n in names:
                p = os.path.join(root, n)
                try:
                    if os.path.getmtime(p) > started_ts:
                        drift += 1
                except OSError:
                    pass
        print("info: %d live files were written after the snapshot started "
              "(expected with services running; not a failure)" % drift)
    print("SELFTEST %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    args = sys.argv[1:]
    if args and args[0] == "--selftest":
        raise SystemExit(selftest())
    if args and args[0] == "--restore":
        tar = args[1]
        dest = args[2]
        restore(tar, dest)
        return
    make_backup()


if __name__ == "__main__":
    main()
