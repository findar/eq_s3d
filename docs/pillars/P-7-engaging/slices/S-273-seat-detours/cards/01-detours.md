# 1 — Count the detours

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-273-Req-1](../requirements.md#s-273-req-1). Measure first how often a shared host room is over-spent (raced graph moderate 12 and 16, seeds 2001-2030); if any seat stands where its breach can't be laid, charge the shared room after the detours the breach pass would take, keeping step 236's wins (seed 2005's 4 u ramp).

## Done when
- [x] The measurement in the commit (pairs whose breach is lost to a shared host, before and after); breaches laid over raced graph moderate 12 and 16 seeds 2001-2030 no fewer than today; the layout and breach tests in full; goldens recaptured with what moved named. If nothing is lost, record that and close with no code change.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 236's archive, decisions 2 and 3.

## Result
✔ no code change: 0 of 87 pairs lose a breach to a shared host's spend (12 share a host; 16-room seed 2004's 2 lose theirs to its Thresholds, follow-up) · quick ✔ 4707 passed; gate and full: lead batch; full ✔ 6490 passed (lead batch `2edd8533`)
