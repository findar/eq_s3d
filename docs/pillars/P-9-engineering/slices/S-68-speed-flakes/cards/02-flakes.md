# 2 — Zone list and the version test

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-68-Req-2](../requirements.md#s-68-req-2). Read the name block in place (`_inflate_chunks(data, size, offset)`); find what the version test's 60 s barrier waits on and make it wait on an event, not a clock.

## Done when
- [x] The zone list of 20 stock archives identical before and after, times in the commit.
- [x] The version test passes ten times beside a quick tier (say how).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 08ddb903, d95e6055 · quick ✔ 3835 passed; gate and full: lead batch; full ✔ 5226 passed (lead batch `e1e05dd6`)
