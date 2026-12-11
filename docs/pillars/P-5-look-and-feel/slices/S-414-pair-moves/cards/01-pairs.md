# 1 — Move both corridors of a clash, raced and unraced

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-414-Req-1](../requirements.md#s-414-req-1). Attribute step 413's remaining 205 drops (its probe `F:\Dev Projects\eq_s3d-scratch\s413\probe413.py`) by cause, then try, in order before a drop: moving both links' doors as a pair, rerouting the stair in the way, a detour that steps round the other corridor. Then let unraced zones take step 413's moves and these (their goldens move; name what moved).

## Done when
- [ ] Conflict drops by cause and link fidelity per race and for unraced themes, master against after, pooled over seeds 1-160 (step 411 decision: noise about 0.0035): drops falling, no race or theme falling past the band; walk and quality 200/200 on seeds 1-20 and walk at least master on 21-80; `pytest tests/test_vertical_build.py -k dragon` under heavy.py passes; quick tier green; goldens and `python scripts/record_rooms.py` / `record_worlds.py --check` re-recorded with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 413's archive and its gate fix (`68a81715`: a moved pair within the straight slack is lined up); never loosen a check or swap a seed except as AGENTS.md allows with proof.

## Result
✔ fdd79eba (raced only; unraced left, archive decision 3) · quick ✔ 5383 passed; gate and full: lead batch; batch 3c1c2fbc gate ✔ 855 passed, full ✔ 7613 passed
