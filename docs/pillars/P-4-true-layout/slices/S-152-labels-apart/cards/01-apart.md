# 1 — Keep labels apart

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-152-Req-1](../requirements.md#s-152-req-1). After each label is placed, move a label that overlaps one already placed to its region's next free spot (inside its own region where it fits).

## Done when
- [ ] A sweep over step 45's seeds and every zone type: overlapping label pairs before and after (0 after); a test that fails on master; goldens recaptured and listed.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 45's archive has the label rules.

## Result
