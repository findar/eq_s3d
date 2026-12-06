# 1 — Blend paths and edges

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-274-Req-1](../requirements.md#s-274-req-1). Find where a wilderness draws a path's and a District's open-edge material on the ground, and give the quads where they meet the ground beside them a blend material as step 268 does for two ground layers (weight per vertex, step 272's wall rule kept); a District's walled or hard edge stays hard.

## Done when
- [x] Wilderness seeds 224 and 31337, and an outdoor dungeon seed with a path: every quad where a path or open District edge meets ground carries a blend material (counts before and after in the commit); no blend quad over 75 degrees; the walk gate reaches what it did; the wilderness, TER and ground blend tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 247's design table; step 272's archive (the wall rule).

## Result
✔ d09c1d45, d5422be9 · quick ✔ 4721 passed; related files 1117 + 42 passed; gate and full: lead batch; full ✔ 6504 passed (lead batch `621796e9`)
