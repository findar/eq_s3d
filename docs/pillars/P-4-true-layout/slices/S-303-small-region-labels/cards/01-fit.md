# 1 — Fit the label

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-303-Req-1](../requirements.md#s-303-req-1). Where a District's label can't sit inside its region at full size, try a smaller size, then two lines, before placing it outside; it still never covers a room label.

## Done when
- [x] Step 45's scan: District labels off their region, before and after (counts in the commit, against 432 of 1308 now); no label overlaps another; the map view tests in full; the map goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 152's and step 160's archives.

## Result
✔ 48aeeb6c · quick ✔ 4870 passed; mapview test files in full 668 passed; gate and full: lead batch · off their region 448 → 208 of 1308 (185 on a failed trace), 0 overlaps; full ✔ 6681 passed (lead batch `9263ff64`)
