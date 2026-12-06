# 1 — Caps read the built run

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-260-Req-1](../requirements.md#s-260-req-1). Measure a straight ramp's run plane to plane (the run step 256 builds), in all three caps from one shared helper, so a rise at the cap ramps at 0.5 at most.

## Done when
- [x] Dungeon, cave graph and warren graph seeds 1-10: every built corridor's grade at most 0.5 (a check named in the commit); `tests/test_resize.py`, the edit and layout tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [docs/LESSONS.md](../../../../../LESSONS.md) on bounding elevation by the run.

## Result
✔ fed83dba · quick ✔ 4669 passed; gate and full: lead batch; full ✔ 6442 passed (lead batch `fdf1d52b`)
