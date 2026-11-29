
┌─────────────────────────────────────────────────────────────────────────┐
│                         Scheduled Jobs (profile: default)               │
└─────────────────────────────────────────────────────────────────────────┘

  3da1020bfd8b [paused]
    Name:      onboarding-continue
    Schedule:  every 15m
    Repeat:    ∞
    Next run:  2026-11-02T22:17:14.374162-06:00
    Deliver:   local
    Last run:  2026-11-02T22:02:14.374162-06:00  ok
    Dispatch:  on time (scheduled 2026-11-02T21:55:56.084836-06:00)
    Execution: completed  ef44ff5d173547748bb6704737e480e8
    ⚠ Last failure at 2026-11-01T16:28:51.134229-06:00: RuntimeError: Model output entered a repetition loop and the stream was cut mid-loop; discarding the degenerate respons… — recovered since

  0f1556e0f324 [active]
    Name:      tidy-scan-repeat
    Schedule:  every 360m
    Repeat:    ∞
    Next run:  2026-11-22T22:19:40.742131-06:00
    Deliver:   local
    Script:    tidy_scan_repeat.py
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T16:19:40.742131-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T16:18:48.377423-06:00)
    Execution: completed  74556b82f988466aa62188e98cc81b7c

  4d6a6b0a299e [paused]
    Name:      lead-reply-watch
    Schedule:  every 30m
    Repeat:    ∞
    Next run:  2026-11-13T21:32:04.239430-06:00
    Deliver:   local
    Script:    lead_reply_watch.py
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-13T21:02:04.239430-06:00  ok
    Dispatch:  on time (scheduled 2026-11-13T21:01:05.570196-06:00)
    Execution: completed  d48cd27d76ae493f98dddeafab8347e8

  bed8a210f4d2 [active]
    Name:      victoria-daily-jobs
    Schedule:  every day at 8am
    Repeat:    ∞
    Next run:  2026-11-23T08:00:00-06:00
    Deliver:   local
    Script:    victoria_daily_jobs.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T08:00:48.988339-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T08:00:00-06:00)
    Execution: completed  c2ae6364a84141c0a8f6c34310159939

  cf8cf4754189 [paused]
    Name:      Burn ban page daily refresh
    Schedule:  every day at 7:30am
    Repeat:    ∞
    Next run:  2026-11-14T07:30:00-06:00
    Deliver:   local
    Script:    burn_ban_daily.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-13T07:30:12.874759-06:00  ok
    Dispatch:  on time (scheduled 2026-11-13T07:30:00-06:00)
    Execution: completed  8c736c273e8445c6b4d37544886275a1

  2a0e60b1146a [active]
    Name:      First-sale watcher (Stripe -> Revenue Ledger)
    Schedule:  every day at 8:00am
    Repeat:    ∞
    Next run:  2026-11-23T08:00:00-06:00
    Deliver:   local
    Script:    first_sale_watch.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T08:00:48.794610-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T08:00:00-06:00)
    Execution: completed  a1a60d394c1c44ceaef66330515e6940

  2449803b8db8 [paused]
    Name:      ozark-whole-system-test
    Schedule:  every 30m
    Repeat:    32/50
    Next run:  2026-11-13T22:01:29.074418-06:00
    Deliver:   local
    Last run:  2026-11-13T21:31:29.074418-06:00  error: RuntimeError: Provider has been unresponsive (no response received) for 5 consecutive stale attempts — aborting this call to avoid an indefinite stall. Switch models or start a new session, then retry.  (4 failures in a row)
    Dispatch:  on time (scheduled 2026-11-13T21:15:28.589568-06:00)
    Execution: failed  7ce72860425a48c5917e33213bc73a0c
    ⚠ Last failure at 2026-11-13T21:31:29.074418-06:00: RuntimeError: Provider has been unresponsive (no response received) for 5 consecutive stale attempts — aborting this ca…

  35be0514081d [active]
    Name:      readiness-check-daily
    Schedule:  every day at 8am
    Repeat:    ∞
    Next run:  2026-11-23T08:00:00-06:00
    Deliver:   local
    Last run:  2026-11-22T15:19:39.075970-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T08:00:00-06:00)
    Execution: completed  8aa0606f2cec401fa022b44ddd0edcec
    ⚠ Last failure at 2026-11-15T08:16:09.877222-06:00: RuntimeError: Provider has been unresponsive (no response received) for 5 consecutive stale attempts — aborting this ca… — recovered since

  65730579e9fa [active]
    Name:      e2e-verification-daily
    Schedule:  every day at 9am
    Repeat:    ∞
    Next run:  2026-11-23T09:00:00-06:00
    Deliver:   local
    Skills:    system-restore-and-verify
    Last run:  2026-11-22T09:15:43.030664-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T09:00:00-06:00)
    Execution: completed  f7842864fba941e6ad65afba70439ae0
    ⚠ Last failure at 2026-11-15T09:16:10.246190-06:00: RuntimeError: Provider has been unresponsive (no response received) for 5 consecutive stale attempts — aborting this ca… — recovered since

  3917dda3ff03 [active]
    Name:      ozark-trend-scouter
    Schedule:  0 8 * * *
    Repeat:    ∞
    Next run:  2026-11-23T08:00:00-06:00
    Deliver:   local
    Last run:  2026-11-22T08:03:02.218905-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T08:00:00-06:00)
    Execution: completed  ec9ab66d64004b55b18f7d85bad96e93

  ed7119f0b16f [active]
    Name:      destiny-work-decision-loop
    Schedule:  0 8,11,14,17,20 * * *
    Repeat:    ∞
    Next run:  2026-11-22T17:00:00-06:00
    Deliver:   local
    Last run:  2026-11-22T14:02:42.503528-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T14:00:00-06:00)
    Execution: completed  1424283de5764aef9c8e49d5055e8494
    ⚠ Last failure at 2026-11-20T11:01:24.946511-06:00: `loop_decision.py run` executed but was blocked twice, so no decision could be queued. — recovered since

  515fef9d6ca8 [active]
    Name:      ozark-maintenance-daily
    Schedule:  0 9 * * *
    Repeat:    ∞
    Next run:  2026-11-23T09:00:00-06:00
    Deliver:   local
    Last run:  2026-11-22T09:01:29.642441-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T09:00:00-06:00)
    Execution: completed  894e15e291fb4630b341720ff3765582

  d7d9e1ca2f50 [active]
    Name:      ozark-maintenance-weekly
    Schedule:  0 9 * * 1
    Repeat:    ∞
    Next run:  2026-11-23T09:00:00-06:00
    Deliver:   local

  cbe3184fbfc6 [active]
    Name:      forecast_daily
    Schedule:  0 9 * * *
    Repeat:    ∞
    Next run:  2026-11-23T09:00:00-06:00
    Deliver:   local
    Script:    forecast_daily.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T09:00:48.645629-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T09:00:00-06:00)
    Execution: completed  d98df06354de414d8f049f352ad4822e

  cf91b5c0db12 [active]
    Name:      curiosity_daily
    Schedule:  0 9 * * *
    Repeat:    ∞
    Next run:  2026-11-23T09:00:00-06:00
    Deliver:   local
    Script:    curiosity_daily.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T09:00:48.417834-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T09:00:00-06:00)
    Execution: completed  d5f5c34862f54207a8ef7b65504f4e8b

  8e886958e737 [active]
    Name:      case_study_review
    Schedule:  30 9 * * 1
    Repeat:    ∞
    Next run:  2026-11-23T09:30:00-06:00
    Deliver:   local
    Script:    case_study_review.py
    Mode:      no-agent (script stdout delivered directly)

  ed191e8778a9 [active]
    Name:      memcheck
    Schedule:  0 9 * * *
    Repeat:    ∞
    Next run:  2026-11-23T09:00:00-06:00
    Deliver:   local
    Script:    memcheck.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T09:00:49.512532-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T09:00:00-06:00)
    Execution: completed  00d4975919b147e4888b6b03c33f821f

  caf94bf1451e [active]
    Name:      learn_cycle
    Schedule:  0 10 * * *
    Repeat:    ∞
    Next run:  2026-11-23T10:00:00-06:00
    Deliver:   local
    Script:    learn_seed.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T15:12:40.890970-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T10:00:00-06:00)
    Execution: completed  61487377423249aa83ac87eb6d8ef0d5
    ⚠ Last failure at 2026-11-22T14:46:26.903197-06:00: Script exited with code 127 — recovered since

  01753f51b9c2 [active]
    Name:      video_labeller
    Schedule:  0 9 * * *
    Repeat:    ∞
    Next run:  2026-11-23T09:00:00-06:00
    Deliver:   local
    Script:    video_labeller.py
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T09:00:48.954330-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T09:00:00-06:00)
    Execution: completed  09090c48768045f58e08b91e4d0e842b

  835ea4ebb1fd [active]
    Name:      thermo_guard
    Schedule:  every 15m
    Repeat:    ∞
    Next run:  2026-11-22T16:46:40.924841-06:00
    Deliver:   local
    Script:    thermo_guard.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T16:31:40.924841-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T16:30:40.382625-06:00)
    Execution: completed  1b463a389ed347328fc44c545bbbdba8

  985784944f38 [active]
    Name:      exam_second_run
    Schedule:  0 10 * * *
    Repeat:    ∞
    Next run:  2026-11-23T10:00:00-06:00
    Deliver:   local
    Script:    exam_second_run.sh
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T10:01:26.558302-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T10:00:00-06:00)
    Execution: completed  a2091d3c22aa415e806c1d965bbd9fda

  a336b0c8bea6 [active]
    Name:      loop_watchdog
    Schedule:  0 * * * *
    Repeat:    ∞
    Next run:  2026-11-22T17:00:00-06:00
    Deliver:   origin
    Script:    loop_watchdog.py
    Mode:      no-agent (script stdout delivered directly)
    Last run:  2026-11-22T16:00:42.984199-06:00  ok
    Dispatch:  on time (scheduled 2026-11-22T16:00:00-06:00)
    Execution: completed  bc5e0c3d8f67471885dc67fa9c3607ce

