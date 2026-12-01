# 1 — The grade cap

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-74-Req-1](../requirements.md#s-74-req-1). Find why seed 3's climb escapes `_assign_elevation`'s cap (its run, or `_relax_elevation`) and fix that cause.

## Done when
- [x] `test_elevation_grade_cap` passes three times on the thorough profile (the seed pinned as an `@example`); plans that met the cap unchanged (count).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ `2cbdc66` · thorough 3/3 passed; no generator change (1440 plans, 0 over the cap); quick ✔ 3836 passed; gate and full: lead batch; full ✔ 5226 passed (lead batch `e1e05dd6`)
