# 2 — Wall Props

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-112-Req-2](../requirements.md#s-112-req-2). Try a wall Prop that cuts floor at the next wall spots its rule allows before dropping it.

## Done when
- [x] Wall Props dropped before and after over seeds 1-40 of dungeon, temple, city and outdoor dungeon; every build passes the gate; same seed same Props.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ bb327c18 · seeds 1-40 of dungeon, temple, city, outdoor dungeon: 0 Props dropped before and after (0 wall), all 160 pass the gate, same Props by model and place; a said wall cut moves (test) · quick ✔ 4057 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
