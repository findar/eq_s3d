# Archive — S-355 Door shape

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Door shape is step 355** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Every door is drawn as step 350 drew a breach, and a Cell a door reaches is floor whole** (task 1): `draw_outline` keeps a collar (`DOOR_COLLAR`, was `BREACH_COLLAR`) at every door; a Cell (before the forced rects cut it) that the Core, a Throat or a collar reaches into is chosen whole, Cells score by the nearer of the shape's centre and any door's way to the Core, and growth takes a Cell whole; a strip under `LINK_MIN` between a Throat's side and the Box's is floor too, the Throat keeping its own side (moving it left open seams at the door's jamb). `wall_styles.breach_doors` and the `breaches` argument are gone. Nothing in geometry.py or layout.py changed.

3. **The price is shape** (task 1): 40 of 490 shaped rooms (grid 31, facet 9, mostly with 2-3 doors) now fill their whole Box, and median fill rose (graph grid 0.887 to 0.911, facet 0.883 to 0.919, voronoi 0.750 to 0.821). A door whose room shape doesn't reach it now takes the Cells round it, rather than a door-wide strip.

4. **Owns widened for what the new Outlines exposed** (task 1), each a root cause, not a loosened bar: `generators/resize.py` `_reseat` lifts every pool of a room before seating any again (seated one by one, a pool went down beside the room's later pools still standing, so forge seed 2's room_1, now with four pools, refused any lower); `generators/geometry.py` `_fade_faces` hands a faded face no grid line crosses to the refinement too (seed 2005's temple room_3 kept a 3.25 u edge by its spill door stepping 0.16). `generators/decor/placement.py`: a wall light set's side takes only faces on its end's half of the room, and a row along one wall must stand evenly spaced (warren_kobold_rough room_0's row of three torches took a shaped room's inner jog 98 u off the wall, then stood 35 u and 42 u apart). Pinned cases whose scenario the Outlines moved are re-pinned with their reason in place: `test_lava_set` ISLAND_AT seed 5 to 10, `test_floor_cuts` cave 2 to 6, `test_resize` POOL_CLAMP forge 4 room_1 to room_4, `test_outline` wander seed 283 to 275; the four `test_topology_levels` step 6 goldens and `test_decor_builds` TOMB, its dais case seed 8 room_17 to seed 0 room_16 (room outlines and what sits on them move; corridors and links don't); `test_mapview_layers` reads `_district_leader`'s own rule (no leader where an off-region label's box already meets its region).

## Follow-ups

- A shaped room with doors in most of its grid Cells now draws as a plain Box (40 of 490 over the step's seeds); a shape that keeps its notches would need the door to move, or a corridor-tall passage in place of the strip, which is layout's or geometry's.
- `test_decor_bands` (gate tier) dungeon furniture median falls from 0.091 to 0.067, under its 0.09-0.15 band (seeds 0-40, 108 to 99 furniture Props): a chamber's `laid_table` at `centre` drops "no spot" more often (seeds 5 and 24 room_1), as a box-filled room's middle now sits where its three Throats and the Spine meet, and the group's 8 nearest free cells all overlap them. Fix belongs in decor placement (a `centre` group's spot where its footprint fits), not done here.
- Not seen in 3D by the worker: both acceptance rooms are measured only (strip and lip counts, the walk gate).
