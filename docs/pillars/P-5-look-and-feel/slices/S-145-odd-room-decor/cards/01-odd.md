# 1 — Odd rooms

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-145-Req-1](../requirements.md#s-145-req-1). Rebuild both rooms (step 140's archive names them: temple_human_hewn room_1 with a fifth door, room_2 with only E and W doors) as fixtures, then fix the light set's symmetry and let an altar's dressing reach spots off the walkway (or a farther ring) where the near ring is all walkway.

## Done when
- [x] Both rooms as fixtures, each failing on master's placement and passing after; `test_decor_placement.py` passes; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 140's archive Follow-ups and decision 8 describe both rooms.

## Result
✔ 70559759, 3cc97e34 · quick ✔ 4126 passed; gate and full: lead batch (TOMB golden recaptured); full ✔ 5844 passed (lead batch `3cd69202`)
