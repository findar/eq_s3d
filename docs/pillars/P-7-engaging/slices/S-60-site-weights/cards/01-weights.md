# 1 — Weights from the survey

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-60-Req-1](../requirements.md#s-60-req-1). Re-run the stock kind survey (`scripts/site_survey.py`; say the zones and
counts), set the weights from it, and pin the shares over a seed scan with a band from the survey's spread.

## Done when
- [ ] Shares over wilderness seeds 1-40 against stock's, in a table in the commit; a test pins them in the band.
- [ ] Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 53 fixed the barn, the altar and Dense ([step 53](../../S-53-sites/tasks.md)); keep its tests green.

## Result
✔ f88f189c · quick ✔ 3513 passed; gate and full: lead batch
