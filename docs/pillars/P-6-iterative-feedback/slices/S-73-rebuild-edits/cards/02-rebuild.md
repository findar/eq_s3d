# 2 — Rebuild correctness

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-73-Req-2](../requirements.md#s-73-req-2). Keep purpose and lock edits through a `rooms_seed` rebuild; put the regions in the shell key; move a rerouted shaft's water region with its corridor.

## Done when
- [x] A test for each: edits survive, a shell is never reused across differing regions, a rerouted shaft's region sits on its new corridor.
- [x] Builds with no edits byte-identical (a sweep's count in the commit).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 68b7718 · quick ✔ 3851 passed; full ✔ 5226 passed (lead batch `e1e05dd6`)
