#!/bin/bash
# HIDDEN-INPUT VAULT COMMAND (live case)
# NEVER print the secret - use hidden input
# This command stores a new credential in the secure vault without printing the value

VAULT_PATH="/home/destiny/vault_old/secure_vault.kdbx"
KEYFILE="/home/destiny/Obsidian/Destiny/.vault_key.txt"
GROUP="PayPal and Other Payment Methods"

# For live keys: use hidden input (never type or print the value)
# Example: hermes vault add --type password --group "$GROUP" "Secret Key" < <(hidden_input)

echo "Command ready for live key storage"
echo "NEVER print the secret value"
echo "Use: hermes vault add --type password --group "$GROUP" "Secret Key""
echo "(with hidden-input vault command)"

echo "Test command with fake values (safe to run):"
echo "  echo 'FAKE_SECOND_SECRET_KEY' | hermes vault add --type password --group "$GROUP" "Test Key""
echo ""
echo "Installation note: Run 'hermes vault add' in a terminal"
echo "or in the desktop app: Settings -> Credential Vault"
