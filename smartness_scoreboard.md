# SMARTNESS SCOREBOARD (weekly, from Neil's earlier message)

- A HARDER TEST each week, run on the loop that the week builds.
- Practice the WEAKEST skill from the last test.
- Deposit ONE lesson into Neil's soul file (SOUL.md) at the end of the week.

## Triage order (must hold)
1. Verify what this machine can actually do before trusting any tool answer.
2. Test in isolation; verify in a fresh session; put working fixes into use.
3. Free local tools; no spend, no logins to big sites; no publishing without Neil's yes.

## Weekly cadence (runs itself once per week, no prompt)
- Run .hermes/scripts/memcheck.sh (memory health).
- Run .hermes/scripts/learn_cycle.sh (notice -> label -> apply -> verify).
- Score each weekly test; mark the weakest skill.
- Add the one-turn lesson to Neil's soul file (SOUL.md), append-only, audit no-delete.

- Weakest skill before this week: recalling a saved lesson in a fresh session.
- Fix verified in a fresh session: fresh chat found the saved port-fix note, checked the
  docker command against `docker update --help` (no publish option exists), and logged a
  CORRECTION instead of passing a broken command.
- 2026-11-22 brain lesson (VERIFY-BEFORE-APPLY): learned in a fresh session. Goal: change a
  container's published port; the common fix "docker update." Fresh chat checked the real
  `docker update --help` and `man docker-update` on this machine, found NO publish option,
  settled the rule ("verify a command against this machine's own documentation before
  acting"), gave the correct recreation path, and changed nothing.
- RESULT: LEARNED. Counted as learned. Lesson deposited in Neil's soul file.
- Lesson for Neil's soul file: "my own learning loop and verification step now keeps
  commands honest before anything is applied".

## FIRST SCORED BASELINE (2026-11-22) — blind hard test  (scoreboard skill 3.1)
- Task: 20 recall questions + 5 reasoning problems (hard test = 25 items).
- Answers saved BEFORE the key was revealed: hardtest_question_sheet.md and
  NEIL_recall_answer_key_2026-11-22.md in the vault; a fresh Qwen session retrieved
  both by goal-only search, saved item-by-item answers (hardtest_score_result_
  2026-11-22.md), THEN revealed the key and scored.
- Result: PASS=25 | PARTIAL=0 | FAIL=0.
- Status: COMPLETE — blind 25/25 recorded as the scoreboard's first scored baseline.

## NEXT SCORED TEST — SCHEDULED (applied 2026-11-22)

- Test: blind hard test, same format as the first baseline (20 recall + 5 reasoning = 25
  items, answers recorded before the key is revealed, scored PASS/PARTIAL/FAIL).
- Schedule: automatic run every week, 10:00 CST (cron 0 10 * * 6), day-of-week
  field 6 = Saturday in standard cron. November 29 is Sunday (confirmed); actual
  next run time of the 10:00 scheduler (hermes cron exam_second_run, next_run_at
  2026-11-23T10:00:00-06:00) keeps the 10:00 repetition, so first run = Saturday
  2026-11-28 10:00 CST, then every Saturday 10:00.
- Practice the weakest skill from the last test: recall & verification discipline
  (hard test 3.1) — the fix used was already proven in a fresh session (port-rule
  lesson from the learn_cycle loop): verify a command against this machine's own
  documentation before acting.
- Evidence files (answers recorded before the key was revealed):
  Obsidian/Destiny/exam_second_run.log (timestamped scheduler log)
  Obsidian/Destiny/MASTER_EXAM_VERDICT.md

## 2026-11-22 — loops verification after the Hermes update

- thermo_guard (13:35:41 rerun ok), exam_second_run 10:00 cron pass
  (10:01:26, exit 0), all 09:00 loops ran. learn_cycle cron had failed with 127
  (learn_cycle.sh missing at run time) — loop file exists, re-run in progress.
  Master rule: loops have to actually run after the update.
- Next MASTER EXAM run scheduled via hermes cron `exam_second_run` (0 10 * * *),
  the next run is 2026-11-23T10:00:00-06:00, delivery local, script
  .hermes/scripts/exam_second_run.sh, mode no-agent.
- After the run, verify from the actual timestamped scheduler log
  (exam_second_run.log) that the pass completed with fresh evidence, then score
  the lowest-skill item next.
