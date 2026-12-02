# 1 — Load-free timing

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-95-Req-1](../requirements.md#s-95-req-1). Measure the trees' added cost as work done (or CPU time of the process) rather than wall time, keeping the 3 s bound's meaning; trim the bridge count's plans to what the count reads.

## Done when
- [ ] Both tests pass ten times beside a quick tier (say how); the bridge count's time in the commit.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✘ partial: the bridge count ✔ 03ec4953 (13.4 s to 4.2-4.6 s); the huge-trees timing not fixed (CPU-time pairs failed 3 of 5 beside a quick tier; archive Decision 3, Follow-ups) · quick ✔ 3976 passed
