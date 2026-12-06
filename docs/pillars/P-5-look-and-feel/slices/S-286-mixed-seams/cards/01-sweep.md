# 1 — Sweep mixed plans

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-286-Req-1](../requirements.md#s-286-req-1). Run `transitions.wall_seams` over the transition tests' `_mixed` plans at 16 rooms (seeds 1-10) and the raced graph plans (seeds 2001-2010); report seams per build and their distance from the door line; any off the line becomes a named follow-up (a fix outside this task's Owns).

## Done when
- [x] The sweep in the commit (corridors between wall materials, seams, worst distance); a test pinning that every seam is within 1 u of its door on those seeds, or the off ones named as follow-ups; the transition tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 280's archive.

## Result
✔ 9ed9b279 · 163 seams on line (_mixed 1-10, giant 2001-2010); district plan's 8 off named as a follow-up; transition tests 49 passed; quick ✔ 4800 passed; gate and full: lead batch; full ✔ 6641 passed (lead batch `2b68979b`)
