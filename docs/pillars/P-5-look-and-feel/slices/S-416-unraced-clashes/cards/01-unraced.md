# 1 — Turn the moves on for unraced zones

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-416-Req-1](../requirements.md#s-416-req-1). Drop step 414's raced-only gate. Order the moves so facing rooms keep a straight corridor (a door move first, a U-route last). Then take the 22 failing tests one at a time: a re-pin with proof the old seed lost its case and assertions unchanged, or a real change named in the commit (`test_jittered_facing_rooms_get_a_straight_corridor[731402518]` and `test_v6_one_level_stacking_on_is_step6` first).

## Done when
- [x] Conflict drops and link fidelity per unraced theme and per race, master against after, pooled over seeds 1-160 (noise about 0.0035): unraced drops well under 332, no theme or race falling past the band; walk and quality 200/200 on seeds 1-20 and walk at least master on 21-80; `pytest tests/test_vertical_build.py` under heavy.py passes; quick tier green; each re-pin's proof in its commit body; goldens and `python scripts/record_rooms.py` / `record_worlds.py --check` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 413's and 414's archives (the line-up fix `68a81715`, the full-width stair lanes); never loosen a check or swap a seed except as AGENTS.md allows with proof.

## Result
✔ 82f38f1d, b461c0b5 · quick ✔ 5388 passed; gate and full: lead batch; batch f66b00fd gate ✔ 855 passed, full ✔ 7637 passed
