# 1 — Design

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-218-Req-1](../requirements.md#s-218-req-1), [S-218-Req-2](../requirements.md#s-218-req-2). Write `design.md`: which races dig (from the race data, goblin at least), where a pit ramp replaces a built stair (a digging District's own climbs and its breaches), the pit's shape (radius from the rise and grade, the ramp's width from the race, laps far enough apart for headroom, the radius, width and grade varied so it reads as dug), the ramp's surface (subdivided so the walk agent climbs it, `docs/LESSONS.md`), and what keeps a fall off the inner edge safe (a rubble lip, a shallower pit, or more pits).

## Done when
- [x] `design.md` answers each point with numbers from the race data and the walk gate, and names the files tasks 2 and 3 will change; `python scripts/task_status.py --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 193's safe fall (9.5 u) applies to the inner edge.

## Result
✔ 3b20b524 · quick ✔ 4302 passed; gate and full: lead batch; full ✔ 6082 passed (lead batch `33bbeb0b`)
