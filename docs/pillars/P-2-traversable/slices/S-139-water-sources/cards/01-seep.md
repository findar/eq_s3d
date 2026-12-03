# 1 — Seep source

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-139-Req-1](../requirements.md#s-139-req-1), [S-139-Req-2](../requirements.md#s-139-req-2). Survey how a few stock zones start a waterfall (a lip, a crack or a pipe in a wall; how the sheet leaves it: curved over the edge or straight). Then give the seep a source on the shaft wall away from the stair leg, under the ceiling: a lip or notch in the wall, and the water sheet curving out over its edge in a few segments (a rounded quarter profile) before it falls as the pillar. Give a stream's spring head a matching small source where the channel starts. Water stays passable and the swim's surface and pool are unchanged.

## Done when
- [x] The stock survey's numbers (lip depth, how far the sheet curves out, how many segments) in the commit message.
- [x] Over step 125's 160 plans: seeps and streams counted, every build passes the gate, the gate reports identical to master's.
- [x] Goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 125's archive has the 160-plan sweep; S-136 also edits `generators/shafts.py` (`shaft_fits` and the share only): stay out of those.

## Result
✔ 3b2ae9ea · quick ✔ 4125 passed; gate and full: lead batch
