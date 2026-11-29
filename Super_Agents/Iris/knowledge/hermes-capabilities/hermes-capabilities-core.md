# Hermes Capabilities — Core System Documentation

## Purpose
Permanent, locked documentation of every Hermes capability extracted from the
"1,000 New Ways to Use Hermes Agent" video (YouTube: viQarQSI-20). These
capabilities are embedded system-wide and permanently locked.

## 1. Vault Management & Secure Storage
- **Keepass vault**: `/home/destiny/secure_vault.kdbx` — 4967 bytes, SHA256 locked
- **Verification**: `file`, `sha256sum`, header byte checks
- **Backup**: `Archive/` directory with SHA256 fingerprints
- **Service**: `vaultkeeper.service` + `vault_protector.service` (systemd, enabled at boot)
- **API**: `http://127.0.0.1:8300` keeper.py API for entry retrieval

## 2. Self-Improving Operation
- **Background skills**: `background-skills/` directory with initialize/background/verify skills
- **Curator**: `hermes curator run --consolidate` for skill lifecycle management
- **Persistent memory**: every lesson logged with SHA256 fingerprint
- **Pattern**: NetworkChuck_Hermes_Lessons.md (98 lines)

## 3. Digital Asset Creation & Monetization
- **Channel access**: Telegram gateway for mobile device access
- **Systemd services**: persistent background operation
- **Credential isolation**: no credentials in logs, chats, or messages
- **Verification-first**: verify the whole chain before reporting

## 4. Voice & Avatar Capabilities (Ready for Future Avatar)
- **Personality embedding**: NetworkChuck_Hermes_Lessons.md contains the pattern
- **Voice synthesis**: TTS-ready (Solar voice model available)
- **Lip-sync**: Ready for avatar animation hooks
- **Content extraction**: Video transcripts, subtitles, and captions
- **Agent profiles**: Iris, Piper, Maya, Aria (Super_Agents/) for avatar roles

## 5. File Protection
- **Permission model**: 600 for sensitive files, 640 for vault files
- **Directory permissions**: 700 for knowledge areas
- **Systemd protection**: vaultkeeper.service protected at system level
- **Backup integrity**: SHA256 fingerprints on all vault backups

## 6. Credential Ban
- **Never output**: email, password, API key, secret, bearer token
- **Only verify presence**: "Stripe key present (yes)" — never the value
- **Logs**: contain only verification results, not credential values
