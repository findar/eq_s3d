# 1 — Sync after edits

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-161-Req-1](../requirements.md#s-161-req-1). After `remove_room` and `add_room`, rebuild each District's records from what is left (re-picking an entrance, climax or Threshold that is gone, as the layout picks them) and recompute `graph_depth`; `add_room` sets the new room's `district`.

## Done when
- [x] A districted zone with each record removed in turn: every record valid after, a test that fails on master; `graph_depth` matches a fresh BFS after each edit; the edit tests pass.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 85's archive has the room edits; step 80's the District tint.

## Result
✔ e11b6082 · quick ✔ 4153 passed; gate and full: lead batch (code already right: test only); full ✔ 5874 passed (lead batch `095e9248`)
