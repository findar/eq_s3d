# 2 — Seed 403's extra band

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-78-Req-3](../requirements.md#s-78-req-3). Find why seed 403 gets a fourth band and fix that cause.

## Done when
- [ ] `test_elevated_box_builds_have_one_band` passes with seed 403 in it; other plans unchanged (count).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
Open: the cause is in `generators/outline.py` (step 79's) and the regression goes in `tests/test_corridor_clearance.py` (step 81's); see [archive](../archive.md) decision 4.
✔ `ab4f5cc` (step 79) · seeds 142 and 175: 3 bands on 3 Levels; full ✔ 5561 passed (lead batch `c4e06901`)
