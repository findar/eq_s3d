# 2 — Pools and channels

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-246-Req-1](../requirements.md#s-246-req-1). Build design.md: lava sunk below the floor with its surface and source, the region box over the lava only, the floor round it walkable.

## Done when
- [x] Lava rooms built over seeds 1-20: the region over the sunk lava only, no floor under the region, the gate passes each; `python -m pytest tests/ -q -k lava` and the region and gate tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1's design.md.

## Result
✔ e339ccb9 · quick ✔ 4591 passed; -k "lava or region" ✔ 397 passed; gate ✔ 815 passed; full: lead batch; full ✔ 6359 passed (lead batch `92df35ba`)
