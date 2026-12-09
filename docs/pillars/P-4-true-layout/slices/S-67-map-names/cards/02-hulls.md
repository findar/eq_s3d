# 2 — Hulls and failed traces

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-67-Req-2](../requirements.md#s-67-req-2). A failed outline trace falls back to layers from the rooms; a wrapping
District's hull is clipped where it meets a neighbour.

## Done when
- [x] A test forces a trace failure and finds the layers; over districted seeds 1-40 no two hulls overlap (a test).
- [x] Map file time before and after in the commit (no slower than 5%); quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 44b6355 · quick ✔ 3653 passed; full ✔ 5183 passed (lead batch `8a267e0`)
