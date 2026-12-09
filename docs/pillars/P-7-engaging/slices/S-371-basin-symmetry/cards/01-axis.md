# 1 — Place built basins on the axis

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-371-Req-1](../requirements.md#s-371-req-1), [S-371-Req-2](../requirements.md#s-371-req-2). Find where a built (rectangular) floor pool's spot is chosen and snap it to the room's centre, else onto the room's long or short axis lined up with its centre Feature, else equal margins to two facing walls; keep a dug pool's spot as it is. Measure stock built pools' offsets from their room's axes if any exist (temples: Kaesora, Karnor, Sebilis).

## Done when
- [x] Temple seeds 1-40 and mine-and-temple 2031-2040: each built basin's offset from its room's axes (centre to axis, in u) before and after, dug pools unchanged, in the commit; seed 7 room_4 centred or on the axis; the semantics, room-layout and walk tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 339's archive (built against rough pools); a basin never blocks the way through (step 328).

## Result
✔ 9ba71677 · quick ✔ 5155 passed; gate and full: lead batch
