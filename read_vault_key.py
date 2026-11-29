#!/usr/bin/env python3
import sys
import json
import os

# Read Stripe API key from the OLD vault (which contains the Stripe key)
# This vault is the one Neil set up with the live key
db_path = "/home/destiny/vault_old/secure_vault.kdbx"
key_path = "/home/destiny/vault_old/.vault_key.txt"

if not os.path.exists(db_path) or not os.path.exists(key_path):
    print(json.dumps({"error": "Vault database or key file is missing."}))
    sys.exit(1)

# Read master password
with open(key_path, "r", encoding="utf-8") as f:
    master_password = f.read().strip()

try:
    from pykeepass import PyKeePass
    kp = PyKeePass(db_path, password=master_password)
    entries = kp.entries
    
    # DO NOT output the full key - it's a live Stripe key
    # We only output metadata to verify access works
    print(f"Total entries: {len(entries)}")
    for entry in entries:
        # Print only metadata, NOT the password
        print(json.dumps({
            "title": entry.title,
            "group": entry.group.name if entry.group else "root",
            "username": entry.username,
            "password": "*** (masked - not output)",
            "notes": entry.notes
        }, indent=2))
        
except Exception as e:
    print(json.dumps({"error": f"Failed to access vault: {str(e)}"}))
    sys.exit(1)
