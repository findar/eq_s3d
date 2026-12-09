# 1 — Reroll first

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-112-Req-1](../requirements.md#s-112-req-1). Let a reroll's floor check load just its own room's floor ahead of the warm.

## Done when
- [x] Timings: show, open at once, reroll at once, before and after (3 rounds on a fresh server); verdicts identical.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ f4c69a09 · reroll at once after show and open, 3 fresh-server rounds each: new seed 3.12/3.08/3.22 s to 0.78/0.72/0.76 s; the build's seed (cut, moved) 3.49/3.43/4.17 s to 2.88/2.87/2.95 s; verdicts identical; local look sound on 464 rerolls of 8 builds (384 skip the whole floor) · quick ✔ 4057 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
