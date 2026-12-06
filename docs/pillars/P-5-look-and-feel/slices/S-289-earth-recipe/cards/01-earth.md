# 1 — Paint earth

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-289-Req-1](../requirements.md#s-289-req-1). Add an `earth` recipe family (packed dirt: fine grain, small pebbles, soft value noise, no facets), graded toward the theme's classic dungeon floor stats like the others, and make `COVER_RECIPES['dirt']` use it.

## Done when
- [x] The earth recipe is tileable and within the conformance band (a test); a recipe-mode covered dirt floor draws it (step 285's test); the texture, conformance and covered tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 285's archive.

## Result
✔ ac18e77d · quick ✔ 4855 passed; related files in full 160 passed; no golden moved; gate and full: lead batch; full ✔ 6665 passed (lead batch `375f5ffe`)
