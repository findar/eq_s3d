# 1 — Fix the rock edge

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-321-Req-1](../requirements.md#s-321-req-1). Look at wilderness seed 31337 where grass and dirt meet the mountain rock, find what reads badly (the blend's width, its stripe, the rock's stretched UVs on steep faces, or where the line falls on the slope), and read how stock outdoor zones (Karanas, Commonlands, Lavastorm; read only) put grass against a cliff. Fix it so it reads like stock.

## Done when
- [x] What was wrong, with numbers (blend width and slope at the edge, before and after) and the stock zones read, in the commit; seeds 31337 and 224 build; the wilderness and ter tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 268's archive; [blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate) (natural to natural fades).

## Result
✔ a8bc688f · quick ✔ 4892 passed (the files importing build and ter in full, slow included: 1911 passed); gate and full ✔ 7166 passed (lead batch `c6a48746`)
