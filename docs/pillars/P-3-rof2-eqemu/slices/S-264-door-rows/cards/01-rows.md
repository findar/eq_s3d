# 1 — Rows on the cut

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-264-Req-1](../requirements.md#s-264-req-1). Centre each door row on the opening `geometry._corridor_openings` cuts (read it, don't re-derive it), so the row and the hole agree for every corridor kind.

## Done when
- [x] Cave and warren graph seeds 1-10 and warren dragon seed 139951793: every door row's centre within 0.05 u of its opening's centre (a test); the SQL export and door tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 263's archive.

## Result
✔ c8af8577 · quick ✔ 4672 passed; gate and full: lead batch; full ✔ 6461 passed (lead batch `20684bc1`)
