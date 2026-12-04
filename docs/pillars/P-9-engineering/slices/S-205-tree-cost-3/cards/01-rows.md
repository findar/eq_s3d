# 1 — Row spans

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-205-Req-1](../requirements.md#s-205-req-1). Give each triangle its span per grid row instead of its box in `_near_by_object` and `_inside_solids`, keeping every footprint and verdict identical.

## Done when
- [x] Dense trees at huge, seeds 1-5, profiled alone before and after; every footprint identical (hash); step 188's sweep identical; the footprint tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 188's archive has the profile.

## Result
✔ measured, not landed: row spans cost more than they save (coverage 0.285 to 0.300 s a seed, identical hashes at huge dense seeds 1-5, the 41 smaller sweep cases not rerun as nothing landed; footprint tests 23 passed on the spans); no code change, so quick, gate and full are master's; full ✔ 5986 passed (lead batch `00cbfaa3`)
