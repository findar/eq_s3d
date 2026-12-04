# 1 — Fewer lay-outs

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-199-Req-1](../requirements.md#s-199-req-1). Find why `plan_dungeon` lays out again (each try's reason), and skip or reuse the tries whose answer is already known, keeping every zone byte-identical.

## Done when
- [x] Outdoor dungeons of 12 and 30 rooms at seeds 1-20 timed alone before and after; `layout_in_envelope` calls per seed before and after; every spec identical (hash).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 195's archive has the profile.

## Result
✔ a2e9659f · no change: every lay-out's answer is only known by laying it out (traced: 0 repeats over 40 outdoor, 8 giant, 4 dragon builds); the remaining cut needs generators/layout.py and changes zones (Follow-up 1); full ✔ 5970 passed (lead batch `41bfb667`)
