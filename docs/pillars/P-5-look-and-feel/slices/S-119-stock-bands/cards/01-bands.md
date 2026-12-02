# 1 — Re-derive the bands

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-119-Req-1](../requirements.md#s-119-req-1), [S-119-Req-2](../requirements.md#s-119-req-2). Re-run the stock survey that set finding 1's bands with the corrected survey and set the bands from it the same way (same percentiles, same zones); re-run `decor_survey.py --write`. Where a generated zone then falls outside a re-derived band, fix the generator, not the band.

## Done when
- [x] Each band before and after with the stock numbers it rests on; observed fields that change counted by field; `tests/test_decor_bands.py` passes under heavy.py.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 110's archive has the corrected survey's stock numbers.

## Result
✔ 1d5e2b5d · test_decor_bands + test_decor_rules 263 passed; quick ✔ 4076 passed; gate and full: lead batch; full ✔ 5806 passed (lead batch `352436d0`)
