---
name: memory-curation
description: Keep memory files small and useful. Merge old lines instead of adding. Never store one-time events.
---

# Memory Curation Skill

## Rule
Memory files have small hard limits. When a memory file is nearly full,
merge or tighten old lines instead of adding new ones. Keep only stable facts
about Neil and this setup. One-time events do not belong in memory.

## Steps
1. Read the memory file you are about to touch.
2. Find old lines that are no longer true or that happened only once.
3. Merge them into one short line (same topic, same time).
4. Then add the new stable fact.
5. Show the file size and line count before and after.

## Test
Run: len(memory file lines) check. If lines grew over the limit, run the
merging step again until they are within limits.

## Notes
- Stable: who Neil is, health basics, this machine, standing rules.
- Not stable: today's jobs, today's wins, one-time notes.
