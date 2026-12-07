# 1 — Fit the last labels

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-309-Req-1](../requirements.md#s-309-req-1). For the District labels step 303 still leaves off their region, find a placement that reads as that region's: for example a short leader line from the label to its region, or letting the District label take a spot a lesser room label gives up. Re-run step 303's scan over the same builds for the counts.

## Done when
- [x] Step 303's scan before and after (off-region District labels, traced and failed trace), in the commit; no District label overlaps another label; the map tests in full. A look in the browser is the user's (noted in the commit).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 303's archive; step 152's archive.

## Result
✔ 57a92057 · quick ✔ 4890 passed; map test files in full 670 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
