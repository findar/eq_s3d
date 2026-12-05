# 2 — Pools and channels

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-246-Req-1](../requirements.md#s-246-req-1). Build design.md: lava sunk below the floor with its surface and source, the region box over the lava only, the floor round it walkable.

## Done when
- [ ] Lava rooms built over seeds 1-20: the region over the sunk lava only, no floor under the region, the gate passes each; `python -m pytest tests/ -q -k lava` and the region and gate tests in full.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1's design.md.

## Result
