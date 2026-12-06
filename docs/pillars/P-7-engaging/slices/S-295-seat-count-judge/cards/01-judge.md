# 1 — Count with the judge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-295-Req-1](../requirements.md#s-295-req-1). Make the seat count ask the conflict pass's judge, so a candidate it would refuse (no link gained) isn't counted; or, if a refused candidate could gain a link another way, lay it.

## Done when
- [x] Seeds 2003 and 2013: the count matches the breaches laid (both numbers in the commit); raced graph moderate 12 and 16, seeds 2001-2020: breaches no fewer than before (146); the walk gate reaches what it did; the layout tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 276's archive; step 282's archive.

## Result
✔ d9171be8, 8addca5b · quick ✔ 4860 passed; gate and full: lead batch; full ✔ 6670 passed (lead batch `0d4c9e78`)
