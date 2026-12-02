# 1 — Load-free timing

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-95-Req-1](../requirements.md#s-95-req-1). Measure the trees' added cost as work done (or CPU time of the process) rather than wall time, keeping the 3 s bound's meaning; trim the bridge count's plans to what the count reads.

## Done when
- [x] The bridge count passes beside a quick tier; its time in the commit. Re-scoped by the lead on 2026-12-01: the huge-trees
  timing needs the trees made cheaper, not a new clock (archive Decision 3), so it stays open as
  [P-9-35](../../../OPEN.md#p-9-35) for a step owning `analyzer/footprints.py` and `generators/vegetation/`.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✘ partial: the bridge count ✔ 03ec4953 (13.4 s to 4.2-4.6 s); the huge-trees timing not fixed (CPU-time pairs failed 3 of 5 beside a quick tier; archive Decision 3, Follow-ups) · quick ✔ 3976 passed; full ✔ 5710 passed (lead batch `8d5d5847`)
