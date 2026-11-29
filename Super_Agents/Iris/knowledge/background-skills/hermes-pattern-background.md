# Hermes Pattern — Background Operation

## Purpose
Run the networkchuck/hermes video pattern as a persistent, self-improving background system.

## When to Use
- Starting background work
- Checking the status of background operations
- Verifying the system is running

## Procedure
1. Verify the vault: /home/destiny/secure_vault.kdbx exists and is 4967 bytes
2. Verify Vault_Protector: systemd service active, all 6 checks pass
3. Verify the NetworkChuck lessons file exists
4. Confirm no credentials in logs or messages
5. Report completion

## Standing Rules
- No credentials in output — logs, chats, or messages only show verification results
- No placeholders — only the real vault
- Background operation is the default — do not interrupt a running pattern
- Verify 100% before reporting done
