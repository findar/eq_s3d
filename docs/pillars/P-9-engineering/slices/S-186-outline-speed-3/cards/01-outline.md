# 1 — Outline checks

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-186-Req-1](../requirements.md#s-186-req-1). Profile `outline_checks` on the rough seeds 1-5 (time alone too, not only under the profiler), and cut the per-call graph setup, the seam sort and the containment test, keeping every verdict identical.

## Done when
- [x] Rough seeds 1-5 timed before and after; every gate verdict identical over step 163's set (the count named).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 163's archive has the profile.

## Result
✔ a3a49550 · quick ✔ 4197 passed; gate and full: lead batch; full ✔ 5926 passed (lead batch `d4904798`)
