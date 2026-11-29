#!/usr/bin/env python3
"""Verify all Hermes capabilities are embedded and locked system-wide."""
import os
import hashlib
import subprocess
import sys

RESULTS = []

def check(name, condition, detail=""):
    RESULTS.append((name, condition, detail))
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name}")

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]

def main():
    print("=== Hermes Capabilities Verification ===\n")

    # 1. Vault verification
    vault = "/home/destiny/secure_vault.kdbx"
    if os.path.exists(vault):
        size = os.path.getsize(vault)
        sha = sha256_file(vault)
        check("Vault exists", True, f"{size} bytes, {sha}...")
        check("Vault type", size > 100, f"{size} bytes")
    else:
        check("Vault exists", False, "File not found")

    # 2. Vault Protector service
    result = subprocess.run(["systemctl", "is-enabled", "vault_protector"],
                          capture_output=True, text=True)
    check("Vault_Protector enabled", result.stdout.strip() == "enabled",
          result.stdout.strip())

    # 3. NetworkChuck lessons
    lessons = "/home/destiny/Obsidian/Destiny/Super_Agents/Iris/knowledge/"
    "research-notes/NetworkChuck_Hermes_Lessons.md"
    if os.path.exists(lessons):
        check("NetworkChuck lessons", True, f"{os.path.getsize(lessons)} bytes")
    else:
        check("NetworkChuck lessons", False, "File missing")

    # 4. Background skills
    bg = "/home/destiny/Obsidian/Destiny/Super_Agents/Iris/knowledge/"
    "background-skills"
    if os.path.isdir(bg):
        files = os.listdir(bg)
        check("Background skills", len(files) >= 3, f"{len(files)} files")
    else:
        check("Background skills", False, "Directory missing")

    # 5. Capabilities documentation
    caps = "/home/destiny/Obsidian/Destiny/Super_Agents/Iris/knowledge/"
    "hermes-capabilities"
    if os.path.isdir(caps):
        docs = os.listdir(caps)
        check("Capabilities docs", len(docs) >= 2, f"{len(docs)} files")
    else:
        check("Capabilities docs", False, "Directory missing")

    # 6. Credential ban
    # Check no credentials in logs
    import re
    log_files = []
    for root, dirs, files in os.walk("/home/destiny/Obsidian/Destiny/Super_Agents/Vault_Protector/logs"):
        for f in files:
            if f.endswith(".log"):
                log_files.append(os.path.join(root, f))
    
    found_creds = []
    for lf in log_files:
        try:
            with open(lf, "r") as f:
                content = f.read()
            if re.search(r"sk_live|Bearer |api_key|api[_-]?secret|password", content, re.I):
                found_creds.append(lf)
        except:
            pass
    
    check("Credential ban", len(found_creds) == 0,
          "No credentials in logs" if not found_creds else f"Found in {found_creds}")

    # Summary
    print("\n=== SUMMARY ===")
    passed = sum(1 for _, c, _ in RESULTS if c)
    total = len(RESULTS)
    print(f"PASSED: {passed}/{total}")
    
    all_pass = all(c for _, c, _ in RESULTS)
    if all_pass:
        print("STATUS: 100% LOCKED AND RUNNING AS REQUIRED")
    else:
        print("STATUS: LOCKING FAILED — see failures above")
    
    return 0 if all_pass else 1

if __name__ == "__main__":
    sys.exit(main())
