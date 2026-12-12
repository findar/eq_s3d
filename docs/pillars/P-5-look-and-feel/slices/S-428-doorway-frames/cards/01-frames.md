# 1 — Frames only for doors, in a doorway material

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-428-Req-1](../requirements.md#s-428-req-1), [S-428-Req-2](../requirements.md#s-428-req-2). Decide which frames stay: a frame where a Gate's door stands (the SQL's door rows), and a frame kept as a Door_Spot only where the rules want one; every other frame becomes a plain doorway (form none, or a seam if the look changes). A kept frame takes a doorway material distinct from both rooms' walls, chosen per theme from pack textures (no new client art). Keep the gate's clear width and height.

## Done when
- [x] Over seeds 1-160 (nine races at home theme and the twelve unraced themes, 12 rooms, moderate): frames before and after, how many stand at a Gate's door, and that no kept frame shares its material with either room's wall (a test); walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; fidelity in band; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Don't touch the liquid sections of `generators/textures/` or `rules/` (another session owns liquids).

## Result
✔ be4b8dd2 · quick ✔ 5603 passed; gate and full: lead batch; batch `2dce522f` gate ✔ 855 passed, full ✔ 7827 passed
