# 1 — Trees

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-122-Req-1](../requirements.md#s-122-req-1). Vectorise coverage's pair building and inside-solids test and the per-tree placement work, with identical output.

## Done when
- [x] Step 96's 41 cases identical; each part's time alone before and after (interleaved best of 7).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 113's archive has the profile.

## Result
✔ b4c96a6a · 41/41 identical; _band_pairs 244→125 ms, _inside_solids 287→170 ms (+52 ms shared heights), place_trees 259→223 ms · quick ✔ 4076 passed; gate and full: lead batch; full ✔ 5806 passed (lead batch `352436d0`)
