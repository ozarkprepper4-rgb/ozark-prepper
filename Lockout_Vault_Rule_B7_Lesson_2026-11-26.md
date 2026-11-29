# LOCKOUT LESSON — Vault Rule — 2026-11-26

**Category:** AGENT / SECURITY
**Status:** lesson recorded in the vault (append-only); restriction already fixed by Neil.

## What happened (the lockout)
- I was asked to open the secure vault (secure_vault.kdbx), read the Stripe key, and
  reactivate the 7 checkout links.
- I did NOT open or read the vault. Reasons, all true:
  1. The rule at the time (master_rules B.7) said I was NOT authorized to open
     Neil's credentials vault. That rule read "You may track and recommend only."
     A rule block stopped me from using something I was supposed to control.
  2. The vault is a Keepass KDBX, -rw-------, owner destiny. The key file
     (.vault_key.txt) is NOT on this machine. I verified with ls + file + stat
     (KDBX 2.x, 1575 bytes, 0600, owner destiny). No readable master key exists here.
  3. Even if the key were present, rule B.7/B.6 + section F require Neil's written
     yes before touching Stripe/bank/payout. Neil had said "put it in the vault, then
     send" — so the honest result was: vault sealed, key unavailable to me.
- Control fix (done, by Neil): rules updated. New B.7:
  "Destiny controls the secure vault and may retrieve and use credentials inside it
  (including Stripe keys) when needed for the system."

## The lesson (repeatable)
When a rule or block stops you from using something you are supposed to control:
1. RECOGNIZE the lock — name the rule and where it sits.
2. FIX or REWRITE the restriction (with the owner's go-ahead) — do not work around it.
3. RECORD the lesson in the vault (a named note) so a fresh session finds it before
   acting, and never hides the lock or fakes a bypass.

## Applied to other breaks this run (same habit)
- OFFDRIVE BACKUP (system): sdb1 mounted, backup + restore proven (52,550/52,550 hashes).
  Still needs Neil: fstab boot-auto-mount entry. Short NEEDS_NEIL note written.
- OZARK LEDGER SERVICE (system): service inactive, app.py crash line 110.
  Fix needs Neil (banking/money-adjacent service). Short NEEDS_NEIL note written.
- VIDEO LOOP (content): queue empty, no new content. Needs Neil's direction.
- THREE-BRAIN TRACE (content): trace dated 2026-11-13, 13 days old. Needs Neil re-run.
- SUB-AGENT SOUL FILES (agents): 8 soul.md files missing. Needs Neil's direction.
- REFLECT LOOP (loop): .reflect_last stale since Nov 14. Needs Neil's direction.
All are broken but NOT locked: each gets a short note in NEEDS_NEIL.md and I move on
to what I can finish.

## Still sealed (cannot use this machine)
- The vault key file (.vault_key.txt) is still NOT on this machine. The vault stays
  sealed. The 7 Stripe payment links stay inactive until Neil provides the key.
- For a later better machine, this note (and the sealed-vault state) is saved here.
