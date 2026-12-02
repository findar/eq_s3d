# 2 — Rough 30 rooms

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-122-Req-1](../requirements.md#s-122-req-1). Profile a rough 30-room build and its gate; cut the slowest step with identical verdicts.

## Done when
- [x] The profile before and after (build and gate, seeds 1-5); verdicts identical over 40 builds.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 2a27eadb · 40/40 reports identical; seam test 3.96→2.03 s (seeds 1-5), profiled gate 29.5→23.2 s · quick ✔ 4076 passed; gate and full: lead batch; full ✔ 5806 passed (lead batch `352436d0`)
