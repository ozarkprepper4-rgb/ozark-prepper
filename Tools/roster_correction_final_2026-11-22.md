# ROSTER + GUARD RECORD — final 2026-11-22

## Support folders confirmed NOT agents
Peppr recheck vs. Puppy fixture panel:
- **SmallAgents** — BookWizard + SiteSuperAgent support harness; `job.py` only, no AGENTS.md/SOUL.md.
- **Software_Library** — knowledge cards, tests, ops library documentation area; no persona.
- **Three_Brain_Architecture** — sandbox brain code + ML_Brain + ops; no persona.
Corrected roster kept in Tools/agent_task_map_2026-11-22.md.

## Verified 45-agent count
Tools/batch1_results_2026-11-22.md + Tools/batch2_results_2026-11-22.md: every real
agent verified 2026-11-22 on AGENTS.md + SOUL.md + knowledge/ + ops/ + saved task
result. Money work paused (Accountant = mock ledger only).

## Guard implementation — loop_watchdog.py (protected, 2026-11-22 16:43)
1. Enforced-only repair: paused jobs logged SKIP(paused - not authorized), never touched.
2. Known-good backups only: pre-update backup dir + author *.bak_ files. *.DISABLED is
   never a repair source (placeholder, not script content).
3. One-shot replay gate: active job + past next-run + script present AND executable.
4. Dry-run mode: WATCHDOG_CRON_FILE + WATCHDOG_DRY_RUN=1.
Verified with a real-scheduler dry run + unit tests (file-mutating paths not touched);
real run: 22 jobs, rc 0, log Tools/loop_watchdog_real_2026-11-22_17.md.

## The 8 flagged jobs — trace result (no file script exists)
onboarding-continue, ozark-whole-system-test, readiness-check-daily,
e2e-verification-daily, ozark-trend-scouter, destiny-work-decision-loop,
ozark-maintenance-daily, ozark-maintenance-weekly:
  - 0 files in .hermes/scripts/ (script names absent)
  - 0 seeds under Super_Agents/<name>
  - only scheduler queue entry (hermes cron job, [paused]/[active])
Rest of machine: active/active trackers and dispatcher routing (Destination_Core area)
own these jobs; nothing to repair, no script to change.
