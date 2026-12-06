# 2 — Bridge decks at the plane

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-260-Req-1](../requirements.md#s-260-req-1). Start a Bridge's deck slope at the wall plane, as step 256 did for ramps, with its legs following; the cap of task 1 keeps it at 0.5.

## Done when
- [x] Warren graph seed 8 corr_19 and bridge dungeons over seeds 1-10: deck within 0.05 u of the room's floor at the plane, grade at most 0.5; the bridge and walk-gate tests in full; `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` once.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 256's archive (the gate failure from flattened legs).

## Result
✔ ea1e4b90 · gate 815 passed; quick ✔ 4669 passed; full: lead batch; full ✔ 6442 passed (lead batch `fdf1d52b`)
