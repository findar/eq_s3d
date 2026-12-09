# Archive — S-339 Cracks and basins

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Cracks as kinked pieces of one stem (a giant's forge one straight cut); a feature pool's outline by its room's wall style (built rectangle, dug pit); a lava channel seen past both sides of its bridge | `8f0691ee`, `fea4b266`, `29785281`, `ed53c803` |
| 2 | Acceptance: [step 339](../../../../acceptance/S-339-cracks-and-basins.md) | `a3e3d685` |

## Decisions

1. **Cracks and basins is step 339** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A crack is pieces of one stem** (task 1): each piece a convex pool (regions `<stem>_<j>s<k>`,
   `semantics.fissure_segment`), the hull of a square at each end, so every pool reader stays
   convex; the pieces overlap at their joints and `_add_lava` leaves out a piece's sides inside
   another piece of its stem. Seated as one (`_seat_crack`), every corner on an allowed cell.
   A giant's forge (`straight_cut`) cuts one straight piece along a room axis.
3. **A feature pool's outline is its room's wall style's form** (task 1, `pool_outline`, as its
   solids take): built (grid) a rectangle at 0.6 else round, rough (voronoi) a dug pit of 7 to 9
   points at 0.3 jitter, hewn (facet) as before. Lava pools keep their shape.
4. **328.4 moved to seed 28** (task 1): seed 2's channel was 17 u across under an 18 u deck (21 u²
   seen from it); a channel must now show past both sides of the deck (half the slot margin, at
   most 0.5 H) and run under 0.6 of the slot, which seed 2's room can't hold with its doors joined.
   A room's own pool is now re-seated before its feature pools (`settle_lava`), so fissures don't
   take its channel's floor.
5. **Owns widened** (task 1): `generators/resize.py` `_hosts` seats a crack's stem once;
   `tests/test_lava_pools.py`'s bed-to-sides test judges a crack's pieces where no other piece
   covers them; 328.4's room name and Reference row moved with its link.
6. **Re-pinned and recaptured** (task 1): `tests/test_lava_set.py`'s channel case moves from lava_forge
   seed 2 room_6 to seed 28 room_2, as 328.4 did (the same cause), and now also checks the channel
   shows past both sides of the deck; `tests/test_topology_levels.py`'s temple golden: both shrines are
   built rooms, so `pool_3` and `basin_4` are rectangles (their regions alone move).

## Follow-ups

- Most bridged forges still get a plain pool: a channel seen past a wide (3 H) deck fits in 3 of 10
  lava_forge, 3 of 9 mine_delve and 3 of 11 giant lava_forge bridged forges (seeds 1-40).
- A fissure's width is in u for every race, so a giant's straight cut is 1.5 to 2 u wide in a giant's room.
- From the look (339.3, 339.4): a basin should sit symmetric in its room ([P-7-160](../../OPEN.md#p-7-160)); a bridge over liquid belongs where the liquid is the room's main surface ([P-7-161](../../OPEN.md#p-7-161)); room types and features from the rules ([P-7-162](../../OPEN.md#p-7-162)).
