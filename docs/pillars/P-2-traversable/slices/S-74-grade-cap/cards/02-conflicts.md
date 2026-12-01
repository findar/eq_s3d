# 2 — Conflicts on the path

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-74-Req-2](../requirements.md#s-74-req-2). Measure the winding path's segments, not the straight route.

## Done when
- [x] A test with a winding corridor that crosses a room only off its straight line finds the conflict; gate verdicts over seeds 1-40 before and after in the commit.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ `b4e3ca9` · seeds 1-40: 120 of 120 pass before and after; quick ✔ 3836 passed; gate and full: lead batch; full ✔ 5226 passed (lead batch `e1e05dd6`)
