# 1 — Corridor continuity

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-127-Req-1](../requirements.md#s-127-req-1). Vectorise or cache corridor continuity's floor reads with identical verdicts.

## Done when
- [x] The profile before and after (rough 30 rooms, seeds 1-5); verdicts identical over 40 builds.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 122's archive has the profile.

## Result
✔ 2ac6a4ea · 24/24 ConnectorChecks and 40/40 reports identical; check_connector 4.90→0.68 s (seeds 1-5), profiled gate 23.0→14.0 s · quick ✔ 4099 passed; gate and full: lead batch; full ✔ 5822 passed (lead batch `cbbec24e`)
