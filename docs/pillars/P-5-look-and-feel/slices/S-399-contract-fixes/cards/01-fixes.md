# 1 — Fix the non-slot breaches

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-399-Req-1](../requirements.md#s-399-req-1). For each family, find the root cause in `draw_outline` (`_door_steps` only puts back the wander's points; the collar and Throat meet a door but the floor beside them can stay under 4 H; the wander keeps the fill asked less `WANDER_TAKE`, not `FILL_FLOOR`; the sliver at the `sliver-voronoi` pin) and fix it there, keeping today's look: the fix moves only the walls the breach is about. Unmark each pin as it passes; never widen `KNOWN` or loosen a rule.

## Done when
- [ ] Pins `lip-*`, `narrow-*`, `fill-voronoi`, `sliver-voronoi` pass and are unmarked; `KNOWN` loses `lip`, `narrow`, `fill`, `sliver`; step 396's 2000-draw sweep (`F:\Dev Projects\eq_s3d-scratch\s396\`) re-run with breaches by rule before and after in the commit; `pytest tests/test_outline_contract.py --hypothesis-profile thorough` clean of those rules; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 396's [archive](../../S-396-shape-contract/archive.md) follow-ups; steps 386-388's lip and door-wander fixes (their archives); [low poly](../../../../../LESSONS.md).

## Result

✔ 45c522b4 (with 48c8d2d0) · sweep lip 19→0, narrow 10→0, fill 2→0 · quick ✔ 5257 passed (1 failure, test_district_decor stage hand-off, fails the same at 152d3084); gate and full: lead batch; batch e00bbb39 gate ✔ 855 passed, full 7485 passed, 1 failed (w11 rough wall edge, fixed forward in d230cfca; re-run in the 400-401 batch); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
