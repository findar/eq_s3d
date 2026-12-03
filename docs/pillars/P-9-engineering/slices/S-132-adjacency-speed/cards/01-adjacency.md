# 1 — Adjacency and walk surface

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-132-Req-1](../requirements.md#s-132-req-1). Profile the rough 30-room gate and cut its slowest steps with identical verdicts.

## Done when
- [x] The profile before and after (rough 30 rooms, seeds 1-5); verdicts identical over 40 builds.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 127's archive has the profile scripts.

## Result
✔ a8f6801b, f0b3ab7d · quick ✔ 4113 passed; gate and full: lead batch; full ✔ 5829 passed (lead batch `12ebdf8e`)
