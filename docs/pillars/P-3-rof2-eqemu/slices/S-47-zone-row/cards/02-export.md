# 2 — The export sets the zone row

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-47-Req-2](../requirements.md#s-47-req-2). The exported `UPDATE zone` sets the measured values for the build's zone
type and enclosure (an outdoor dungeon is outdoor; its interior isn't a zone of its own).

## Done when
- [x] A test exports each zone type and finds the group's values in the SQL; the existing SQL tests pass unchanged
      otherwise.
- [ ] Quick tier; the full suite alone at close (`scripts/heavy.py`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result

✔ 0e0aee2 · quick 3404 passed, 4 failed (MemoryError under another worktree's run; pass alone)
