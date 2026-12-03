# 1 — Keep labels apart

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-152-Req-1](../requirements.md#s-152-req-1). After each label is placed, move a label that overlaps one already placed to its region's next free spot (inside its own region where it fits).

## Done when
- [x] A sweep over step 45's seeds and every zone type: overlapping label pairs before and after (0 after); a test that fails on master; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 45's archive has the label rules.

## Result
✔ ddc31558 · quick ✔ 4137 passed; gate and full: lead batch. Step 45's scan (480 District builds) + 30 dungeon/city/wilderness: District-other label pairs 4540 → 0, District-District 0 → 0; no goldens hold the layered map, none recaptured; full ✔ 5859 passed (lead batch `a5b57c39`)
