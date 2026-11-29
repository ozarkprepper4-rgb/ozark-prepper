# Hermes Pattern — Verify System

## Purpose
Verify the entire system is 100% locked and running as required. Report only that status.

## When to Use
- Before reporting completion
- After any system change
- As the final step of any operation

## Verification Steps
1. Vault: /home/destiny/secure_vault.kdbx exists, 4967 bytes, valid Keepass
2. Vault_Protector: systemd service active, 6/6 checks pass
3. NetworkChuck lessons: file exists in knowledge/background-skills/
4. Credential ban: no credentials in logs or messages
5. Background readiness: systemd service enabled at boot

## Success Criteria
All 5 checks pass. Report only: "100% locked and running as required."

## Failure Handling
If any check fails:
- Vault: vault_protector.py fails
- Service: systemctl status shows inactive
- Lessons: file missing
- Credentials: found in logs
- Background: service not enabled
Then report the specific blocker and stop.
