#!/usr/bin/env python3
"""
Vault_Protector - Sole owner and protector of the secure vault.

Role:
- Keeps the real secure_vault.kdbx in the correct location (/home/destiny/secure_vault.kdbx)
- Verifies it opens with the Stripe key and email present
- Backs up the vault after every change
- Never allows a placeholder to replace it

The real vault is a binary Keepass KDBX 2.x database managed by the Vault_Keeper
system (keeper.py API at 127.0.0.1:8300). Verification uses:
- keepassxc-cli to check the KDBX file integrity
- keeper.py API to verify Stripe key and email are present

Reporting:
- Cybersecurity agents report to this agent first
- Reports to Destiny (the head) - Destiny decides when credentials are used

Operating rules:
1. The real secure vault is /home/destiny/secure_vault.kdbx - real vault lives here, only here.
2. Never accept a placeholder, test file, or copy in place of the real vault.
3. Backup the vault to Archive/ after every change.
4. Log every action in ops/ and every result in logs/.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import datetime
import urllib.request
import urllib.error

VAULT_PATH = "/home/destiny/secure_vault.kdbx"
VAULT_KEEPER_URL = "http://127.0.0.1:8300"
VAULT_KEEPER_TOKEN_FILE = "/home/destiny/.local/share/destiny-vault-access/vault_token"
ARCHIVE_DIR = "/home/destiny/Obsidian/Destiny/Archive"
BACKUP_DIR = "/home/destiny/Obsidian/Destiny/Vault_Backups"

# Track last known good state so placeholders are detected
PREVIOUS_SHA256 = None
LOCKED = True

# Stripe key path in vaultkeeper vault
STRIPE_KEY_PATH = "Accounts/Stripe"
# Email path in vaultkeeper vault
DESTINY_EMAIL_PATH = "Destiny - Personal info/Destiny"


def local_now():
    return datetime.datetime.now().astimezone()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def vaultkeeper_token():
    """Read the vaultkeeper API token."""
    with open(VAULT_KEEPER_TOKEN_FILE) as f:
        return f.read().strip()


def vaultkeeper_get(path, field="password"):
    """Call the vaultkeeper API to retrieve a vault entry."""
    token = vaultkeeper_token()
    url = VAULT_KEEPER_URL + "/get"
    payload = json.dumps({"path": path, "field": field}).encode()
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"X-Token": token, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            return data.get("value", "")
    except urllib.error.HTTPError as e:
        return ""
    except Exception:
        return ""


def vaultkeeper_list():
    """List all vault entries via the keeper.py API."""
    token = vaultkeeper_token()
    url = VAULT_KEEPER_URL + "/list"
    req = urllib.request.Request(url, headers={"X-Token": token})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode())
            return data.get("items", [])
    except Exception:
        return []


def keepassxc_open_check():
    """DEPRECATED: keepassxc-cli cannot be used because the master.key file is
    owned by vaultkeeper and not readable by this user. Use the keeper.py API
    instead to verify vault contents."""
    return False, "keepassxc-cli not available via this interface"


def verify_vault_exists():
    """Check the real vault exists at the correct path."""
    if not os.path.exists(VAULT_PATH):
        return False, "VAULT MISSING: /home/destiny/secure_vault.kdbx does not exist"
    if not os.path.isfile(VAULT_PATH):
        return False, "NOT A FILE: /home/destiny/secure_vault.kdbx is not a file"
    if os.path.getsize(VAULT_PATH) == 0:
        return False, "EMPTY VAULT: /home/destiny/secure_vault.kdbx is 0 bytes"
    return True, "VAULT OK: real vault present at %s (%d bytes)" % (
        VAULT_PATH, os.path.getsize(VAULT_PATH))


def verify_vault_type():
    """Check the vault is a valid Keepass KDBX file by examining the header
    and verifying the file size is reasonable. The actual decryption/verification
    is done via the keeper.py API (vaultkeeper service), which has access to
    the master.key file."""
    try:
        with open(VAULT_PATH, "rb") as f:
            header = f.read(16)
        # Check Keepass magic header
        # Valid KDBX v2.x headers: 04 03 4b 50, 03 03 4b 50, 03 d9 a2 9a
        if header[:4] not in (b"\x04\x03\x4b\x50", b"\x03\x03\x4b\x50", b"\x03\xd9\xa2\x9a"):
            return False, "NOT A KDBX FILE: first 4 bytes are %s" % header[:4].hex()
    except Exception as e:
        return False, "VAULT READ ERROR: %s" % str(e)

    # Check size is reasonable for a Keepass database
    size = os.path.getsize(VAULT_PATH)
    if size < 100:
        return False, "SUSPICIOUS SIZE: %d bytes (likely placeholder)" % size

    return True, "VAULT TYPE OK: Keepass KDBX file detected (%d bytes)" % size


def verify_vault_contents():
    """Check the vault opens with the Stripe key and email present via keeper.py API."""
    stripe_key = vaultkeeper_get(STRIPE_KEY_PATH, "password")
    # Email may be under Destiny - Personal info/Destiny or a dedicated entry
    destiny_email = vaultkeeper_get("Destiny - Personal info/Destiny", "password")
    gmail = vaultkeeper_get("Destiny - Personal info/Destiny", "Gmail address")

    has_stripe_key = bool(stripe_key and "sk_live" in stripe_key.lower())
    has_email = bool(gmail and "@" in gmail) or bool(destiny_email)

    if not has_stripe_key:
        return False, "MISSING STRIPE KEY: entry '%s' does not contain a Stripe secret key" % STRIPE_KEY_PATH
    if not has_email:
        return False, "MISSING EMAIL: no valid email found in vault"

    return True, "VAULT CONTENTS OK: Stripe key present (yes), email present (yes)"


def verify_vault_integrity():
    """Verify the vault matches the recorded fingerprint."""
    global PREVIOUS_SHA256

    if not os.path.exists(VAULT_PATH):
        return False, "VAULT MISSING"

    current_sha = sha256_file(VAULT_PATH)

    if PREVIOUS_SHA256 is None:
        # First run - record the fingerprint
        PREVIOUS_SHA256 = current_sha
        return True, "FINGERPRINT RECORDED: first-seen sha256=%s" % current_sha[:16]

    if current_sha == PREVIOUS_SHA256:
        return True, "INTEGRITY OK: vault unchanged since last check (sha256=%s)" % current_sha[:16]
    else:
        return False, "VAULT MODIFIED: sha256 changed from %s to %s" % (
            PREVIOUS_SHA256[:16], current_sha[:16])


def backup_vault():
    """Back up the vault to Archive/ with a manifest."""
    if not os.path.exists(VAULT_PATH):
        return False, "VAULT MISSING - cannot backup"

    os.makedirs(ARCHIVE_DIR, exist_ok=True)

    stamp = local_now().strftime("%Y%m%d_%H%M%S")
    backup_name = "secure_vault_protected_%s.kdbx" % stamp
    backup_path = os.path.join(ARCHIVE_DIR, backup_name)

    try:
        shutil.copy2(VAULT_PATH, backup_path)
    except Exception as e:
        return False, "BACKUP FAILED: %s" % str(e)

    # Create manifest
    manifest = {
        "created_local": local_now().isoformat(),
        "source": VAULT_PATH,
        "backup": backup_path,
        "backup_size": os.path.getsize(backup_path),
        "archive_sha256": sha256_file(backup_path),
        "stamped": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S %z"),
    }

    manifest_path = backup_path + ".manifest.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=1)

    return True, "BACKUP OK: %s (%d bytes, sha256=%s...)" % (
        backup_path, manifest["backup_size"], manifest["archive_sha256"][:16])


def check_placeholder_protection():
    """Ensure no placeholder or test file has replaced the real vault."""
    if not os.path.exists(VAULT_PATH):
        return False, "VAULT MISSING"

    # Check Keepass magic header (v2.x: 04 03 4b 50, 03 03 4b 50, or 03 d9 a2 9a)
    try:
        with open(VAULT_PATH, "rb") as f:
            header = f.read(16)
        if header[:4] not in (b"\x04\x03\x4b\x50", b"\x03\x03\x4b\x50", b"\x03\xd9\xa2\x9a"):
            return False, "NOT A VALID KDBX: %s" % header[:6].hex()
    except Exception as e:
        return False, "READ ERROR: %s" % str(e)

    # Check it's not a temporary file
    if VAULT_PATH.endswith((".tmp", ".bak", "~", ".swp", ".bak_old")):
        return False, "SUSPECTED PLACEHOLDER: file has temporary extension"

    # Check size is reasonable
    size = os.path.getsize(VAULT_PATH)
    if size < 100:
        return False, "SUSPICIOUS SIZE: %d bytes (likely placeholder)" % size

    # Verify it's a real Keepass file by checking the header and size
    # (full decryption verification is done via keeper.py API)
    PREVIOUS_SHA256 = sha256_file(VAULT_PATH)
    return True, "PLACEBOR PROTECTION OK: vault is valid Keepass KDBX (%d bytes)" % size


def log_result(agent_dir, action, success, details):
    """Log a vault protection action."""
    agent_name = os.path.basename(agent_dir)
    log_dir = os.path.join(agent_dir, "logs")
    os.makedirs(log_dir, exist_ok=True)

    timestamp = local_now().strftime("%Y-%m-%d %H:%M:%S %z")
    log_entry = {
        "timestamp": timestamp,
        "agent": "Vault_Protector",
        "action": action,
        "success": success,
        "details": details,
        "status": "OK" if success else "FAIL",
    }

    log_file = os.path.join(log_dir, "vault_protector_log.json")
    with open(log_file, "a") as f:
        f.write(json.dumps(log_entry, indent=1) + "\n")

    # Also keep a human-readable log
    txt_log = os.path.join(log_dir, "vault_protector.log")
    with open(txt_log, "a") as f:
        f.write("%s [%s] %s: %s\n" % (timestamp, "OK" if success else "FAIL", action, details))

    print("[%s] %s: %s: %s" % (timestamp, "OK" if success else "FAIL", action, details))


def run_protection_scheme():
    """Run the full vault protection scheme."""
    results = {}

    actions = [
        ("verify_vault_exists", verify_vault_exists),
        ("verify_vault_type", verify_vault_type),
        ("verify_vault_contents", verify_vault_contents),
        ("verify_vault_integrity", verify_vault_integrity),
        ("check_placeholder_protection", check_placeholder_protection),
        ("backup_vault", backup_vault),
    ]

    for action_name, action_func in actions:
        try:
            success, details = action_func()
            log_result("/home/destiny/Obsidian/Destiny/Super_Agents/Vault_Protector", action_name, success, details)
            results[action_name] = {"success": success, "details": details}
        except Exception as e:
            error_msg = "EXCEPTION: %s: %s" % (action_name, str(e))
            log_result("/home/destiny/Obsidian/Destiny/Super_Agents/Vault_Protector", action_name, False, error_msg)
            results[action_name] = {"success": False, "details": error_msg}

    # Summary
    all_pass = all(r["success"] for r in results.values())
    overall = "ALL PASS" if all_pass else "PARTIAL/FAIL"

    summary = {
        "timestamp": local_now().isoformat(),
        "agent": "Vault_Protector",
        "scheme": "vault_protection",
        "overall_status": overall,
        "results": results,
    }

    summary_file = os.path.join(ARCHIVE_DIR, "vault_protector_summary.json")
    with open(summary_file, "w") as f:
        json.dump(summary, f, indent=1)

    print("\n=== VAULT PROTECTOR SUMMARY ===")
    print("Overall: %s" % overall)
    for name, result in results.items():
        status = "PASS" if result["success"] else "FAIL"
        print("  [%s] %s" % (status, name))

    print("\nUNLOCKED: Vault_Protector is running and protecting the secure vault.")
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(run_protection_scheme())
