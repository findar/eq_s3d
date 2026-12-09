# 1 — Key clear and District names in it

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-375-Req-1](../requirements.md#s-375-req-1), [S-375-Req-2](../requirements.md#s-375-req-2). Place the key in the corner with no room, corridor or label under it, else grow the map's margin and put it outside the zone's bounds; move each District's name into the key beside its swatch and stop drawing District names on the map (room names and depth numbers stay).

## Done when
- [x] Seeds 2003 (67.2's link), 2000, 19 and 1 (67.1's link) and plain seeds 1-40 with Districts: the count of rooms, corridors and labels under the key before and after (0 after), in the commit; a render of seed 2003's Map before and after; the mapview and map-label tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 67's and step 152's archives (label placement); P-4-6 and P-4-8 were District-label overlap fixes this replaces.

## Result
✔ ac2495b7 · quick ✔ 5158 passed; map-importing files in full ✔ 715 passed; gate and full: lead batch
