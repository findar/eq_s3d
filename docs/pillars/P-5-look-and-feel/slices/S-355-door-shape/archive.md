# Archive — S-355 Door shape

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Door shape is step 355** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Every door is drawn as step 350 drew a breach, and a Cell a door reaches is floor whole** (task 1): `draw_outline` keeps a collar (`DOOR_COLLAR`, was `BREACH_COLLAR`) at every door; a Cell (before the forced rects cut it) that the Core, a Throat or a collar reaches into is chosen whole, Cells score by the nearer of the shape's centre and any door's way to the Core, and growth takes a Cell whole; a strip under `LINK_MIN` between a Throat's side and the Box's is floor too, the Throat keeping its own side (moving it left open seams at the door's jamb). `wall_styles.breach_doors` and the `breaches` argument are gone. Nothing in geometry.py or layout.py changed.

3. **The price is shape** (task 1): 40 of 490 shaped rooms (grid 31, facet 9, mostly with 2-3 doors) now fill their whole Box, and median fill rose (graph grid 0.887 to 0.911, facet 0.883 to 0.919, voronoi 0.750 to 0.821). A door whose room shape doesn't reach it now takes the Cells round it, rather than a door-wide strip.

4. **Owns widened for what the new Outlines exposed** (task 1), each a root cause, not a loosened bar: `generators/resize.py` `_reseat` lifts every pool of a room before seating any again (seated one by one, a pool went down beside the room's later pools still standing, so forge seed 2's room_1, now with four pools, refused any lower); `generators/geometry.py` `_fade_faces` hands a faded face no grid line crosses to the refinement too (seed 2005's temple room_3 kept a 3.25 u edge by its spill door stepping 0.16). `generators/decor/placement.py`: a wall light set's side takes only faces on its end's half of the room, and a row along one wall must stand evenly spaced (warren_kobold_rough room_0's row of three torches took a shaped room's inner jog 98 u off the wall, then stood 35 u and 42 u apart). Pinned cases whose scenario the Outlines moved are re-pinned with their reason in place: `test_lava_set` ISLAND_AT seed 5 to 10, `test_floor_cuts` cave 2 to 6, `test_resize` POOL_CLAMP forge 4 room_1 to room_4, `test_outline` wander seed 283 to 275; the four `test_topology_levels` step 6 goldens and `test_decor_builds` TOMB, its dais case seed 8 room_17 to seed 0 room_16 (room outlines and what sits on them move; corridors and links don't); `test_mapview_layers` reads `_district_leader`'s own rule (no leader where an off-region label's box already meets its region).

5. **A centre group takes the near spot its whole plan fits** (task 1, the lead's call; Owns widened to `generators/decor/placement.py` `group`'s centre spot search, `_centre_fits`): of the 24 spots `floor_spots` draws near the middle it keeps the first 8 whose whole plan is on free floor, where it took the first 8 whatever they overlapped. In a box-filled chamber those 8 all overlapped the Throats and Spine that meet at the middle, so the laid table dropped (dungeon seeds 5 and 24 room_1) and `test_decor_bands`' dungeon furniture median fell from 0.091 to 0.067, under its 0.09 band; it is 0.100 now. Searching the whole room instead overshot (city Props 1369 to 1593, raised 0.061 over its 0.05 band); near spots only: city raised 0.045, furniture 0.314, dungeon raised 0.062. `test_decor_cut_drop`'s no-spot case now picks the first stacked Prop whose Group has no spot (the first one drawn has one now). The tomb golden doesn't move with it.

6. **Per-line chance streams, so upstream placement can't shift later rolls** (task 1, the lead's call; Owns widened to `generators/decor/placement.py` `_Placer.line` and `dressing`, the callers of `rules.draw_count`): each line's chance and count draw on `random.Random(f"{room salt}/roll/{step}:{line}/{k}")`, the room salt `stream`'s, `k` the times the room drew that line before (a Dressing line once per POI). Placement still draws on the room's stream. The salt is chosen on principle and kept; three other salts were measured only to show the spread.

## Follow-ups

- A shaped room with doors in most of its grid Cells now draws as a plain Box (40 of 490 over the step's seeds); a shape that keeps its notches would need the door to move, or a corridor-tall passage in place of the strip, which is layout's or geometry's.
- `test_decor_bands` dungeon container median 0.111, over its 0.03-0.10 band (master 0.095; seeds 0-40): chamber crate stacks (`kinds.chamber props[1]`, chance 0.15) land in 16 seeds where master had 12, as the laid tables that now find a spot draw more from the room's one random stream before the crate stack's chance roll. Not a placement change of crates (none dropped either side); a line's chance roll shares that stream with every Prop before it (`rules.draw_count`), so any change upstream moves it. Lead to decide: decouple the chance rolls, or accept.
- Not seen in 3D by the worker: both acceptance rooms are measured only (strip and lip counts, the walk gate).
