# 1 — Fewer triangles

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-211-Req-1](../requirements.md#s-211-req-1). Test a tree's footprint once per tree (its trunk's and canopy's own shapes, or only the triangles a walkable pixel can meet) instead of every triangle, keeping every footprint and verdict identical; if it can't be exact, say so with numbers.

## Done when
- [x] Dense trees at huge, seeds 1-5, profiled alone before and after; every footprint identical (hash); step 188's sweep identical; `tests/test_gate_footprints.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 205's archive has the profile and what was tried.

## Result
✔ 0a57a333 · quick ✔ 4257 passed; test_gate_footprints.py 35 passed; 46 of 46 identical; gate and full: lead batch; full ✔ 6006 passed (lead batch `da24eab6`)
